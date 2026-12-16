import json, pathlib
root=pathlib.Path(__file__).resolve().parents[1]
c=json.loads((root/'data'/'sp'/'v3_1_1_chess.json').read_text(encoding='utf-8'))
b=json.loads((root/'data'/'sp'/'v3_1_1_bonds.json').read_text(encoding='utf-8'))
for t in [5,6]:
    print('TIER',t)
    for v in c.values():
        if not v['isGolden'] and not v['isDiy'] and v['tier']==t:
            print(v['name'], '|', ','.join(b[x]['name'] for x in v['bonds'] if x in b))
