import re, pathlib, json
t=pathlib.Path('data/strategies.md').read_text(encoding='utf-8')
# clean links and images
def clean(s):
    s=re.sub(r'!\[\]\([^)]*\)','',s)
    s=re.sub(r'\[([^\]]+)\]\([^)]*\)',r'\1',s)
    s=s.replace('\\*','*').replace('※','\n※ ')
    return s.strip()
# strategy blocks: lines starting with | ![](...) Name 初始生命值 **N** |
blocks=re.findall(r'\|\s*!\[[^\]]*\]\([^)]*\)\s*([^|\n]+?)\s*初始生命值\s*\*\*(\d+)\*\*\s*\|\s*\n\|\s*---\s*\|\s*\n\|(.*?)\|\s*\n', t, re.S)
print('blocks', len(blocks))
res=[]
for name,hp,eff in blocks:
    eff=clean(eff)
    res.append({'name':name.strip(),'hp':int(hp),'effect':eff})
for i,r in enumerate(res,1):
    print(i, r['name'], r['hp'], '|', r['effect'].replace('\n',' ')[:200])
pathlib.Path('out/strategies_prts.json').write_text(json.dumps(res,ensure_ascii=False,indent=1),encoding='utf-8')
