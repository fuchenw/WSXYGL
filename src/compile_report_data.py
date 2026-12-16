import json, pathlib, csv
ROOT=pathlib.Path(__file__).resolve().parents[1]; OUT=ROOT/'out'; T=OUT/'tables'; T.mkdir(exist_ok=True)
st=json.loads((OUT/'strategy_results.json').read_text(encoding='utf-8'))
S=sorted(st['strategies'],key=lambda x:x['rank'])
with open(T/'strategies_full.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f)
    w.writerow(['rank','name','hp','tag','G','L','M','E','R','z','SP11','SP14','SP16','SP20','high_SP20','low_SP20','mean_pass','coop_score'])
    for r in S:
        w.writerow([r['rank'],r['name'],r['hp'],r['tag'],r['G'],r['L'],r['M'],r['E'],r['R'],round(r['z'],3),
                    round(100*r['pass']['11'],1),round(100*r['pass']['14'],1),round(100*r['pass']['16'],1),round(100*r['pass']['20'],1),
                    round(100*r['pass_high']['20'],1),round(100*r['pass_low']['20'],1),round(100*r['mean_pass'],1),round(r['coop_score'],2)])
# markdown full table
lines=['| 排名 | 策略 | HP | 类型 | SP11 | SP14 | SP16 | SP20 | 高上限(SP20+1.2σ) | 低下限(SP20-1.2σ) | 综合均值 |','|---:|---|---:|---|---:|---:|---:|---:|---:|---:|---:|']
for r in S:
    lines.append(f"| {r['rank']} | {r['name']} | {r['hp']} | {r['tag']} | {r['pass']['11']*100:.1f}% | {r['pass']['14']*100:.1f}% | {r['pass']['16']*100:.1f}% | {r['pass']['20']*100:.1f}% | {r['pass_high']['20']*100:.1f}% | {r['pass_low']['20']*100:.1f}% | {r['mean_pass']*100:.1f}% |")
(T/'strategies_full.md').write_text('\n'.join(lines),encoding='utf-8')
print('wrote strategies tables')
