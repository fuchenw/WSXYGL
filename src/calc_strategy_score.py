import json, pathlib, math
ROOT = pathlib.Path(__file__).resolve().parents[1]; OUT = ROOT/'out'
strats = json.loads((OUT/'strategies_prts.json').read_text(encoding='utf-8'))
names=[s['name'] for s in strats]
# scores by index 1..61: (G gold-equivalent, L layer-equivalent, M late multiplier, E early/tempo, R risk/unlock/condition penalty, tag)
rows = {
1:(0,0,1.36,0.20,0.0,'均衡/顶配'),
2:(0,0,1.00,0.45,0.0,'生存'),
3:(0,0,1.06,0.10,0.0,'功能'),
4:(0,0,1.08,-0.10,0.25,'上限/条件'),
5:(0,0,1.18,-0.10,0.10,'精锐体系'),
6:(0,0,1.07,0.30,0.0,'生存/复活'),
7:(10,0,1.00,0.20,0.0,'装备经济'),
8:(8,2,1.02,0.10,0.0,'搜索'),
9:(0,0,1.12,0.30,0.0,'控制'),
10:(10,0,1.08,0.0,0.0,'复制/上限'),
11:(0,36,1.03,0.0,0.0,'叠层'),
12:(-7,15,1.06,0.10,0.0,'精锐/叠层'),
13:(14,3,1.00,-0.10,0.0,'定向检索'),
14:(0,105,1.02,0.15,0.0,'叠层/顶配'),
15:(0,0,1.05,0.0,0.0,'生存'),
16:(10,0,1.04,0.10,0.0,'装备'),
17:(0,0,1.20,0.20,0.0,'弱点/精锐'),
18:(6,0,1.00,-0.80,0.30,'高风险经济'),
19:(7,0,1.02,0.0,0.10,'联机向'),
20:(5,0,1.05,0.20,0.10,'生存/精锐'),
21:(8,0,1.08,0.20,0.0,'装备/特殊干员'),
22:(2,0,1.00,-0.10,0.10,'弱经济'),
23:(9,0,1.05,0.20,0.0,'精锐'),
24:(3,0,1.05,0.10,0.0,'战术'),
25:(5,3,1.03,-0.10,0.15,'盟约工具'),
26:(14,0,1.00,0.0,0.0,'随机经济'),
27:(5,55,1.05,-0.10,0.20,'叠层/条件'),
28:(0,35,1.02,-0.10,0.10,'叠层/条件'),
29:(9,5,1.06,0.10,0.0,'升阶/经济'),
30:(0,0,1.00,-0.50,2.50,'仅联机'),
31:(12,12,1.06,0.0,0.10,'随机指令'),
32:(11,0,1.00,0.30,0.10,'经济/上限'),
33:(12,0,1.00,0.0,0.10,'经济'),
34:(30,0,1.04,0.0,0.10,'经济/上限'),
35:(6,0,1.00,0.10,0.10,'交换'),
36:(-6,40,1.03,-0.10,0.25,'叠层/主动'),
37:(11,0,1.03,0.10,0.0,'高阶检索'),
38:(7,2,1.02,0.20,0.0,'检索'),
39:(12,0,1.05,0.20,0.0,'装备引擎'),
40:(6,0,1.15,0.0,0.10,'装备爆发'),
41:(9,0,1.02,-0.20,0.25,'资金门槛'),
42:(2,0,1.05,0.0,0.0,'激活润滑'),
43:(0,18,1.02,0.0,0.0,'叠层上限'),
44:(46,12,1.08,0.15,0.0,'经济/上限'),
45:(10,15,1.12,0.10,0.10,'炎专用'),
46:(12,5,1.05,0.20,0.0,'炎检索'),
47:(15,0,1.04,0.0,0.10,'萨尔贡经济'),
48:(5,3,1.03,-0.10,0.20,'萨尔贡检索'),
49:(15,5,1.10,0.0,0.15,'维多利亚装备'),
50:(16,8,1.05,-0.10,0.15,'维多利亚免费单位'),
51:(17,8,1.05,-0.10,0.20,'阿戈尔检索'),
52:(3,15,1.05,-0.40,0.40,'阿戈尔/条件'),
53:(14,5,1.12,0.0,0.10,'卡西米尔'),
54:(14,3,1.04,0.10,0.10,'卡西米尔经济'),
55:(14,12,1.12,-0.10,0.15,'谢拉格'),
56:(27,3,1.04,0.20,0.0,'谢拉格经济/顶配'),
57:(11,5,1.10,0.20,0.0,'叙拉古/免费刷新'),
58:(15,5,1.05,0.0,0.15,'叙拉古检索'),
59:(8,12,1.06,-0.10,0.15,'莱塔尼亚'),
60:(12,8,1.08,0.0,0.10,'乌萨斯'),
61:(12,5,1.05,0.0,0.05,'伊比利亚检索'),
}
assert len(rows)==len(names)==61
wG,wL,wM,wH,c0 = 0.50,0.55,0.85,0.50,1.0
out=[]
for i,(G,L,M,E,R,tag) in rows.items():
    s=strats[i-1]
    hp=s['hp']
    z = c0 + wG*(G/15.0) + wL*(L/60.0) + wM*(math.log(M)/math.log(1.2)) + wH*((hp-26)/8.0) + E - R
    out.append({'i':i,'name':names[i-1],'hp':hp,'G':G,'L':L,'M':M,'E':E,'R':R,'tag':tag,'z_raw':z})
print('top 15'); 
for r in sorted(out,key=lambda x:-x['z_raw'])[:15]: print(r['i'],r['name'],r['hp'],round(r['z_raw'],3),r['tag'])
print('bottom 12')
for r in sorted(out,key=lambda x:x['z_raw'])[:12]: print(r['i'],r['name'],r['hp'],round(r['z_raw'],3),r['tag'])
zs=[r['z_raw'] for r in out]; print('mean',sum(zs)/len(zs),'max',max(zs),'min',min(zs))

# ----- calibrated difficulty model -----
from scipy.stats import norm
levels = {11:0.91, 14:0.80, 16:0.54, 20:0.41}  # anchor top-strategy win rates from external RL best row
z_top = max(zs)
s = 1.15
tau = {d: 2.8 - s*norm.ppf(p) for d,p in levels.items()}
# co-op synergy qualitative score (0-2)
coop_bonus = {2:0.4, 19:0.6, 20:0.8, 30:1.6, 31:0.4, 33:0.4, 1:0.2, 38:0.1, 39:0.1}
for r in out:
    r['z'] = 2.8 + (r['z_raw'] - z_top)
    r['solo_ok'] = (r['i'] != 30)
    r['pass'] = {}
    r['pass_high'] = {}
    r['pass_low'] = {}
    for d in [11,14,16,20]:
        if r['solo_ok']:
            r['pass'][str(d)] = float(norm.cdf((r['z']-tau[d])/s))
            r['pass_high'][str(d)] = float(norm.cdf((r['z']+1.2-tau[d])/s))
            r['pass_low'][str(d)] = float(norm.cdf((r['z']-1.2-tau[d])/s))
        else:
            r['pass'][str(d)] = 0.0; r['pass_high'][str(d)] = 0.0; r['pass_low'][str(d)] = 0.0
    r['mean_pass'] = sum(r['pass'].values())/4
    r['coop_synergy'] = coop_bonus.get(r['i'],0.0)
    r['coop_score'] = r['z'] + r['coop_synergy'] + (1.5 if r['i']==30 else 0.0)
out_sorted = sorted(out, key=lambda x: -x['mean_pass'])
for rank,r in enumerate(out_sorted,1): r['rank']=rank
result = {'weights':{'wG':wG,'wL':wL,'wM':wM,'wH':wH,'c0':c0},'sigma':s,'tau':tau,'anchors':{'top_at_levels':levels,'z_top_raw':z_top},'strategies':out}
(OUT/'strategy_results.json').write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding='utf-8')
print('tau', tau)
print('Top 20 by mean:')
for r in out_sorted[:20]: print(r['rank'], r['name'], 'hp',r['hp'],'z',round(r['z'],2),'SP11/14/16/20', [round(100*r['pass'][str(d)],1) for d in [11,14,16,20]], r['tag'])
print('Bottom 12:')
for r in out_sorted[-12:]: print(r['rank'], r['name'], 'z',round(r['z'],2), [round(100*r['pass'][str(d)],1) for d in [11,14,16,20]], r['tag'])
print('复奏', [round(100*r['pass'][str(d)],1) for r in out if r['i']==44 for d in [11,14,16,20]])
print('华法琳', [round(100*r['pass'][str(d)],1) for r in out if r['i']==14 for d in [11,14,16,20]])
