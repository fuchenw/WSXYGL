import json, pathlib, math
from math import comb
from scipy.stats import norm
root=pathlib.Path(__file__).resolve().parents[1]; OUT=root/'out'
N={1:20,2:24,3:27,4:27,5:26,6:20}
print('Yala guarantee per use:')
for L in range(1,7):
    T=min(L+1,6); n=N[T]
    p1=1/n
    p3=1-(1-p1)**3
    any6=1-comb(n-6,3)/comb(n,3) if n-6>=3 else 1.0
    print('L',L,'T',T,'N',n,'specific/use',round(100*p1,2),'3uses/turn',round(100*p3,2),'any6/3uses',round(100*any6,2),'expected refresh gold specific',n)
# compare direct search from previous results
shop=json.loads((OUT/'shop_results.json').read_text(encoding='utf-8'))
print('direct T5 at L5', shop['Q2']['5']['5']['per_refresh'], 'direct T6 at L6', shop['Q2']['6']['6']['per_refresh'])
# upgrade costs: L4->L5 and L5->L6 (R7/9 etc) min 11 and 11; total specific cost direct = upgrade+refresh gold+purchase
print('Yala L4 specific T5 total gold (26 refresh + 4 buy):', 26+4, 'vs L5 direct after upgrade 11 + 1/p + 4 =', 11+shop['Q2']['5']['5']['per_refresh']**-1+4)
print('Yala L5 specific T6 total gold (20 + 4):', 20+4, 'vs L6 direct after upgrade 11 + 1/p + 4 =', 11+shop['Q2']['6']['6']['per_refresh']**-1+4)
# rank sensitivity for G
st=json.loads((OUT/'strategy_results.json').read_text(encoding='utf-8'))
S=st['strategies']; w=st['weights']; tau=st['tau']; sig=st['sigma']
def zraw(G,L=0,M=1.03,E=0.1,R=0.0,hp=24):
    return w['c0']+w['wG']*G/15+w['wL']*L/60+w['wM']*math.log(M)/math.log(1.2)+w['wH']*(hp-26)/8+E-R
def ranking(G):
    rows=[]
    for r in S:
        if not r['solo_ok']: continue
        zr=zraw(G) if r['i']==37 else r['z_raw']
        rows.append((r['name'],zr))
    zt=max(z for _,z in rows)
    scored=[]
    for n,zr in rows:
        z=2.8+(zr-zt)
        mp=sum(float(norm.cdf((z-tau[d])/sig)) for d in ['11','14','16','20'])/4
        scored.append((n,mp))
    scored.sort(key=lambda x:-x[1])
    for i,(n,mp) in enumerate(scored,1):
        if n=='雅拉': return i, mp, [round(100*float(norm.cdf((2.8+(zraw(G) if k=='雅拉' else next(r['z_raw'] for r in S if r['name']==k))-zt-tau[d])/sig)),1) for d in ['11','14','16','20'] for k in ['雅拉']]
for G in [8,11,14,16,18,20,22,24,26,30]:
    zr=zraw(G)
    # recompute rank simply using calibrated z? top changes if G>top; use generic function
    rows=[]
    for r in S:
        if not r['solo_ok']: continue
        zr2=zr if r['i']==37 else r['z_raw']
        rows.append((r['name'],zr2))
    zt=max(z for _,z in rows)
    vals=[]
    for n,z2 in rows:
        z=2.8+(z2-zt)
        mp=sum(float(norm.cdf((z-tau[d])/sig)) for d in ['11','14','16','20'])/4
        vals.append((mp,n))
    vals.sort(reverse=True)
    rank=next(i for i,(mp,n) in enumerate(vals,1) if n=='雅拉')
    z=2.8+(zr-zt)
    ps=[round(100*float(norm.cdf((z-tau[d])/sig)),1) for d in ['11','14','16','20']]
    print('G',G,'z',round(z,2),'rank',rank,'pass',ps,'mean',round(100*vals[rank-1][0],1))
print('orig',next((r['rank'],r['z'],r['pass'],r['mean_pass']) for r in S if r['i']==37))
