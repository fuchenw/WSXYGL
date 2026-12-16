import json, pathlib, math, itertools
from collections import defaultdict
ROOT = pathlib.Path(__file__).resolve().parents[1]
P = ROOT / 'data' / 'sp'; OUT = ROOT / 'out'
def load(n): return json.loads((P / n).read_text(encoding='utf-8'))
cfg = load('v3_1_1_config.json')
INCOME = cfg['economy']['income'][1:15]  # index r-1
BASE = [None, 5, 8, 11, 12, 13]  # BASE[L] cost to go L -> L+1
SLOTS = [0, 3, 4, 4, 5, 5, 5]
SLOTS_LOW = [0, 3, 4, 4, 4, 4, 5]
TIER_VAL = [0, 10, 12.5, 15, 18, 21.5, 25]  # simulator's TIER_POWER anchor
PRICE = [0, 2, 3, 3, 3, 4, 4]

def cum_income(r): return sum(INCOME[:r])

# shop tier probs under M_copy
N = {1:20,2:24,3:27,4:27,5:26,6:20}
CP = {1:12,2:14,3:18,4:16,5:8,6:5}
TC = {t: N[t]*CP[t] for t in N}
def tier_probs(L):
    M = sum(TC[t] for t in range(1,L+1))
    return {t: (TC[t]/M if t<=L else 0.0) for t in range(1,7)}
def quality(L):
    pr = tier_probs(L)
    vbar = sum(pr[t]*TIER_VAL[t] for t in range(1,7))
    cbar = sum(pr[t]*PRICE[t] for t in range(1,7))
    vmax = max((TIER_VAL[t]/PRICE[t], t) for t in range(2,7) if pr[t]>0.05) if L>=2 else (TIER_VAL[1]/PRICE[1],1)
    return vbar/cbar, vmax
Q = {L: quality(L) for L in range(1,7)}

def upgrade_options(L, d, income):
    """Enumerate (k, cost) for k upgrades this round, respecting cash."""
    out = []
    k = 0; cost = 0
    d_eff = d
    while L + k < 6:
        c = max(0, BASE[L+k] - d_eff)
        if cost + c > income: break
        cost += c; k += 1
        out.append((k, cost))
        d_eff = 0
    out = [(0,0)] + out
    return out

def dp_min_cost(R, income=INCOME, base=None):
    """DP through rounds 1..R; returns dict final states -> (cost, path list of level after round, upgrade spends list)."""
    base = base or BASE
    # state at start of round r: (L,d) -> (cost, path_levels_after_each_round, spend_list)
    states = {(1,0): (0, [], [])}
    for r in range(1, R+1):
        inc = income[r-1]
        new = {}
        for (L,d),(cost,path,spends) in states.items():
            # enumerate upgrades
            opts = []; k=0; csum=0; de=d
            while L+k < 6:
                c = max(0, base[L+k] - de)
                if csum + c > inc: break
                csum += c; k += 1; opts.append((k,csum)); de = 0
            opts = [(0,0)] + opts
            for k,sp in opts:
                L2 = L+k
                d2 = (d+1) if k==0 else 0
                key = (L2, d2)
                ncost = cost + sp
                if key not in new or ncost < new[key][0]:
                    new[key] = (ncost, path+[L2], spends+[sp])
        states = new
    return states

def best_reach(states, target):
    cands = [(cost, key, path, spends) for key,(cost,path,spends) in states.items() if key[0] >= target]
    if not cands: return None
    cost, key, path, spends = min(cands, key=lambda x: (x[0], -x[1][0]))
    return {'cost': cost, 'level_path': path, 'spends': spends, 'final_state': key}

res = {}
# Q11
res['Q11'] = {
    'income_rounds_1_14': INCOME,
    'total_income_14': sum(INCOME),
    'cumulative_income': [cum_income(r) for r in range(1,15)],
    'income_formula': 'min(3 + r, 11)',
    'boss_round_income': INCOME[13],
    'note': '第14回合为领袖轮，开战前仍有休整期与收入。',
}

# Q12 max level reachable each round
states = {(1,0): (0, [], [])}
max_by_round = []
all_states_by_round = {}
for r in range(1,15):
    inc = INCOME[r-1]; new = {}
    for (L,d),(cost,path,spends) in states.items():
        opts = []; k=0; csum=0; de=d
        while L+k < 6:
            c = max(0, BASE[L+k] - de)
            if csum + c > inc: break
            csum += c; k += 1; opts.append((k,csum)); de = 0
        opts = [(0,0)] + opts
        for k,sp in opts:
            L2=L+k; d2=(d+1) if k==0 else 0; key=(L2,d2)
            # keep lower cost path, tie -> higher previous etc
            if key not in new or cost+sp < new[key][0]:
                new[key]=(cost+sp, path+[L2], spends+[sp])
    states = new
    all_states_by_round[r] = states
    maxL = max(L for L,d in states)
    # pick a path achieving maxL with min cost
    best = min(((c,p,s) for (L,d),(c,p,s) in states.items() if L==maxL), key=lambda x:x[0])
    max_by_round.append({'round': r, 'income': inc, 'max_level': maxL, 'cost': best[0], 'path': best[1], 'spends': best[2]})
res['Q12'] = {'max_level_by_round': max_by_round}

# Q13/Q14: min cost to reach target level by deadline
frontier = {}
for target in range(2,7):
    frontier[target] = {}
    for R in range(1,15):
        st = dp_min_cost(R)
        b = best_reach(st, target)
        if b:
            b['total_income_to_R'] = cum_income(R)
            b['shopping_budget_to_R'] = cum_income(R) - b['cost']
            frontier[target][R] = b
res['Q13'] = {'min_cost_by_target_and_deadline': frontier}

# enumerate ALL feasible policies once with state (L,d,sr) keeping min cost per exact state; collect final records
states = {(1,0,0): (0, [], [])}
snapshots = {}
for r in range(1,15):
    inc = INCOME[r-1]; new = {}
    for (L,d,sr),(cost,levels,spends) in states.items():
        opts=[]; k=0; csum=0; de=d
        while L+k<6:
            c=max(0,BASE[L+k]-de)
            if csum+c>inc: break
            csum+=c; k+=1; opts.append((k,csum)); de=0
        opts=[(0,0)]+opts
        for k,sp in opts:
            L2=L+k; d2=(d+1) if k==0 else 0; sr2=sr+SLOTS[L2]
            key=(L2,d2,sr2); nc=cost+sp
            if key not in new or nc<new[key][0]:
                new[key]=(nc, levels+[L2], spends+[sp])
    states=new
    snapshots[r]=states
# final policies: from round-14 states, for each (L,sr) min cost
final_policies=[]
for (L,d,sr),(cost,levels,spends) in states.items():
    final_policies.append({'final_level':L,'slot_rounds':sr,'upgrade_cost':cost,'level_path':levels,'upgrade_spends':spends})
# canonical profiles via constraint on levels-at-deadline; tie-break min cost, then max slot_rounds
def profile(name, target, deadline, exact_at_deadline=None):
    cands=[]
    # Re-run DP with checkpoints? Easier: reconstruct from snapshot at deadline and continue optimally no-upgrade? Instead use snapshots at deadline.
    # For policy that reaches target by deadline, then no more upgrades: take states at deadline with L>=target (or ==), append constant.
    for (L,d,sr),(cost,levels,spends) in snapshots[deadline].items():
        if (exact_at_deadline is not None and L != exact_at_deadline) or (exact_at_deadline is None and L < target): continue
        full_levels = levels + [L]*(14-deadline)
        full_spends = spends + [0]*(14-deadline)
        if exact_at_deadline is not None and target is not None and L < target: continue
        cands.append({'upgrade_cost':cost,'level_path':full_levels,'upgrade_spends':full_spends})
    if not cands: return None
    cands.sort(key=lambda x:(x['upgrade_cost'], -sum(SLOTS[L] for L in x['level_path']), -x['level_path'][-1]))
    b = cands[0]
    levels=b['level_path']; spends=b['upgrade_spends']
    return {
        'name': name, 'target': target, 'deadline': deadline,
        'upgrade_cost': b['upgrade_cost'], 'shopping_budget_14': sum(INCOME) - b['upgrade_cost'],
        'level_path': levels, 'upgrade_spends': spends,
        'rounds_at_level': {str(L): sum(1 for x in levels if x==L) for L in range(1,7)},
        'slot_rounds': sum(SLOTS[x] for x in levels),
    }
profiles = {}
profiles['rush_L6_earliest_R12'] = profile('rush_L6_earliest_R12', 6, 12)
profiles['economy_L6_R14'] = profile('economy_L6_R14', 6, 14)
profiles['L5_by_R9'] = profile('L5_by_R9', 5, 9)
profiles['L5_by_R10'] = profile('L5_by_R10', 5, 10)
profiles['L5_by_R12'] = profile('L5_by_R12', 5, 12)
profiles['L4_by_R7'] = profile('L4_by_R7', 4, 7)
profiles['L4_by_R9'] = profile('L4_by_R9', 4, 9)
profiles['L3_by_R4'] = profile('L3_by_R4', 3, 4)
# add Pareto-best "max slots" and "min cost L6" from full enumeration below
res['Q14'] = profiles

# Q15 multi-objective Pareto frontier: enumerate all feasible upgrade policies (min cost per (L, slot_rounds))
# state (L,d,slot_rounds) -> (cost, levels, spends)
states = {(1,0,0): (0, [], [])}
for r in range(1,15):
    inc = INCOME[r-1]; new = {}
    for (L,d,sr),(cost,levels,spends) in states.items():
        opts=[]; k=0; csum=0; de=d
        while L+k<6:
            c=max(0,BASE[L+k]-de)
            if csum+c>inc: break
            csum+=c; k+=1; opts.append((k,csum)); de=0
        opts=[(0,0)]+opts
        for k,sp in opts:
            L2=L+k; d2=(d+1) if k==0 else 0; sr2=sr+SLOTS[L2]
            key=(L2,d2,sr2); nc=cost+sp
            if key not in new or nc<new[key][0]:
                new[key]=(nc, levels+[L2], spends+[sp])
    states=new
# best (min cost) for each (final level, slot_rounds)
by_pair = {}
for (L,d,sr),(cost,levels,spends) in states.items():
    key=(L,sr)
    if key not in by_pair or cost < by_pair[key]['upgrade_cost']:
        by_pair[key]={'final_level':L,'slot_rounds':sr,'upgrade_cost':cost,'level_path':levels,'upgrade_spends':spends,
                      'tier_exposure': sum(SLOTS[levels[i]]*Q[levels[i]][0] for i in range(14))}
all_pol = list(by_pair.values())
# Pareto frontier on (cost min, final_level max, slot_rounds max)
def dominated(a,b):
    # b dominates a
    return (b['upgrade_cost']<=a['upgrade_cost'] and b['final_level']>=a['final_level'] and b['slot_rounds']>=a['slot_rounds']
            and (b['upgrade_cost']<a['upgrade_cost'] or b['final_level']>a['final_level'] or b['slot_rounds']>a['slot_rounds']))
front = [a for a in all_pol if not any(dominated(a,b) for b in all_pol)]
front.sort(key=lambda x:(x['upgrade_cost'], x['final_level'], x['slot_rounds']))
# representative extremes
max_slots = max(all_pol, key=lambda x:(x['slot_rounds'], -x['upgrade_cost']))
min_cost_L6 = min([x for x in all_pol if x['final_level']==6], key=lambda x:x['upgrade_cost'])
min_cost_L5 = min([x for x in all_pol if x['final_level']==5], key=lambda x:x['upgrade_cost'])
res['Q14']['max_slot_rounds_policy'] = max_slots
res['Q14']['min_cost_L6_policy'] = min_cost_L6
res['Q15'] = {
    'n_final_pairs': len(all_pol),
    'pareto_frontier': front,
    'max_slot_rounds_policy': max_slots,
    'min_cost_L6_policy': min_cost_L6,
    'min_cost_L5_policy': min_cost_L5,
    'note': 'Pareto frontier over (upgrade cost min, final shop level max, cumulative shop slot-rounds max). 不存在单一最优升本路径；按目标选择。',
}

# Q16 purchase capacity
def capacity(profile_name, p):
    B = p.get('shopping_budget_14', sum(INCOME) - p['upgrade_cost'])
    return {
        'budget': B,
        'units_if_all_cost_2': B/2, 'units_if_all_cost_3': B/3, 'units_if_all_cost_4': B/4,
        'tier5_units_if_all_cost_4': B/4, 'golden_triples_cost12': B/12, 'golden_triples_cost9': B/9,
        'equipment_if_cost2': B/2, 'refreshes_if_cost1': B,
    }
res['Q16'] = {
    'per_profile': {k: capacity(k,p) for k,p in profiles.items()},
    'note': '购物预算=14回合总收入126-升级总花费；未扣除刷新与装备，故为上限。',
}

# Q17 payback
pay = {}
for item, cost, inc in [('精打细算玩偶(普通)',3,1),('精打细算玩偶(进阶)',6,2),('骑士储蓄罐(平均3.5)',3,0)]:
    if inc>0:
        rows=[]
        for r in range(1,15):
            n = 14-r
            rows.append({'buy_round': r, 'remaining_pay_rounds': n, 'net_gain_by_R14': n*inc - cost, 'payback_rounds': math.ceil(cost/inc)})
        pay[item] = rows
    else:
        pay[item] = {'note': '一次性随机1~6资金，期望3.5，价格3 -> 期望净收益+0.5，且无回报周期；仅前期强。'}
pay['内部货源(天空盒)'] = {'saving_per_round': 1, 'max_saving_14': 14, 'break_even_if_buy_one_item_per_round_from_R1': '即时(0成本指令)'}
pay['天空盒(策略)'] = {'note': '同上：每回合首件装备-1，13-14回合最高省13-14金；若每回合都买装备。'}
res['Q17'] = pay

# Q18 坎诺特
q18 = {'mechanism': '每回合剩余资金可继承；回合结束时余额>=5则下回合额外+1。',
       'max_extra_interest': 12,
       'max_interest_case': 'R1收入4留4(<5) + R2收入5 => 余额9>=5；R3..R14共12次+1。',
       'principal_required': 5,
       'payback_if_lock_5_gold': '若不锁定这5金用于当回合购物，+1/回合需要5回合回本；但本金可在之后花掉，锁定成本只是时间价值。',
       'spend_rule': '若某回合把余额花到<5，则失去该回合结算的+1利息。'}
res['Q18'] = q18

# Q19 远见 / 助力 / 奇迹 economy quick table
q19 = {}
# 远见: +2 gold per 10 layers; discounts 80/150 (price -1 each for 远见 ops)
for layers in [10,20,40,60,80,100,120,150,200]:
    q19.setdefault('vision', []).append({'layers': layers, 'gold_from_layer': 2*(layers//10), 'discount_per_vision_unit': (1 if layers>=80 else 0)+(1 if layers>=150 else 0)})
# if reach 80 layers at round r, remaining rounds 14-r, and buy k vision units per round? simple table max saving for 1 purchase/round
for L in [0,40,80,100,150]:
    pass
res['Q19'] = q19

(OUT / 'econ_results.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
print('Q11 total', res['Q11']['total_income_14'])
print('Q12 max level by round', [(x['round'], x['max_level'], x['cost'], x['spends']) for x in max_by_round])
for t in [2,3,4,5,6]:
    print('frontier target', t, [(R, frontier[t][R]['cost'], frontier[t][R]['level_path']) for R in sorted(frontier[t])][:8])
print('profiles:')
for k,p in profiles.items():
    if 'upgrade_spends' in p:
        print(k, 'cost', p['upgrade_cost'], 'budget', p.get('shopping_budget_14', sum(INCOME)-p['upgrade_cost']), 'levels', p['level_path'], 'spends', p['upgrade_spends'], 'slot_rounds', p['slot_rounds'])
    else:
        print(k, 'cost', p['upgrade_cost'], 'slot_rounds', p['slot_rounds'], 'levels?', 'level_path' in p)
print('Q15 quality', {L: round(Q[L][0],3) for L in Q})
print('Q15 n pairs', len(all_pol), 'frontier size', len(front))
for x in front: print('  front', x['upgrade_cost'], 'L', x['final_level'], 'slots', x['slot_rounds'], x['upgrade_spends'])
print('max slots', max_slots['slot_rounds'], max_slots['upgrade_cost'], max_slots['level_path'])
