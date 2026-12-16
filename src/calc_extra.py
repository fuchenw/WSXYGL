import json, pathlib, math
ROOT=pathlib.Path(__file__).resolve().parents[1]; OUT=ROOT/'out'
# ---- Q19 小贾斯汀: random 1-6 gold, cooldown X rounds ----
def justin(next_gap):
    # V(r): expected future gold from start of round r (1..14), available; E[r]: expected uses
    from functools import lru_cache
    @lru_cache(None)
    def V(r):
        if r>14: return 0.0
        # use always when available? compare use vs skip; since gains positive and no cost, use dominates
        return sum((x + V(r+x+next_gap))/6.0 for x in range(1,7))
    @lru_cache(None)
    def U(r):
        if r>14: return 0.0
        return 1 + sum(U(r+x+next_gap) for x in range(1,7))/6.0
    return V(1), U(1)
for gap,label in [(0,'next_round=r+X'),(1,'next_round=r+X+1 (cooldown X full rounds)')]:
    v,u=justin(gap); print('justin',label,round(v,3),round(u,3))
econ=json.loads((OUT/'econ_results.json').read_text(encoding='utf-8'))
econ['Q19']={'small_justin':{'rule':'每回合可用时使用；获得X~U{1..6}资金，冷却X回合。',
                             'if_next_round_r_plus_X':{'expected_gold_14':justin(0)[0],'expected_uses':justin(0)[1]},
                             'if_next_round_r_plus_X_plus_1':{'expected_gold_14':justin(1)[0],'expected_uses':justin(1)[1]},
                             'note':'无直接成本，期望总金币约10-12；前期到账越早价值越高。'}}
(OUT/'econ_results.json').write_text(json.dumps(econ,ensure_ascii=False,indent=1),encoding='utf-8')

# ---- Q24 Swift bond ----
def swift_cycle(cost, p, extra_all=0.0):
    # Each skill end: with prob p refund 12 SP; with all-bonds 40-layer: "all operators skill end have equal probability additionally recover 15 SP" -> model as 50% chance +15 SP
    refund = p*12 + extra_all*15
    # expected skill cycle time with SP regen 1/s, ignore initial SP; cycle SP needed = cost, refund reduces next cycle need
    eff_cost = max(0.0, cost - refund)
    return eff_cost / cost  # cycle time ratio vs no bond
bonds=json.loads((OUT/'bonds_results.json').read_text(encoding='utf-8'))
q24={'formula':'技能结束时以 p=(0.20+0.0035L) 概率回复12技力；达到40层后所有干员技能结束“等概率”额外回复15技力（本报告按50%概率建模，标注为假设）。循环时间比≈max(0, C-p*12-extra)/C，C为技能消耗。',
     'table':{}}
for L in [0,20,40,60,80,100]:
    p=0.20+0.0035*L; extra=0.5 if L>=40 else 0.0
    q24['table'][f'L{L}']={'p_refund':p,'extra15_prob_model':extra,'cycle_ratio_skill_cost_20':swift_cycle(20,p,extra),'cycle_ratio_skill_cost_30':swift_cycle(30,p,extra),'cycle_ratio_skill_cost_40':swift_cycle(40,p,extra),'cycle_ratio_skill_cost_60':swift_cycle(60,p,extra)}
bonds['Q24']=q24
(OUT/'bonds_results.json').write_text(json.dumps(bonds,ensure_ascii=False,indent=2),encoding='utf-8')
print('swift L0/L20/L40/L60 cost30', [round(q24['table'][f'L{L}']['cycle_ratio_skill_cost_30'],3) for L in [0,20,40,60]])
