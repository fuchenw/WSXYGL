import re, pathlib, json
t=pathlib.Path('data/enemy_current.md').read_text(encoding='utf-8')
lines=t.splitlines()
boss_order=['胄','铳','管','昆图斯','阿利斯泰尔','萨米','械','茧','鳍','矩兽']
def strip_links(s):
    s=re.sub(r'!\[[^\]]*\]\([^)]*\)','',s)
    s=re.sub(r'\[([^\]]*)\]\([^)]*\)',r'\1',s)
    return s.strip()
def parse_cell(cell):
    cell=strip_links(cell)
    no_struck=re.sub(r'~~.*?~~','',cell)
    nums=[int(x.replace(',','')) for x in re.findall(r'\d[\d,]*', no_struck)]
    bold=[int(x.replace(',','')) for x in re.findall(r'\*\*(\d[\d,]*)\*\*', no_struck)]
    if not nums: return None
    if len(nums)==1: return {'normal':nums[0], 'hidden':None}
    return {'normal':nums[0], 'hidden': bold[0] if bold else nums[1]}
out={'single_ladder':{}, 'multi':{}, 'boss_order':boss_order}
# single ladder lines
for line in lines:
    s=line.strip()
    m=re.match(r'规程等级(\d+)\s*\|', s)
    if m:
        lvl=int(m.group(1)); cells=[c.strip() for c in s.split('|')]
        if len(cells)>=11:
            out['single_ladder'][lvl]={b:parse_cell(c) for b,c in zip(boss_order,cells[1:11])}
# multi table lines: after header index until '规程等级5～规程等级20'
start=t.find('敌人 | 标准模拟'); end=t.find('规程等级5～规程等级20')
seg=t[start:end]
for line in seg.splitlines():
    clean=strip_links(line).strip()
    if not clean or clean.startswith('|') or clean.startswith('敌人'): continue
    cells=[c.strip() for c in clean.split('|')]
    if len(cells)==5 and any(x in cells[0] for x in ['标准模拟','险境模拟','绝境模拟','终极模拟']):
        mode=cells[0].replace('**','')
        out['multi'][mode]={b:parse_cell(c) for b,c in zip(boss_order,cells[1:5])}
pathlib.Path('out/boss_hp.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf-8')
for lvl in [1,5,8,11,14,15,16,20]:
    print('LV', lvl, {b:(v['normal'],v['hidden']) for b,v in out['single_ladder'].get(lvl,{}).items()})
print('MULTI keys', list(out['multi'].keys()))
for m,d in out['multi'].items():
    print(m, {b:(v['normal'],v['hidden']) for b,v in d.items()})
