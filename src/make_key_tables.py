import json, pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]; OUT=ROOT/'out'
def L(n): return json.loads((OUT/n).read_text(encoding='utf-8'))
shop=L('shop_results.json'); econ=L('econ_results.json'); bonds=L('bonds_results.json'); combat=L('combat_results.json'); pol=L('policy_results.json'); sa=L('strategy_analysis.json'); st=L('strategy_results.json')
out=[]
def w(*args): out.append(' '.join(str(a) for a in args))
# Q1
w('## Q1 tier probs')
w('| 本 | 1阶 | 2阶 | 3阶 | 4阶 | 5阶 | 6阶 | 总份数 |')
w('|---:|---:|---:|---:|---:|---:|---:|---:|')
for lv in map(str,range(1,7)):
    d=shop['Q1']['by_level'][lv]; p=d['tier_probs']
    w('| '+lv+' | '+' | '.join(f"{100*p[str(t)]:.2f}%" for t in range(1,7))+f" | {d['total_copies']} |")
# Q2/Q3 selected
w('\n## Q2/Q3 target hit')
w('| 目标 | 本 | 单抽 | 单刷新 | 10次内 | n50 | n75 | n90 | n95 |')
w('|---|---:|---:|---:|---:|---:|---:|---:|---:|')
for t in range(1,7):
    lv=t
    q2=shop['Q2'][str(t)][str(lv)]; q3=shop['Q3'][str(t)][str(lv)]
    w(f"| {t}阶 | {lv} | {100*q2['per_slot']:.3f}% | {100*q2['per_refresh']:.3f}% | {100*q3['p_in_10']:.2f}% | {q3['n50']} | {q3['n75']} | {q3['n90']} | {q3['n95']} |")
# Q4
w('\n## Q4 triple expected')
w('| 目标 | 本 | 刷新均值 | 刷新SD | 购买金 | 总金 |')
w('|---|---:|---:|---:|---:|---:|')
for t in range(1,7):
    for lv in sorted(map(int,shop['Q4'][str(t)].keys())):
        if lv in (t,6):
            r=shop['Q4'][str(t)][str(lv)]
            w(f"| {t}阶 | {lv} | {r['refreshes_mean']:.1f} | {r['refreshes_sd']:.1f} | {r['purchase_gold']} | {r['total_gold']:.1f} |")
# Q5
w('\n## Q5 promotion')
for lv in ['1','2','3','4','5']:
    d=shop['Q5'][lv]
    w(f"L{lv}->T{d['reward_tier']} N={d['reward_tier_count']} specific={100*d['specific_hit']:.2f}% m2={100*d['group_hit']['2']:.1f}% m4={100*d['group_hit']['4']:.1f}% m6={100*d['group_hit']['6']:.1f}% m10={100*d['group_hit']['10']:.1f}%")
# Q7
w('\n## Q7 miracle')
for k in ['L5_T5','L6_T6','L5_T4']:
    d=shop['Q7'][k]; w(k, 'normal',round(100*d['normal_p'],2),'mir',round(100*d['miracle100_p'],2),'ratio',round(d['ratio'],2))
for L_ in [0,50,100,150,200]:
    d=shop['Q7'][f'free_chain_L{L_}']; w('free L',L_,round(d['p_free'],3),round(d['refreshes_per_paid'],3),round(d['effective_cost_per_refresh'],3))
# Q8
w('\n## Q8 coupon')
for k,v in shop['Q8'].items():
    w(k, {kk:round(vv['mean'],1) for kk,vv in v.items() if kk.startswith('collect')})
# Q9
w('\n## Q9 shared pool')
for k in ['T5_L5','T6_L6']:
    d=shop['Q9'][k]; w(k,'solo',round(100*d['solo_p_refresh'],3),'coop0',round(100*d['coop_no_hold'],3))
    for h in ['1','2','3']:
        w('  3mates each',h,d[f'3mates_each_{h}'])
# Q10
w('\n## Q10 bans')
for k in ['high_solo_core_split','low_solo_core_split','multi_standard_2addon_ban','multi_high_3core_4addon_ban','multi_high_5core_5addon_ban_sensitivity']:
    w(k,{kk:round(vv,2) if isinstance(vv,float) else vv for kk,vv in shop['Q10'][k].items() if kk in ('mean','sd','min','max')})
w('prob core',shop['Q10']['prob_core_available']); w('prob two',shop['Q10']['prob_two_cores_both_available']); w('op avail',shop['Q10']['operator_availability'])
# econ Q12
w('\n## Q12 reach')
for x in econ['Q12']['max_level_by_round']: w(x['round'],x['income'],x['max_level'],x['cost'],x['spends'],x['path'])
# Q13 frontier compact
w('\n## Q13 min cost frontier')
for t in ['2','3','4','5','6']:
    fr=econ['Q13']['min_cost_by_target_and_deadline'][t]
    w('T'+t, {R:(fr[R]['cost'],fr[R]['level_path']) for R in fr})
# Q14
w('\n## Q14 profiles')
for k,p in econ['Q14'].items():
    w(k, p.get('upgrade_cost'), p.get('shopping_budget_14'), p.get('slot_rounds'), p.get('level_path'), p.get('upgrade_spends'))
# Q15
w('\n## Q15 frontier')
w('n',econ['Q15']['n_final_pairs'],'front',len(econ['Q15']['pareto_frontier']))
for x in econ['Q15']['pareto_frontier']: w(x['upgrade_cost'],x['final_level'],x['slot_rounds'],x['upgrade_spends'])
# Q16,17,18,19
w('\n## Q16 capacity')
for k,v in econ['Q16']['per_profile'].items(): w(k, {kk:round(vv,1) for kk,vv in v.items() if kk in ('budget','units_if_all_cost_3','units_if_all_cost_4','golden_triples_cost12','refreshes_if_cost1')})
w('\n## Q17 payback')
for k,v in econ['Q17'].items():
    if isinstance(v,list): w(k,[(x['buy_round'],x['net_gain_by_R14']) for x in v if x['buy_round'] in (1,3,6,9,11,12,13,14)])
w('\n## Q19 justin', econ['Q19']['small_justin']['if_next_round_r_plus_X'], econ['Q19']['small_justin']['if_next_round_r_plus_X_plus_1'])
# bonds
w('\n## Q24 swift')
for L_ in ['L0','L20','L40','L60','L80','L100']:
    d=bonds['Q24']['table'][L_]; w(L_, round(d['p_refund'],3), {k:round(d[k],3) for k in d if k.startswith('cycle')})
# combat key tables
w('\n## Q30 survival p=.15/.18/.20')
for hp in ['18','22','24','25','28','40']:
    w(hp, {p:round(combat['Q30']['by_hp'][hp][p]['alive_to_boss'],4) for p in ['p0.12','p0.15','p0.18','p0.2']})
w('\n## Q31 boss HP & DPS req R20 / hidden')
for lv in ['14','20']:
    for b,d in combat['Q31']['levels'][lv].items():
        w(lv,b,d['hp'],round(d['dps_req_R0']),round(d['dps_req_R20']),round(d['dps_req_R40']),d['hidden_hp'], round(d['hidden_dps_req_R20']) if d['hidden_dps_req_R20'] else None)
w('\n## Q32')
for k,v in combat['Q32']['solo_layer_prob'].items(): w(k,round(v,3))
for k,v in combat['Q32']['multi_team_layer_prob'].items(): w(k,round(v,3))
w('\n## Q33 carry')
w(combat['Q33']['carry_threshold_examples'])
w('\n## Q34')
for q,d in combat['Q34']['table'].items(): w(q,{k:round(v,3) if isinstance(v,float) else v for k,v in d.items()})
w('\n## Q36 RL boss_main best/worst')
for b,d in combat['Q36']['boss_main'].items():
    s=sorted(d.items(), key=lambda x:-x[1]['win_rate']); w(b,'best',s[0], 'worst', s[-1])
w('\n## Strategy analysis')
w('Q37', {k:v for k,v in sa['Q37'].items() if k!='hp40_vs_24_survival'})
w('Q39', sa['Q39']['mean_pass_by_level'])
w('Q41 ceil', [(n,round(p*100,1)) for n,p in sa['Q41']['highest_ceiling_SP20_pass_high']])
w('Q41 floor20', [(n,round(p*100,1)) for n,p in sa['Q41']['highest_floor_SP20_pass_low']])
w('Q41 floor11', [(n,round(p*100,1)) for n,p in sa['Q41']['highest_floor_SP11_pass_low']])
w('Q41 coop', sa['Q41']['coop_best'])
w('\n## Q42 refresh budget')
for key in ['T5_L5','T6_L6']:
    d=pol['refresh_budget_table'][key]; w(key,[(r['budget'],round(100*r['hit_prob'],1),round(r['expected_gold_spent'],1)) for r in d['rows'] if r['budget'] in (4,6,8,10,12,15,20)])
(OUT/'key_tables.md').write_text('\n'.join(out),encoding='utf-8')
print('written', len(out), 'lines')
