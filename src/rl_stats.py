import json, pathlib, collections, math
d=json.loads(pathlib.Path('data/rl/sp5_draw_final.json').read_text(encoding='utf-8'))
rows=[r for k in ['hi','lo'] for r in d['rows'][k]]
print('total rows', len(rows))
bosses=sorted(set(r[0] for r in rows)); mains=d['mains']; seconds=d['seconds']
def rate(rs):
    return sum(r[3] for r in rs)/len(rs) if rs else float('nan')
print('\nBoss overall:')
for b in bosses:
    rs=[r for r in rows if r[0]==b]; print(b, len(rs), round(rate(rs),3), 'hi', round(rate([r for r in d['rows']['hi'] if r[0]==b]),3), 'lo', round(rate([r for r in d['rows']['lo'] if r[0]==b]),3))
print('\nMain overall:')
for m in mains:
    rs=[r for r in rows if r[1]==m]; print(m, len(rs), round(rate(rs),3))
print('\nSecond overall:')
for s in seconds:
    rs=[r for r in rows if r[2]==s]; print(s, len(rs), round(rate(rs),3))
print('\nBoss x Main:')
for b in bosses:
    vals=[]
    for m in mains:
        rs=[r for r in rows if r[0]==b and r[1]==m]; vals.append((m, round(rate(rs),2), len(rs)))
    best=max(vals,key=lambda x:x[1]); print(b, 'best', best, vals)
print('\nMain x Second:')
for m in mains:
    vals=[(s, round(rate([r for r in rows if r[1]==m and r[2]==s]),2)) for s in seconds]
    print(m, sorted(vals,key=lambda x:-x[1])[:3])
# Save summary
out={'bosses':{},'mains':{},'seconds':{},'boss_main':{},'main_second':{}}
for b in bosses:
    out['bosses'][b]={'n':len([r for r in rows if r[0]==b]),'rate':rate([r for r in rows if r[0]==b])}
    out['boss_main'][b]={m:{'n':len([r for r in rows if r[0]==b and r[1]==m]),'rate':rate([r for r in rows if r[0]==b and r[1]==m])} for m in mains}
for m in mains:
    out['mains'][m]={'n':len([r for r in rows if r[1]==m]),'rate':rate([r for r in rows if r[1]==m])}
    out['main_second'][m]={s:{'n':len([r for r in rows if r[1]==m and r[2]==s]),'rate':rate([r for r in rows if r[1]==m and r[2]==s])} for s in seconds}
for s in seconds:
    out['seconds'][s]={'n':len([r for r in rows if r[2]==s]),'rate':rate([r for r in rows if r[2]==s])}
pathlib.Path('out/rl_summary.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf-8')
