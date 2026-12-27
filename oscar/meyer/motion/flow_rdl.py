"""flow_rdl.py flow|page|joins|store ARGS : flow.py, flow_page.py, flow_joins.py and flow_store.py for the guards after Ringeck, Danzig and Lew (set `rdl`), in a folder of their own, work/flow_rdl and solved/flow_rdl.jsonl.
The text of flow.py is part of the stamp of every stored move, so it stays as it is; here only its lists are changed, in the main process and in every worker. `flow stage` means every guard to every other guard."""
import sys,textwrap
import flow
MEYER=dict(TagShoulder='Tag',TagRDL='Tag',OchsRDL='Ochs',PflugRDL='Pflug',AlberRDL='Alber',LangortRDL='Langort',SchrankhutRDL='Schrankhut')
NAMES=['TagShoulder','TagRDL','OchsRDL','OchsRDL_other','PflugRDL','PflugRDL_other','AlberRDL','LangortRDL','SchrankhutRDL','SchrankhutRDL_other']
TURNED=('PflugRDL','OchsRDL_other','SchrankhutRDL_other','AlberRDL','LangortRDL')
flow.SETS.clear(); flow.SETS.update({n:'rdl' for n in NAMES})
flow.plain_=lambda n:MEYER.get(n.split('_')[0],n.split('_')[0]); flow.flip=lambda n:-1. if n in TURNED else 1.
flow.LINES.clear(); flow.LINES.update({(a,b):'LangortRDL' for a in('TagShoulder','TagRDL') for b in NAMES if b[:5] in('Pflug','Alber') or b=='SchrankhutRDL_other'})
flow.POINT=tuple(n for n in NAMES if n[:3] in('Och','Pfl','Alb','Lan')); flow.OVER=('TagRDL',); flow.FLOW=flow.WORK/'flow_rdl'
flow.stage_ids=lambda:[f'{a}-{b}' for a in NAMES for b in NAMES if a!=b]; flow.ids=flow.stage_ids
kind=flow.kind; flow.kind=lambda a,b:'change' if a[:3]=='Tag' and b=='SchrankhutRDL' else kind(a,b)
import flow_page,flow_joins,flow_store
SOURCE=dict(TagShoulder='Ringeck 34v, Danzig 26r',TagRDL='Ringeck 34v, Danzig 26r',OchsRDL='Danzig 25v',PflugRDL='Danzig 25v',AlberRDL='Ringeck 34r, Danzig 26r',LangortRDL='Danzig 36r',SchrankhutRDL='Danzig 17r')
flow_page.source_of=lambda n:SOURCE[n.split('_')[0]]; flow_store.STORE=flow.HERE/'solved'/'flow_rdl.jsonl'
if __name__=='__main__':
    m=dict(flow=flow,page=flow_page,joins=flow_joins,store=flow_store)[sys.argv[1]]; sys.argv=sys.argv[1:]
    exec(textwrap.dedent(open(m.__file__).read().split("if __name__=='__main__':\n")[1]),m.__dict__)
