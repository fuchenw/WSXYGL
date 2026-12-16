import json, pathlib, math, statistics
from scipy.stats import norm, binom, spearmanr
ROOT=pathlib.Path(__file__).resolve().parents[1]; OUT=ROOT/'out'
st=json.loads((OUT/'strategy_results.json').read_text(encoding='utf-8'))
S=st['strategies']; tau=st['tau']; sigma=st['sigma']
res={}
# Q37 HP stats
hps=[r['hp'] for r in S]
res['Q37']={'n':len(S),'min':min(hps),'max':max(hps),'mean':sum(hps)/len(hps),'median':statistics.median(hps),
            'counts':{str(h):hps.count(h) for h in sorted(set(hps))},
            'hp40_vs_24_survival':{}}
for p in [0.08,0.10,0.12,0.15,0.18,0.20]:
    res['Q37']['hp40_vs_24_survival'][f'p{p}']={'hp24':float(binom.cdf(23,130,p)),'hp40':float(binom.cdf(39,130,p)),'delta':float(binom.cdf(39,130,p)-binom.cdf(23,130,p))}
# Q38 table already in strategy results; summary by tag / category
res['Q38']={'weights':st['weights'],'formula':'z_raw = c0 + 0.50*(G/15) + 0.55*(L/60) + 0.85*ln(M)/ln(1.20) + 0.50*((HP-26)/8) + E - R'}
# Q39 pass table summary: top/bottom, means by level
res['Q39']={'mean_pass_by_level':{},'ranked':[]}
for d in ['11','14','16','20']:
    vals=[r['pass'][d] for r in S if r['solo_ok']]
    res['Q39']['mean_pass_by_level'][d]={'mean':sum(vals)/len(vals),'median':statistics.median(vals),'min':min(vals),'max':max(vals)}
for r in sorted(S,key=lambda x:x['rank']):
    res['Q39']['ranked'].append({'rank':r['rank'],'name':r['name'],'hp':r['hp'],'tag':r['tag'],'pass':r['pass'],'pass_high':r['pass_high'],'pass_low':r['pass_low'],'mean_pass':r['mean_pass']})
# Q41 optimal strategies
solo=[r for r in S if r['solo_ok']]
res['Q41']={
 'global_best_by_mean': [r['name'] for r in sorted(solo,key=lambda x:-x['mean_pass'])[:8]],
 'best_at_each_level': {d: sorted(solo,key=lambda x:-x['pass'][d])[:6] and [r['name'] for r in sorted(solo,key=lambda x:-x['pass'][d])[:6]] for d in ['11','14','16','20']},
 'highest_ceiling_SP20_pass_high': [(r['name'], r['pass_high']['20']) for r in sorted(solo,key=lambda x:-x['pass_high']['20'])[:8]],
 'highest_floor_SP20_pass_low': [(r['name'], r['pass_low']['20']) for r in sorted(solo,key=lambda x:-x['pass_low']['20'])[:8]],
 'highest_floor_SP11_pass_low': [(r['name'], r['pass_low']['11']) for r in sorted(solo,key=lambda x:-x['pass_low']['11'])[:8]],
 'maximin_over_levels': [(r['name'], min(r['pass'].values())) for r in sorted(solo,key=lambda x:-min(x['pass'].values()))[:8]],
 'coop_best': [(r['name'], round(r['coop_score'],2)) for r in sorted(S,key=lambda x:-x['coop_score'])[:10]],
}
# sensitivity / rank stability
base_rank=[r['name'] for r in sorted(solo,key=lambda x:-x['mean_pass'])]
def ranking_for(z_fn, sig=sigma):
    taus={d:2.8 - sig*norm.ppf(p) for d,p in {11:0.91,14:0.80,16:0.54,20:0.41}.items()}
    zt=max(z_fn(r) for r in solo)
    vals=[]
    for r in solo:
        z=2.8+(z_fn(r)-zt)
        mp=sum(float(norm.cdf((z-taus[d])/sig)) for d in [11,14,16,20])/4
        vals.append((r['name'],mp))
    vals.sort(key=lambda x:-x[1])
    return [x[0] for x in vals]
# z_raw reconstruction helper from scores
w=st['weights']
def zraw(r):
    return w['c0']+w['wG']*r['G']/15+w['wL']*r['L']/60+w['wM']*math.log(r['M'])/math.log(1.2)+w['wH']*(r['hp']-26)/8+r['E']-r['R']
solo_scores=[r for r in S if r['solo_ok']]
res['sensitivity']={'sigma':{},'weights':{}}
for sig in [0.85,1.0,1.15,1.3,1.5]:
    rk=ranking_for(zraw,sig)
    # spearman vs base using common names
    common=[n for n in base_rank if n in rk]
    rho=spearmanr([common.index(n) for n in common],[rk.index(n) for n in common]).correlation
    top10=len(set(base_rank[:10])&set(rk[:10]))
    res['sensitivity']['sigma'][str(sig)]={'spearman':float(rho),'top10_overlap':top10,'top5':rk[:5]}
for key,fac in [('wG',0.8),('wG',1.2),('wL',0.8),('wL',1.2),('wM',0.8),('wM',1.2),('wH',0.8),('wH',1.2)]:
    def zf(r,key=key,fac=fac):
        ww=dict(w); ww[key]=ww[key]*fac
        return ww['c0']+ww['wG']*r['G']/15+ww['wL']*r['L']/60+ww['wM']*math.log(r['M'])/math.log(1.2)+ww['wH']*(r['hp']-26)/8+r['E']-r['R']
    rk=ranking_for(zf)
    rho=spearmanr([base_rank.index(n) for n in base_rank],[rk.index(n) for n in base_rank]).correlation
    res['sensitivity']['weights'][f'{key}x{fac}']={'spearman':float(rho),'top10_overlap':len(set(base_rank[:10])&set(rk[:10])),'top5':rk[:5]}
(OUT/'strategy_analysis.json').write_text(json.dumps(res,ensure_ascii=False,indent=1),encoding='utf-8')
print('Q37', res['Q37'])
print('Q39 mean by level', res['Q39']['mean_pass_by_level'])
print('Q41 best each', res['Q41']['best_at_each_level'])
print('ceiling', res['Q41']['highest_ceiling_SP20_pass_high'])
print('floor SP20', res['Q41']['highest_floor_SP20_pass_low'])
print('maximin', res['Q41']['maximin_over_levels'])
print('sensitivity sigma', {k:(round(v['spearman'],3),v['top10_overlap'],v['top5']) for k,v in res['sensitivity']['sigma'].items()})
print('sensitivity weights', {k:(round(v['spearman'],3),v['top10_overlap']) for k,v in res['sensitivity']['weights'].items()})
