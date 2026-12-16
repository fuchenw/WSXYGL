import json, pathlib, math, random, itertools
from math import comb
from scipy.stats import hypergeom
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
P = ROOT / 'data' / 'sp'
OUT = ROOT / 'out'
OUT.mkdir(exist_ok=True)

def load(n): return json.loads((P / n).read_text(encoding='utf-8'))

chess_raw = load('v3_1_1_chess.json')
bonds_raw = load('v3_1_1_bonds.json')
cfg = load('v3_1_1_config.json')
econ = cfg['economy']

# 144 real, non-DIY operators (exclude golden forms and DIY slots)
roster = [c for c in chess_raw.values() if not c['isGolden'] and not c['isDiy']]
roster.sort(key=lambda c: (c['tier'], c['name']))
TIERS = [1,2,3,4,5,6]
N = {t: sum(1 for c in roster if c['tier']==t) for t in TIERS}
COPIES = {int(k): int(v) for k, v in econ['poolCopies'].items()}
PRICE = {1:2, 2:3, 3:3, 4:3, 5:4, 6:4}
SELL = {t:1 for t in TIERS}
SLOTS = {int(k): int(v['chess']) for k, v in cfg['modes']['mode_single_5']['shopSlots'].items()}
SLOTS_LOW = {int(k): int(v['chess']) for k, v in cfg['modes']['mode_multi_funny']['shopSlots'].items()}
UPGRADE = {int(k): v for k, v in zip(range(1,6), cfg['modes']['mode_single_5']['upgradePrices'])}
UPGRADE_LOW = {int(k): v for k, v in zip(range(1,6), cfg['modes']['mode_multi_funny']['upgradePrices'])}
INCOME = cfg['economy']['income'][1:15]
TOTAL_COPIES_TIER = {t: N[t]*COPIES[t] for t in TIERS}
TOTAL_COPIES = sum(TOTAL_COPIES_TIER.values())

def pool_up_to(L, counts=None):
    """Total copies in enabled tiers <= L (copy-weighted model M_copy)."""
    counts = counts or {t: N[t]*COPIES[t] for t in TIERS}
    return sum(counts[t] for t in TIERS if t <= L)

def tier_dist(L, counts=None, slots=None):
    counts = counts or TOTAL_COPIES_TIER
    M = pool_up_to(L, counts)
    return {t: counts[t]/M for t in TIERS if t <= L}

def specific_slot_prob(L, t, counts=None):
    """Per-slot probability for one fixed operator of tier t at shop level L (copy-weighted)."""
    if t > L: return 0.0
    counts = counts or TOTAL_COPIES_TIER
    return COPIES[t] / pool_up_to(L, counts)

def refresh_hit_prob(L, t, slots=None, counts=None):
    """P(at least one copy of a fixed operator of tier t in one shop refresh) without replacement."""
    if t > L: return 0.0
    counts = counts or TOTAL_COPIES_TIER
    s = slots if slots is not None else SLOTS[L]
    M = pool_up_to(L, counts)
    c = COPIES[t]
    if M - c < s: return 1.0
    return 1.0 - comb(M-c, s) / comb(M, s)

def n_for_confidence(p, conf):
    return math.ceil(math.log(1-conf) / math.log(1-p))

def triple_expected(L, t, slots=None, counts=None):
    """Exact expected #refreshes and variance to buy 3 copies of a fixed operator of tier t.
    Policy: buy every copy that appears, starting from 0 held; pool shrinks by copies held.
    Hypergeometric draws per refresh; self-loop when k=0."""
    if t > L: return None
    counts = counts or TOTAL_COPIES_TIER
    s = slots if slots is not None else SLOTS[L]
    M0 = pool_up_to(L, counts)
    c0 = COPIES[t]
    E = [0.0, 0.0, 0.0, 0.0]   # E[h], h copies held; h=3 absorbing
    E2 = [0.0, 0.0, 0.0, 0.0]
    dists = {}
    for h in [2, 1, 0]:
        M = M0 - h
        K = c0 - h
        pmf = hypergeom.pmf(np.arange(0, s+1), M, K, s)
        dists[h] = pmf
        p0 = float(pmf[0])
        num = 1.0
        for k in range(1, s+1):
            pk = float(pmf[k])
            if pk <= 0: continue
            h2 = min(3, h+k)
            num += pk * E[h2]
        E[h] = num / (1 - p0)
        # E[T^2] = 1 + 2 E[T'] + E[T'^2], where T' has self-loop k=0
        exp_next = p0 * E[h] + sum(float(pmf[k]) * E[min(3, h+k)] for k in range(1, s+1) if pmf[k] > 0)
        num2 = 1.0 + 2.0 * exp_next + sum(float(pmf[k]) * E2[min(3, h+k)] for k in range(1, s+1) if pmf[k] > 0)
        E2[h] = num2 / (1 - p0)
    var = max(0.0, E2[0] - E[0]**2)
    return {'refreshes_mean': E[0], 'refreshes_sd': math.sqrt(var),
            'purchase_gold': 3*PRICE[t], 'refresh_gold': E[0], 'total_gold': 3*PRICE[t] + E[0]}

def promotion_hit_specific(L, Nt=None):
    """After promotion at shop level L, 3 distinct choices of tier L+1 (max 6)."""
    T = min(L+1, 6)
    n = Nt or N[T]
    return T, 3.0 / n

def promotion_hit_group(L, m, Nt=None):
    T = min(L+1, 6)
    n = Nt or N[T]
    if n - m < 3: return T, 1.0
    return T, 1.0 - comb(n-m, 3)/comb(n, 3)

res = {}

# ---------- Q1 ----------
q1 = {}
for L in TIERS:
    d = tier_dist(L)
    q1[L] = {
        'tier_probs': {str(t): d.get(t, 0.0) for t in TIERS},
        'total_copies': pool_up_to(L),
        'slots': SLOTS[L],
        'expected_cards_by_tier': {str(t): SLOTS[L]*d.get(t,0.0) for t in TIERS},
    }
res['Q1'] = {'roster_counts': N, 'copies_per_op': COPIES, 'tier_copies': TOTAL_COPIES_TIER, 'by_level': q1}

# ---------- Q2 ----------
q2 = {}
for t in TIERS:
    q2[t] = {}
    for L in TIERS:
        if L < t: continue
        ps = specific_slot_prob(L, t)
        pr = refresh_hit_prob(L, t)
        q2[t][L] = {'per_slot': ps, 'per_refresh': pr, 'slots': SLOTS[L]}
res['Q2'] = {str(k): v for k, v in q2.items()}

# ---------- Q3 ----------
q3 = {}
for t in TIERS:
    q3[t] = {}
    for L in TIERS:
        if L < t: continue
        p = refresh_hit_prob(L, t)
        q3[t][L] = {
            'p_refresh': p,
            'n50': n_for_confidence(p, .5), 'n75': n_for_confidence(p, .75),
            'n90': n_for_confidence(p, .90), 'n95': n_for_confidence(p, .95),
            'p_in_10': 1 - (1-p)**10,
        }
res['Q3'] = {str(k): v for k, v in q3.items()}

# ---------- Q4 ----------
q4 = {}
for t in TIERS:
    q4[t] = {}
    for L in TIERS:
        if L < t: continue
        r = triple_expected(L, t)
        if r: q4[t][L] = r
res['Q4'] = {str(k): v for k, v in q4.items()}

# ---------- Q5 ----------
q5 = {}
for L in range(1, 6):
    T = min(L+1, 6)
    d = {'reward_tier': T, 'reward_tier_count': N[T]}
    d['specific_hit'] = 3.0 / N[T]
    d['expected_rewards_specific'] = N[T] / 3.0
    d['group_hit'] = {str(m): promotion_hit_group(L, m)[1] for m in [2,3,4,5,6,8,10]}
    # exact distribution of #desired cards in 3 choices
    for m in [4,6]:
        dist = {}
        for j in range(0, min(3,m)+1):
            dist[j] = comb(m, j)*comb(N[T]-m, 3-j)/comb(N[T], 3)
        d[f'group_{m}_dist'] = dist
        d[f'group_{m}_expected'] = 1.0 / d['group_hit'][str(m)]
    q5[L] = d
q5[6] = {'reward_tier': 6, 'note': '满级三合一奖励仍为3名6阶(从略)'}
res['Q5'] = q5

# ---------- Q6 ----------
# Direct search at L5 for a fixed T5 target
p_direct5 = refresh_hit_prob(5, 5)
direct5 = {'p_refresh': p_direct5, 'expected_refresh_gold': 1/p_direct5, 'purchase_gold': PRICE[5], 'total_gold': 1/p_direct5 + PRICE[5]}
# Direct at L6 for fixed T6
p_direct6 = refresh_hit_prob(6, 6)
direct6 = {'p_refresh': p_direct6, 'expected_refresh_gold': 1/p_direct6, 'purchase_gold': PRICE[6], 'total_gold': 1/p_direct6 + PRICE[6]}
# Promotion tickets at L4 for T5 target
ticket_hit = 3.0 / N[5]
# Break-even marginal ticket cost C*: C* / (3/N5) = direct5 total -> C* = (3/N5)*direct5
breakeven_ticket_cost = ticket_hit * direct5['total_gold']
# From-scratch ticket using cheapest T1 target at L4
triple_t1_L4 = triple_expected(4, 1)
scratch_ticket_cost = triple_t1_L4['total_gold']
# build cost ignoring value of golden unit
q6 = {
    'direct_L5_T5': direct5,
    'direct_L6_T6': direct6,
    'L4_ticket_hit_T5': ticket_hit,
    'breakeven_marginal_ticket_cost_for_L5_T5': breakeven_ticket_cost,
    'ticket_cost_if_have_pair_T1': PRICE[1] + 1,
    'ticket_cost_if_have_pair_T4': PRICE[4] + 1,
    'from_scratch_T1_at_L4': scratch_ticket_cost,
    'naive_from_scratch_cost_per_T5_target': scratch_ticket_cost / ticket_hit,
    'note': 'p_direct uses M_copy; break-even marginal ticket cost = (3/N5) * direct total gold (including 4-gold purchase).',
}
res['Q6'] = q6

# ---------- Q7 ----------
miracle = {}
for L, t in [(5,5), (6,6), (5,4)]:
    s = SLOTS[L]
    p_norm = refresh_hit_prob(L, t)
    M = pool_up_to(L)
    c = COPIES[t]
    # first s-1 slots without replacement; last slot guaranteed tier L uniform among N[L]
    M1 = M
    if t == L:
        p_no_first = comb(M1 - c, s-1) / comb(M1, s-1) if M1-c >= s-1 else 0.0
        p_last_hit = 1.0/N[L]
        p_mir = 1 - p_no_first*(1-p_last_hit)
    else:
        # last slot cannot be tier t; first s-1 slots normal (approx without conditioning)
        p_no_first = comb(M1 - c, s-1) / comb(M1, s-1) if M1-c >= s-1 else 0.0
        p_mir = 1 - p_no_first
    miracle[f'L{L}_T{t}'] = {'normal_p': p_norm, 'miracle100_p': p_mir, 'ratio': p_mir/p_norm, 'slots': s, 'N_L': N[L]}
# free refresh chain with miracle layers
for layers in [0, 50, 100, 150, 200]:
    p_free = min(1.0, 0.18 + 0.0025*layers)
    expected_total_per_paid = 1.0/(1-p_free)
    cost_per_refresh = 1 - p_free
    miracle[f'free_chain_L{layers}'] = {'p_free': p_free, 'refreshes_per_paid': expected_total_per_paid, 'effective_cost_per_refresh': cost_per_refresh, 'extra_refresh_frac': p_free/(1-p_free)}
res['Q7'] = miracle

# ---------- Q8 coupon collector (Monte Carlo + exact all-collect inclusion-exclusion) ----------
def cov_ops(bond_id):
    return [c for c in roster if bond_id in c['bonds']]
# per-slot prob for a specific op at L5 under M_copy
def op_slot_prob(op, L=5):
    return COPIES[op['tier']] / pool_up_to(L)
def mc_collect(ops, L=5, target=6, runs=120000, seed=12345, slots=None):
    rng = np.random.default_rng(seed)
    s = slots or SLOTS[L]
    # Build pool list of op indices (only target ops tracked), others -1
    counts_by_tier = {t: N[t]*COPIES[t] for t in TIERS}
    pool = []  # index into ops or -1; compress others by tier to sample efficiently
    # For exactness use tier counts: target op copies; other copies grouped by tier (same behavior: -1)
    tier_other = {}
    for t in TIERS:
        x = counts_by_tier[t] - sum(COPIES[o['tier']] for o in ops if o['tier']==t)
        tier_other[t] = x
    # Instead of full pool list, use cumulative weights; sample s each refresh w/o replacement via sequential draw
    totalM = pool_up_to(L, counts_by_tier)
    weights = []  # (label, weight)
    for i,o in enumerate(ops):
        weights.append((i, COPIES[o['tier']]))
    # others grouped
    weights.append((-1, sum(tier_other[t] for t in TIERS if t<=L)))
    times = []
    # vectorized across runs is complex; do per-run sequential with rng.choice on weights; optimize using np.random
    # For speed, draw using per-run pool array of ints labels length 1802; 120k*~30 draws = 3.6M -> fine
    labels = []
    for i,o in enumerate(ops): labels += [i]*COPIES[o['tier']]
    labels += [-1]*sum(tier_other[t] for t in TIERS if t<=L)
    labels = np.array(labels, dtype=np.int16)
    M = len(labels)
    for _ in range(runs):
        seen = 0
        cnt = 0
        while bin(seen).count('1') < target:
            idx = rng.choice(M, size=s, replace=False)
            for j in labels[idx]:
                if j >= 0: seen |= (1 << int(j))
            cnt += 1
        times.append(cnt)
    return {'mean': float(np.mean(times)), 'sd': float(np.std(times)), 'median': float(np.median(times)), 'p90': float(np.percentile(times,90)), 'target': target, 'n_ops': len(ops)}
q8 = {}
for bid in ['yanShip','kjeragShip','sargonShip','lethaniaShip','victoriaShip']:
    ops = cov_ops(bid)
    d = {'n_ops': len(ops), 'ops_by_tier': {str(t): [o['name'] for o in ops if o['tier']==t] for t in TIERS}}
    for target in [3,6,9]:
        if target <= len(ops):
            d[f'collect_{target}'] = mc_collect(ops, 5, target, runs=30000, seed=100+target, slots=SLOTS[5])
    q8[bid] = d
res['Q8'] = q8

# ---------- Q9 shared pool ----------
def hit_prob_remaining(t, L, held_total, coop=True):
    """P(hit target in one refresh) when held_total copies are held by all players (including self? assume teammates)."""
    base_M = pool_up_to(L)
    base_c = COPIES[t]
    mult = 2 if coop else 1
    M = mult*base_M - held_total
    c_rem = mult*base_c - held_total
    s = SLOTS[L]
    if c_rem <= 0: return 0.0
    if M - c_rem < s: return 1.0
    return 1.0 - comb(M-c_rem, s)/comb(M, s)
q9 = {}
for t, L in [(5,5),(6,6)]:
    solo = refresh_hit_prob(L,t)
    d = {'solo_p_refresh': solo, 'coop_no_hold': hit_prob_remaining(t,L,0,True)}
    for held in [1,2,3,4,6,8,9,10]:
        if held < 2*COPIES[t]:
            p = hit_prob_remaining(t,L,held,True)
            d[f'coop_held_{held}'] = {'p_refresh': p, 'ratio_to_solo': p/solo, 'p_vs_coop0': p/d['coop_no_hold']}
    # cases: 3 teammates each hold h copies
    for h in [1,2,3]:
        held = 3*h
        p = hit_prob_remaining(t,L,held,True) if held < 2*COPIES[t] else 0.0
        d[f'3mates_each_{h}'] = {'held': held, 'p_refresh': p, 'ratio_to_solo': p/solo if solo else 0}
    q9[f'T{t}_L{L}'] = d
res['Q9'] = q9

# ---------- Q10 bans / roster availability ----------
# core bonds and addon bonds from v3 bonds data
core_ids = [bid for bid,b in bonds_raw.items() if b.get('isCore')]
addon_ids = [bid for bid,b in bonds_raw.items() if not b.get('isCore')]
print('core', len(core_ids), core_ids)
print('addon', len(addon_ids), addon_ids)
def op_disabled(op, disabled_bonds):
    bs = op['bonds']
    cores = [b for b in bs if b in core_ids]
    adds = [b for b in bs if b in addon_ids]
    if any(c in disabled_bonds for c in cores): return True
    if not cores and adds and all(a in disabled_bonds for a in adds): return True
    # PRTS rule: if no core and all non-core disabled -> disabled. If no core and no addons? remains
    return False

def avg_remaining(disabled_sampler, trials=20000, seed=1):
    rng = random.Random(seed)
    vals = []
    for _ in range(trials):
        D = disabled_sampler(rng)
        vals.append(sum(1 for op in roster if not op_disabled(op, D)))
    vals = np.array(vals)
    return {'mean': float(vals.mean()), 'sd': float(vals.std()), 'min': int(vals.min()), 'max': int(vals.max())}

q10 = {'core_ids': core_ids, 'addon_ids': addon_ids, 'rules_note': '禁用规则：核心盟约被禁->其干员禁用；无核心且所有附加盟约被禁->禁用。'}
# high solo: choose 1 of 2 random halves of 10 cores -> equivalently disabled set of 5 random cores
high_solo = avg_remaining(lambda rng: set(rng.sample(core_ids, 5)), trials=5000)
# exact for high solo over all C(10,5) disabled sets
vals = []
for D in itertools.combinations(core_ids, 5):
    Ds = set(D); vals.append(sum(1 for op in roster if not op_disabled(op, Ds)))
q10['high_solo_core_split'] = {'mean': float(np.mean(vals)), 'sd': float(np.std(vals)), 'min': int(min(vals)), 'max': int(max(vals)), 'n_configs': len(vals)}
# low solo: active 8 cores choose 4 -> disabled 4 of active 8; inactive 2 cores plus 6 addons disabled
active_low = cfg['modes']['mode_single_1']['activeBondIds']
inactive_low = cfg['modes']['mode_single_1']['inactiveBondIds']
low_cores_active = [b for b in active_low if b in core_ids]
low_disabled_base = set(b for b in inactive_low)  # all inactive bonds
vals = []
for D in itertools.combinations(low_cores_active, len(low_cores_active)//2):
    Ds = set(low_disabled_base) | set(D)
    vals.append(sum(1 for op in roster if not op_disabled(op, Ds)))
q10['low_solo_core_split'] = {'mean': float(np.mean(vals)), 'sd': float(np.std(vals)), 'min': int(min(vals)), 'max': int(max(vals)), 'n_configs': len(vals), 'active_low': active_low, 'inactive_low': inactive_low}
# multi standard: 0 core bans + 2 random addons among active low addons
low_addons_active = [b for b in active_low if b in addon_ids]
vals = []
for D in itertools.combinations(low_addons_active, 2):
    Ds = set(inactive_low) | set(D)
    vals.append(sum(1 for op in roster if not op_disabled(op, Ds)))
q10['multi_standard_2addon_ban'] = {'mean': float(np.mean(vals)), 'sd': float(np.std(vals)), 'min': int(min(vals)), 'max': int(max(vals)), 'n_configs': len(vals)}
# multi high: 3 core + 4 addon random (model A)
vals = []
for _ in range(20000):
    rng = random.Random(1000+len(vals))
    Ds = set(rng.sample(core_ids, 3)) | set(rng.sample(addon_ids, 4))
    vals.append(sum(1 for op in roster if not op_disabled(op, Ds)))
q10['multi_high_3core_4addon_ban'] = {'mean': float(np.mean(vals)), 'sd': float(np.std(vals)), 'min': int(min(vals)), 'max': int(max(vals)), 'n_configs': len(vals)}
# multi high sensitivity 5 core + 5 addon (replica config assumption)
vals = []
for _ in range(20000):
    rng = random.Random(2000+len(vals))
    Ds = set(rng.sample(core_ids, 5)) | set(rng.sample(addon_ids, 5))
    vals.append(sum(1 for op in roster if not op_disabled(op, Ds)))
q10['multi_high_5core_5addon_ban_sensitivity'] = {'mean': float(np.mean(vals)), 'sd': float(np.std(vals)), 'min': int(min(vals)), 'max': int(max(vals))}
# probability a given core is available / two given cores both available
q10['prob_core_available'] = {
    'high_solo_core_split': 0.5,
    'low_solo_core_split': 0.5,
    'multi_standard': 1.0,
    'multi_high_3core': 1 - 3/10,
    'multi_high_5core': 0.5,
}
q10['prob_two_cores_both_available'] = {
    'high_solo_core_split': comb(8,3)/comb(10,5),  # 5 chosen of 10 containing both = C(8,3)/C(10,5)
    'low_solo_core_split': comb(6,2)/comb(8,4),
    'multi_standard': 1.0,
    'multi_high_3core': comb(7,3)/comb(10,3),
    'multi_high_5core': comb(8,3)/comb(10,5),
}
# operator availability
q10['operator_availability'] = {
    'single_core_op_multi_high_3core': 0.7,
    'dual_core_op_multi_high_3core': 1 - comb(8,3)/comb(10,3),
    'single_core_op_high_solo': 0.5,
    'dual_core_op_high_solo': 1 - comb(8,3)/comb(10,5),
}
res['Q10'] = q10

(OUT / 'shop_results.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
print('saved shop_results.json')
print('Q1 L6 tier probs', q1[6]['tier_probs'])
print('Q2 T5 L5', q2[5][5]); print('Q2 T6 L6', q2[6][6])
print('Q3 T5 L5', q3[5][5]); print('Q3 T6 L6', q3[6][6])
print('Q4 T5 L5', q4[5][5]); print('Q4 T6 L6', q4[6][6])
print('Q5 L4', {k:v for k,v in q5[4].items() if k in ['specific_hit','group_hit','group_4_expected','group_6_expected']})
print('Q6', {k:v for k,v in q6.items() if k!='note'})
print('Q7', miracle)
print('Q9 T6 L6', {k:v for k,v in q9['T6_L6'].items() if k in ['solo_p_refresh','coop_no_hold','3mates_each_1','3mates_each_2','3mates_each_3']})
print('Q10', {k:v for k,v in q10.items() if k not in ['core_ids','addon_ids','rules_note','operator_availability','prob_core_available','prob_two_cores_both_available']})
