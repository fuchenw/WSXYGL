import json, pathlib, math
from scipy.stats import binom, norm
ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / 'out'
boss_hp = json.loads((OUT/'boss_hp.json').read_text(encoding='utf-8'))
res = {}

# ---------- Q30 survival Markov / binomial ----------
# S = total LP lost in rounds 1..13; per round leaks ~ Binomial(10, p_leak). Sum ~ Binomial(130, p_leak).
q30 = {'model': '每回合10个“威胁单位”，每个以概率p漏过；单回合漏怪~Binomial(10,p)，13回合总漏怪S~Binomial(130,p)（同分布假设）。生命值降到0即阵亡。',
       'by_hp': {}}
for hp in [18,20,22,24,25,26,27,28,29,30,40,45]:
    q30['by_hp'][hp] = {}
    for p in [0.02,0.05,0.08,0.10,0.12,0.15,0.18,0.20]:
        prob_alive = float(binom.cdf(hp-1, 130, p))
        q30['by_hp'][hp][f'p{p}'] = {'alive_to_boss': prob_alive, 'expected_unconditional_loss': 130*p, 'expected_remaining_lp_cond_alive': None}
# expected remaining LP conditional alive for selected
for hp in [18,22,24,25,28,40]:
    for p in [0.05,0.10,0.15]:
        s = binom.pmf(range(0,hp), 130, p); s=s/s.sum()
        q30['by_hp'][hp][f'p{p}']['expected_remaining_lp_cond_alive'] = float(sum((hp-k)*s[k] for k in range(hp)))
# marginal value of +1 HP at various p
q30['marginal_hp_alive_gain'] = {}
for p in [0.05,0.10,0.15]:
    q30['marginal_hp_alive_gain'][f'p{p}'] = {hp: float(binom.pmf(hp-1,130,p)) for hp in [18,20,22,24,25,27,28,29,30,40]}
res['Q30'] = q30

# ---------- Q31 boss HP -> required DPS ----------
q31 = {'levels': {}, 'note': '胜利条件 T = H / (DPS) <= 120 + R，R为进入领袖轮时剩余目标生命（单人）；DPS_req(R)=H/(120+R)。不含转阶段/机制折算。'}
boss_names = boss_hp['boss_order']
for lvl in [5,11,14,16,20]:
    d = boss_hp['single_ladder'][str(lvl)] if str(lvl) in boss_hp['single_ladder'] else boss_hp['single_ladder'][lvl]
    q31['levels'][lvl] = {}
    for b in boss_names:
        H = d[b]['normal']; Hh = d[b]['hidden']
        q31['levels'][lvl][b] = {
            'hp': H,
            'dps_req_R0': H/120, 'dps_req_R10': H/130, 'dps_req_R20': H/140, 'dps_req_R30': H/150, 'dps_req_R40': H/160,
            'lp_needed_at_dps_50k': max(0, math.ceil(H/50000 - 120)), 'lp_needed_at_dps_80k': max(0, math.ceil(H/80000 - 120)),
            'lp_needed_at_dps_120k': max(0, math.ceil(H/120000 - 120)),
            'hidden_hp': Hh,
            'hidden_dps_req_R20': (Hh/140 if Hh else None),
        }
res['Q31'] = q31

# ---------- Q32 hidden core trigger ----------
q32 = {'trigger_rule': '个人规程等级5+：通过第14回合后 已激活盟约总层数>350 且剩余LP>1；联机险境+：全队总层数>1200 且 队伍总LP>1。'}
# solo layer normal approx
q32['solo_layer_prob'] = {}
for mu in [220,260,300,340]:
    for sd in [50,70,90]:
        p_layers = 1 - norm.cdf(350.5, mu, sd)  # continuity correction, P(L>350)
        q32['solo_layer_prob'][f'mu{mu}_sd{sd}'] = p_layers
# solo joint with survival for HP values and p_leak; LP>1 => S <= hp-2
q32['solo_joint_examples'] = {}
for mu,sd in [(260,70),(300,60),(220,80)]:
    p_layers = 1 - norm.cdf(350.5, mu, sd)
    for hp,p in [(25,0.10),(28,0.10),(40,0.12),(22,0.08)]:
        p_lp2 = float(binom.cdf(hp-2, 130, p))
        q32['solo_joint_examples'][f'mu{mu}_sd{sd}_hp{hp}_p{p}'] = {'p_layers':p_layers,'p_lp_gt1':p_lp2,'joint_independent':p_layers*p_lp2}
# multi team layers (4 players)
q32['multi_team_layer_prob'] = {}
for mu in [220,260,300,340]:
    for rho in [0.0, 0.3, 0.6]:
        # equicorrelated normals: Var(sum)=4σ²(1+3ρ)
        sd_ind=70.0
        sd_sum=2*sd_ind*math.sqrt(1+3*rho)
        q32['multi_team_layer_prob'][f'mu{mu}_rho{rho}'] = 1 - norm.cdf(1200.5, 4*mu, sd_sum)
# hidden core HP table (dps req at R20) for levels 5,11,16,20
q32['hidden_dps_req_R20'] = {}
for lvl in [5,11,16,20]:
    d = boss_hp['single_ladder'][str(lvl)]
    q32['hidden_dps_req_R20'][lvl] = {b:(round(d[b]['hidden']/140,1) if d[b]['hidden'] else None) for b in boss_names}
res['Q32'] = q32

# ---------- Q33 co-op team pass & carry threshold ----------
q33 = {'independence': {}}
for p in [0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9]:
    q33['independence'][p] = {
        'all4_pass': p**4,
        'at_least_1_pass': 1-(1-p)**4,
        'at_least_2_pass': sum(math.comb(4,k)*p**k*(1-p)**(4-k) for k in range(2,5)),
        'at_least_1_alive_at_boss': 1-(1-p)**4,
    }
# adding player threshold: current n players, total DPS D, merged LP R, boss base h0 (per player); new player DPS d, LP r
# requires (n+1)h0/(120+R+r) <= D+d -> d >= (n+1)h0/(120+R+r)-D
q33['carry_threshold_formula'] = 'd_min = (n+1)*h0/(120+R+r) - D'
q33['carry_threshold_examples'] = {}
h0 = q31['levels'][20]['管']['hp']
for n,D,R,r in [(3,80000,40,20),(3,100000,40,20),(3,120000,20,10),(2,60000,30,20),(3,150000,10,10)]:
    q33['carry_threshold_examples'][f'n{n}_D{D}_R{R}_r{r}'] = {'h0':h0,'d_min':(n+1)*h0/(120+R+r)-D, 'time_budget':120+R+r, 'team_hp':(n+1)*h0}
# one strong carries 3 weak: d_strong >= 4h0/(120+R_sum) - D_weak
q33['one_carry_three_weak'] = {}
for h0_name, h0v in [('SP20_管',h0),('SP20_胄',q31['levels'][20]['胄']['hp']),('SP14_管',q31['levels'][14]['管']['hp'])]:
    for Dweak in [30000,60000]:
        for Rtot in [20,40,60]:
            q33['one_carry_three_weak'][f'{h0_name}_Dweak{Dweak}_R{Rtot}'] = 4*h0v/(120+Rtot) - Dweak
res['Q33'] = q33

# ---------- Q34 联防 value ----------
q34 = {'formula': '4人独立完美率q；至少1人完美即可有helper(上限2人)。helper消除比例c∈[0,1]；期望团队LP损失比(有联防/无联防) = (1-q)^3 * 1 + (1-(1-q)^3)*(1-c)。',
       'table': {}}
for q in [0.5,0.6,0.7,0.8,0.9]:
    t={}
    for c in [0.5,0.8,1.0]:
        ratio=(1-q)**3 + (1-(1-q)**3)*(1-c)
        t[f'c{c}']={'lp_loss_ratio':ratio,'lp_saved_pct':1-ratio}
    t['prob_no_helper_all_fail']=(1-q)**4
    t['prob_at_least_1_helper']=1-(1-q)**4
    t['prob_at_least_2_helpers']=sum(math.comb(4,k)*q**k*(1-q)**(4-k) for k in range(2,5))
    t['expected_helpers']=4*q
    q34['table'][f'q{q}']=t
# expected LP saved per round in units of mu_leak (conditional failure expected leaks)
q34['expected_lp_saved_per_round_in_mu_units'] = {}
for q in [0.5,0.6,0.7,0.8]:
    for c in [0.5,0.8,1.0]:
        without=4*(1-q)
        with_=4*(1-q)*((1-q)**3 + (1-(1-q)**3)*(1-c))
        q34['expected_lp_saved_per_round_in_mu_units'][f'q{q}_c{c}']=without-with_
res['Q34'] = q34

# ---------- Q35 team/teammate distribution & being carried ----------
q35 = {}
for q_strong in [0.6,0.7,0.8,0.9]:
    for p_self in [0.2,0.4,0.6]:
        p_no_strong = (1-q_strong)**3
        q35[f'q{q_strong}_self{p_self}'] = {'prob_at_least_one_strong_teammate':1-p_no_strong,
                                           'prob_no_strong_teammate':p_no_strong,
                                           'prob_self_must_carry':p_no_strong*(1-p_self)}
res['Q35'] = q35

# ---------- Q36 external RL calibration ----------
rl = json.loads((ROOT/'data/rl/sp5_draw_final.json').read_text(encoding='utf-8'))
rows=[r for k in ['hi','lo'] for r in rl['rows'][k]]
boss_map={'boss_1':'胄','boss_2':'铳','boss_3':'管','boss_4':'昆图斯','boss_6':'阿利斯泰尔','boss_7':'萨米','boss_11':'械','boss_12':'茧','boss_13':'鳍','boss_17':'矩兽'}
main_names={'kjeragShip':'谢拉格','ursusShip':'乌萨斯','lethaniaShip':'莱塔尼亚','egirShip':'阿戈尔','victoriaShip':'维多利亚','sargonShip':'萨尔贡'}
def rate(rs): return sum(r[3] for r in rs)/len(rs)
q36={'source_note':'外部强化学习模拟器统计（garrison-rl, sp5_draw_final.json, 10677条混合难度训练记录），仅作相对难度/盟约适配校准，不是本报告的纯数学结果。','boss_overall':{},'boss_main':{},'main_overall':{},'second_overall':{}}
for bid,bname in boss_map.items():
    rs=[r for r in rows if r[0]==bid]
    q36['boss_overall'][bname]={'n':len(rs),'win_rate':rate(rs),'hi_win_rate':rate([r for r in rl['rows']['hi'] if r[0]==bid]),'lo_win_rate':rate([r for r in rl['rows']['lo'] if r[0]==bid])}
    q36['boss_main'][bname]={}
    for m in rl['mains']:
        rs2=[r for r in rs if r[1]==m]
        q36['boss_main'][bname][main_names[m]]={'n':len(rs2),'win_rate':rate(rs2)}
for m in rl['mains']:
    rs=[r for r in rows if r[1]==m]; q36['main_overall'][main_names[m]]={'n':len(rs),'win_rate':rate(rs)}
for s in rl['seconds']:
    rs=[r for r in rows if r[2]==s]; q36['second_overall'][s]={'n':len(rs),'win_rate':rate(rs)}
res['Q36']=q36

(OUT/'combat_results.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
print('Q30 HP24 p.10', q30['by_hp'][24]['p0.1'])
print('Q31 SP20 管', q31['levels'][20]['管'])
print('Q32 solo', q32['solo_layer_prob'])
print('Q32 joint', q32['solo_joint_examples'])
print('Q32 multi', q32['multi_team_layer_prob'])
print('Q33 indep', {p:(round(v['all4_pass'],3),round(v['at_least_1_pass'],3)) for p,v in q33['independence'].items()})
print('Q33 carry examples', q33['carry_threshold_examples'])
print('Q34 q0.7', q34['table']['q0.7'])
print('Q36 boss overall', {k:round(v['win_rate'],3) for k,v in q36['boss_overall'].items()})
