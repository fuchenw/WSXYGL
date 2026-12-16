import pathlib,re
root=pathlib.Path(__file__).resolve().parents[1]
for f in [root/'README.md', root/'docs'/'卫戍协议数学研究报告.md']:
    t=f.read_text(encoding='utf-8')
    print(f.name, 'chars',len(t),'lines',len(t.splitlines()),'Q',len(re.findall(r'^#### Q\d+\.',t,re.M)))
    for bad in ['make_tables.py','STRATEGY_TABLE','祝福','TODO','待补','None']:
        if bad in t: print('  FOUND',bad)
t=(root/'docs'/'卫戍协议数学研究报告.md').read_text(encoding='utf-8')
i=t.find('## 附录 A'); rows=[l for l in t[i:].splitlines() if l.startswith('| ') and re.match(r'\|\s*\d+\s*\|',l)]
print('appendix strategy rows', len(rows))
for r in rows[:3]+rows[-2:]: print(r[:100])
