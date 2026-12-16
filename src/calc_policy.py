import json, pathlib, math
ROOT=pathlib.Path(__file__).resolve().parents[1]; OUT=ROOT/'out'
shop=json.loads((OUT/'shop_results.json').read_text(encoding='utf-8'))
res={}
def table(t,L,gmax=20):
    p=shop['Q2'][str(t)][str(L)]['per_refresh']; c=int(2 if t==1 else 3 if t in (2,3,4) else 4)
    rows=[]
    for g in range(c,gmax+1):
        k=g-c
        ph=1-(1-p)**k if k>0 else 0.0
        er=((1-(1-p)**k)/p) if k>0 else 0.0
        egold=er+ph*c
        rows.append({'budget':g,'refresh_gold_available':k,'hit_prob':ph,'expected_refreshes_until_hit_or_k':er,'expected_gold_spent':egold,'expected_leftover_if_no_hit':g-k})
    return {'target_tier':t,'shop_level':L,'price':c,'p_refresh':p,'rows':rows}
res['refresh_budget_table']={
    'T5_L5':table(5,5),'T6_L6':table(6,6),'T4_L4':table(4,4),'T3_L3':table(3,3),
}
res['upgrade_delay_rule']={
    'theorem':'每推迟一回合升本，升级价格恰好下降1资金（最低0）；因此只有当“本回合用这1金提升的战力/胜率”大于“提前一回合享有更高本商店的期望收益”时，推迟才更优。',
    'cost_of_one_round_delay':1,
    'examples_from_DP':{
        'L5_by_R9_cost':31,'L5_by_R10_cost':29,'L5_by_R11_cost':28,'L5_by_R12_cost':27,'L6_by_R12_cost':42,'L6_by_R13_cost':40,'L6_by_R14_cost':39,
    },
    'note':'从Q13 DP：L5截止R9最省31，拖到R12最省27（省4金但晚3回合）；L6截止R12最省42，拖到R14最省39。'
}
# sell/reserve logic: sell price 1, buy price 2-4; loss per flip; if sell to afford target, cost = target price - gold + number sold*1, and sold card value lost.
res['sell_to_buy_rule']='卖出任何干员仅得1金（购入价2/3/3/3/4/4），为凑钱卖非核心卡的净成本 = 目标价 - 现有金 + 卖出张数（资金） + 被卖卡的战力机会成本；只有目标卡的边际胜率 > 全部机会成本时才值得卖。'
(OUT/'policy_results.json').write_text(json.dumps(res,ensure_ascii=False,indent=1),encoding='utf-8')
for k in ['T5_L5','T6_L6']:
    d=res['refresh_budget_table'][k]; print(k, 'p',round(d['p_refresh'],4), [(r['budget'],round(r['hit_prob'],3),round(r['expected_gold_spent'],1)) for r in d['rows'] if r['budget'] in (4,6,8,10,12,15,20)])
print(res['upgrade_delay_rule']['examples_from_DP'])
