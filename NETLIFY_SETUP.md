# Netlify Function Setup Guide

Installed copies of the 1.x app send corrections to `https://fechtonomicon.netlify.app/.netlify/functions/suggest-edit`, which opens a pull request against `assets/data/`. The site there is the last web build of that app. Both stay online as they were last deployed: `ignore = "exit 0"` in `netlify.toml` makes Netlify skip every new build, because the web app can no longer be built from this repository. To deploy the function again, take `ignore` out and give the site something to publish; that replaces the web app.

## Step 1: Create GitHub Personal Access Token

1. Go to https://github.com/settings/tokens
2. Click "Generate new token" → "Generate new token (fine-grained)"
3. Configure the token:
   - **Name**: `fechtonomicon-netlify-function`
   - **Repository access**: Select "Only select repositories" → Choose `fechtonomicon`
   - **Permissions**:
     - ✅ **Contents**: Read and write
     - ✅ **Pull requests**: Read and write
     - ✅ **Metadata**: Read (always included)
4. Click "Generate token"
5. **Copy the token immediately** (you won't see it again!)

## Step 2: Set Up Netlify Environment Variables

1. Go to your Netlify dashboard: https://app.netlify.com
2. Select your site (or create one if you haven't)
3. Go to **Site settings** → **Environment variables**
4. Click **Add a variable** and add:

   **Variable 1:**
   - Key: `GITHUB_TOKEN`
   - Value: `[paste your token from Step 1]`
   - Scopes: Check both **Builds** and **Functions**

   **Variable 2 (Optional):**
   - Key: `GITHUB_REPO_OWNER`
   - Value: `yetanothersidequest`
   - Scopes: **Functions**

   **Variable 3 (Optional):**
   - Key: `GITHUB_REPO_NAME`
   - Value: `fechtonomicon`
   - Scopes: **Functions**

5. Click **Save**

## Test

`yarn install && yarn test` runs the tests of the field mapping.

## Troubleshooting

If the function returns 500, look at its log (Site, Functions, suggest-edit) and check that `GITHUB_TOKEN` is set, has not expired and may write contents and pull requests of the repository.
