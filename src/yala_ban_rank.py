import json, pathlib, math
from scipy.stats import norm
root=pathlib.Path(__file__).resolve().parents[1]; OUT=root/'out'
st=json.loads((OUT/'strategy_results.json').read_text(encoding='utf-8')); S=st['strategies']; w=st['weights']; tau=st['tau']; sig=st['sigma']
# required core: i -> core name, and keep_if_banned multiplier for effect components (G,L,M,E)
req={4:('卡西米尔',0),13:('谢拉格',0),16:('萨尔贡',0),34:('谢拉格',0),39:None,45:('炎',0),46:('炎',0),47:('萨尔贡',0),48:('萨尔贡',0),49:('维多利亚',0),50:('维多利亚',0),51:('阿戈尔',0),52:('阿戈尔',0),53:('卡西米尔',0),54:('卡西米尔',0),55:('谢拉格',0),57:('叙拉古','partial'),58:('叙拉古',0),59:('莱塔尼亚',0),60:('乌萨斯',0),61:('伊比利亚',0)}
# fix indices based on names instead of guesses
names={r['i']:r['name'] for r in S}
print({i:names.get(i) for i in req})
# build req by name robustly
name_req={'卡莱莎':None}
core_of={'休露丝':'谢拉格','裁度':'叙拉古','焰尾':'卡西米尔','玛恩纳':'卡西米尔','杜遥夜':'炎','望':'炎','洛洛':'维多利亚','哈洛德':'维多利亚','歌蕾蒂娅':'阿戈尔','克莱门莎':'阿戈尔','耶拉':'谢拉格','怒潮凛冬':'乌萨斯','引星棘刺':'伊比利亚','贾维':'叙拉古','娜仁图亚':'萨尔贡','佩佩':'萨尔贡','车尔尼':'莱塔尼亚'}
# also '休露丝' index 56 etc
def zcalc(G,L,M,E,R,hp):
    return w['c0']+w['wG']*G/15+w['wL']*L/60+w['wM']*math.log(M)/math.log(1.2)+w['wH']*(hp-26)/8+E-R
def zraw(r): return zcalc(r['G'],r['L'],r['M'],r['E'],r['R'],r['hp'])
def rank_with(rows):
    zt=max(z for _,z in rows)
    vals=[]
    for r,zr in rows:
        z=2.8+(zr-zt)
        mp=sum(float(norm.cdf((z-tau[d])/sig)) for d in ['11','14','16','20'])/4
        vals.append((mp,r['name'],z))
    vals.sort(reverse=True)
    return vals
# robust average: expected z_raw over 50% core available; unavailable -> effect components zero except HP and R (and for 裁度 partial)
rows=[]; rows_base=[]
for r in S:
    if not r['solo_ok']: continue
    z0=zraw(r)
    rows_base.append((r,z0))
    if r['name'] in core_of:
        # unavailable scenario: no effect (G=L=E=0, M=1, keep HP and R); for 裁度 keep refresh rebate G=6,E=0.1,M=1,L=0
        if r['name']=='裁度':
            zoff=zcalc(6,0,1.0,0.1,0,r['hp'])
        else:
            zoff=zcalc(0,0,1.0,0.0,r['R'],r['hp'])
        rows.append((r, 0.5*z0+0.5*zoff))
    else:
        rows.append((r,z0))
vals=rank_with(rows); base=rank_with(rows_base)
for name in ['雅拉','复奏','阿米娅','歌利亚','休露丝','华法琳','裁度','陈','Mechanist','森蚺','琳琅诗怀雅','妮芙']:
    rb=next(i for i,(mp,n,z) in enumerate(base,1) if n==name)
    rr=next(i for i,(mp,n,z) in enumerate(vals,1) if n==name)
    mb=next(mp for mp,n,z in vals if n==name); zb=next(z for mp,n,z in vals if n==name)
    print(name,'base rank',rb,'robust rank',rr,'robust mean',round(100*mb,1),'z',round(zb,2))
print('robust top 15:',[(n,round(100*mp,1)) for mp,n,z in vals[:15]])
