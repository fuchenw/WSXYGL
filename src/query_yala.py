import json, pathlib
root=pathlib.Path(__file__).resolve().parents[1]
st=json.loads((root/'out'/'strategy_results.json').read_text(encoding='utf-8'))
for r in st['strategies']:
    if r['i']==37 or r['name'] in ('雅拉',):
        print(json.dumps(r,ensure_ascii=False,indent=1))
# neighbors by rank
S=sorted(st['strategies'],key=lambda x:x['rank'])
for r in S:
    if 30 <= r['rank'] <= 42:
        print(r['rank'], r['i'], r['name'], r['hp'], r['tag'], round(r['z'],3), {d:round(100*r['pass'][d],1) for d in ['11','14','16','20']}, round(100*r['mean_pass'],1))
