import type { Handler } from '@netlify/functions';
import { Octokit } from '@octokit/rest';
import { getCardField, resolveFieldKey, updateCardField } from '../lib/fieldMapping';

interface EditRequest {
  userId?: string;
  cardId: string;
  fieldName: string;
  interpretationId?: string;
  originalValue: string;
  correctedValue: string;
  term: string;
}

/**
 * Data set registry for the Netlify function
 * Keep this in sync with src/config/dataRegistry.ts
 *
 * To add a new data set:
 * 1. Add an entry here with the idPrefix and dataFile path
 * 2. The system will automatically use it
 */
const DATA_SETS = [
  {
    idPrefix: 'italian.long.',
    dataFile: 'assets/data/italian-longsword-data.json',
  },
  {
    idPrefix: 'meyer1570.long.',
    dataFile: 'assets/data/german-longsword-data.json',
  },
  {
    idPrefix: 'vadi.long.',
    dataFile: 'assets/data/vadi-longsword-data.json',
  },
  {
    idPrefix: 'capoferro.rapier.',
    dataFile: 'assets/data/capoferro-rapier-data.json',
  },
] as const;

const getDataFilePath = (cardId: string): string => {
  const dataSet = DATA_SETS.find((ds) => cardId.startsWith(ds.idPrefix));
  return dataSet?.dataFile ?? 'assets/data/german-longsword-data.json'; // fallback
};

const getAllowedOrigin = (origin: string | null | undefined): string | null => {
  if (!origin) {
    return null;
  }

  // Allow localhost with any port for development
  if (/^https?:\/\/localhost(:\d+)?$/.test(origin)) {
    return origin;
  }

  // Allow production domain
  if (origin === 'https://fechtonomicon.netlify.app') {
    return origin;
  }

  // Allow custom domain if configured
  if (origin === process.env.CUSTOM_DOMAIN) {
    return origin;
  }

  return null;
};

const getCorsHeaders = (origin: string | null | undefined): Record<string, string> => {
  const allowedOrigin = getAllowedOrigin(origin);
  const headers: Record<string, string> = {
    'Access-Control-Allow-Methods': 'POST, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Access-Control-Max-Age': '86400',
  };

  if (allowedOrigin) {
    headers['Access-Control-Allow-Origin'] = allowedOrigin;
    headers['Access-Control-Allow-Credentials'] = 'true';
  }

  return headers;
};

const createPullRequest = async (
  octokit: Octokit,
  editRequest: EditRequest,
  repoOwner: string,
  repoName: string
): Promise<{ prUrl: string; prNumber: number }> => {
  const { userId, cardId, fieldName, interpretationId, originalValue, correctedValue, term } =
    editRequest;
  const dataFilePath = getDataFilePath(cardId);
  const branchName = `edit-${cardId}-${fieldName}-${Date.now()}`
    .replace(/[^a-z0-9-]/gi, '-')
    .toLowerCase();

  const mainBranch = await octokit.repos.getBranch({
    owner: repoOwner,
    repo: repoName,
    branch: 'main',
  });

  const mainSha = mainBranch.data.commit.sha;

  await octokit.git.createRef({
    owner: repoOwner,
    repo: repoName,
    ref: `refs/heads/${branchName}`,
    sha: mainSha,
  });

  const fileResponse = await octokit.repos.getContent({
    owner: repoOwner,
    repo: repoName,
    path: dataFilePath,
    ref: 'main',
  });

  if (Array.isArray(fileResponse.data) || fileResponse.data.type !== 'file') {
    throw new Error('Expected file, got directory or other type');
  }

  const fileContent = Buffer.from(fileResponse.data.content, 'base64').toString('utf-8');
  const fileSha = fileResponse.data.sha;

  let dataFile: { records: Array<Record<string, unknown>> };
  try {
    dataFile = JSON.parse(fileContent);
  } catch {
    throw new Error('Invalid JSON structure in data file');
  }

  // An app build with older data sends text that is no longer current. The edit
  // replaces the whole field, so merging it would undo every correction since.
  const isOutdated = getCardField(dataFile, cardId, fieldName, interpretationId) !== originalValue;
  const updatedData = updateCardField(
    dataFile,
    cardId,
    fieldName,
    correctedValue,
    interpretationId
  );
  const updatedContent = JSON.stringify(updatedData, null, 2);
  const updatedContentBase64 = Buffer.from(updatedContent).toString('base64');

  await octokit.repos.createOrUpdateFileContents({
    owner: repoOwner,
    repo: repoName,
    path: dataFilePath,
    message: `Edit suggestion: ${term} - ${fieldName}`,
    content: updatedContentBase64,
    branch: branchName,
    sha: fileSha,
  });

  const prTitle = `Edit suggestion: ${term} - ${fieldName}`;
  const userInfo = userId ? `**User ID:** ${userId}\n\n` : '';
  const outdatedWarning = isOutdated
    ? '> [!WARNING]\n> This edit was written against older text than the current version. Merging it as is would undo later corrections, so apply the change by hand.\n\n'
    : '';
  const interpretationInfo = interpretationId ? `\n**Interpretation:** ${interpretationId}` : '';
  const prBody = `${outdatedWarning}${userInfo}**Card:** ${term} (${cardId})
**Field:** ${fieldName}${interpretationInfo}

**Original Value:**
${originalValue}

**Suggested Correction:**
${correctedValue}

---

This PR was automatically created from a user edit suggestion.`;

  const prResponse = await octokit.pulls.create({
    owner: repoOwner,
    repo: repoName,
    title: prTitle,
    head: branchName,
    base: 'main',
    body: prBody,
  });

  return {
    prUrl: prResponse.data.html_url,
    prNumber: prResponse.data.number,
  };
};

export const handler: Handler = async (event) => {
  const origin = event.headers.origin || event.headers.Origin;
  const corsHeaders = getCorsHeaders(origin);

  // Handle preflight OPTIONS request
  if (event.httpMethod === 'OPTIONS') {
    return {
      statusCode: 200,
      headers: corsHeaders,
      body: '',
    };
  }

  if (event.httpMethod !== 'POST') {
    return {
      statusCode: 405,
      headers: corsHeaders,
      body: JSON.stringify({ error: 'Method not allowed' }),
    };
  }

  const githubToken = process.env.GITHUB_TOKEN;
  const repoOwner = process.env.GITHUB_REPO_OWNER || 'cmlarsen';
  const repoName = process.env.GITHUB_REPO_NAME || 'fechtonomicon';

  if (!githubToken) {
    return {
      statusCode: 500,
      headers: corsHeaders,
      body: JSON.stringify({ error: 'GitHub token not configured' }),
    };
  }

  let editRequest: EditRequest;
  try {
    editRequest = JSON.parse(event.body || '{}');
  } catch {
    return {
      statusCode: 400,
      headers: corsHeaders,
      body: JSON.stringify({ error: 'Invalid JSON in request body' }),
    };
  }

  const { cardId, fieldName, correctedValue, term } = editRequest;

  if (!cardId || !fieldName || !correctedValue || !term) {
    return {
      statusCode: 400,
      headers: corsHeaders,
      body: JSON.stringify({ error: 'Missing required fields' }),
    };
  }

  // Reject unknown field names before creating any branch so we neither leave
  // orphan branches behind nor write an arbitrary key into the data records.
  if (!resolveFieldKey(fieldName)) {
    return {
      statusCode: 400,
      headers: corsHeaders,
      body: JSON.stringify({ error: `Unsupported field name: ${fieldName}` }),
    };
  }

  const octokit = new Octokit({ auth: githubToken });

  try {
    const { prUrl, prNumber } = await createPullRequest(octokit, editRequest, repoOwner, repoName);

    return {
      statusCode: 200,
      headers: corsHeaders,
      body: JSON.stringify({
        success: true,
        prUrl,
        prNumber,
      }),
    };
  } catch (error) {
    console.error('Error creating PR:', error);
    const errorMessage = error instanceof Error ? error.message : 'Unknown error';
    return {
      statusCode: 500,
      headers: corsHeaders,
      body: JSON.stringify({
        error: 'Failed to create PR',
        message: errorMessage,
      }),
    };
  }
};
