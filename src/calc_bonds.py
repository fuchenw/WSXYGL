import json, pathlib, math
ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / 'out'

res = {}
# ---------- Q20: layer -> multiplier tables ----------
# For each core, multiplier of the 3-person base effect as function of layer L.
# We report normalized multiplier relative to the unbuffed state (=1), holding other factors fixed.
core_mult = {
    '炎': lambda L: 1.23 + 0.009*L,
    '谢拉格(对寒冷/冻结)': lambda L: 1.35 + 0.01*L,
    '谢拉格(基础增伤)': lambda L: 1.25,
    '维多利亚(携带装备)': lambda L: 1.25 + 0.008*L,
    '莱塔尼亚': lambda L: 1.30 + 0.01*L,
    '卡西米尔(叠满部署增攻)': lambda L: 1.50 + 0.01*L,
    '乌萨斯(攻击力)': lambda L: 1.35 + 0.0075*L,
    '乌萨斯(生命值)': lambda L: 1.10 + 0.003*L,
    '阿戈尔(生命值)': lambda L: 1.35 + 0.01*L,
    '叙拉古(攻速窗口, 相对100攻速)': lambda L: 1.0 + (25 + 0.8*L)/100.0,
    '伊比利亚(6人满层DoT, 倍率/秒)': lambda L: 2.2 + 0.012*L,
}
q20 = {'note': '倍率为“3人基础效果”在对应场景下的伤害/属性倍率（相对无盟约=1），不含装备、技能倍率、6人额外效果。', 'bonds': {}}
for name, f in core_mult.items():
    row = {'L0': f(0)}
    for L in [50,100,150,200]:
        row[f'L{L}'] = f(L)
    m0=f(0)
    # layers to double the buff multiplier (2*m0); linear bonds only
    if name in ['炎','谢拉格(对寒冷/冻结)','维多利亚(携带装备)','莱塔尼亚','卡西米尔(叠满部署增攻)','乌萨斯(攻击力)','阿戈尔(生命值)','叙拉古(攻速窗口, 相对100攻速)','伊比利亚(6人满层DoT, 倍率/秒)']:
        b={'炎':0.009,'谢拉格(对寒冷/冻结)':0.01,'维多利亚(携带装备)':0.008,'莱塔尼亚':0.01,'卡西米尔(叠满部署增攻)':0.01,'乌萨斯(攻击力)':0.0075,'阿戈尔(生命值)':0.01,'叙拉古(攻速窗口, 相对100攻速)':0.008,'伊比利亚(6人满层DoT, 倍率/秒)':0.012}[name]
        row['layers_to_double'] = m0/b
        row['gain_per_100_layers_abs'] = b*100
        row['gain_per_100_layers_rel_at_L100'] = b*100/f(100)
        row['gain_15_layers_rel_at_L100'] = b*15/f(100)
        row['gain_15_layers_rel_at_L50'] = b*15/f(50)
    q20['bonds'][name] = row
res['Q20'] = q20

# ---------- Q21: 6-core + 2 flex threshold ----------
# Compare 6 core + 2 outsiders (each power r relative to a core unit's pre-bond power) vs 8 core (duplicates allowed in slots, all buffed).
# Both have 6-effect active. Let E = 6-effect extra multiplier on core units; core unit after 3-effect = M. Core buffed power = M*E.
# 6+2 total = 6*M*E + 2*r ; 8 core = 8*M*E. Flex is better iff r > M*E.
q21 = {'formula': '外援单卡相对核心单卡的基础战力 r > M(L)*E6 时，6核心+2外援优于8核心；M为3人基础倍率，E6为6人效果折算倍率。', 'threshold_table': {}}
# E6 illustrative scenarios; we use 1.15 as "6-effect ~ +15%" baseline and also give pure M threshold (E6=1)
for name in ['炎','谢拉格(对寒冷/冻结)','维多利亚(携带装备)','莱塔尼亚','卡西米尔(叠满部署增攻)','乌萨斯(攻击力)','阿戈尔(生命值)']:
    f = core_mult[name]
    q21['threshold_table'][name] = {}
    for L in [0,50,100,150]:
        M=f(L)
        q21['threshold_table'][name][f'L{L}'] = {'M': M, 'r_star_E1': M, 'r_star_E1.15': M*1.15, 'r_star_E1.3': M*1.3}
res['Q21'] = q21

# ---------- Q22: Precision 2 -> 3 ----------
# 2 precise: team = 2 precise (buffed M) + (n-2) ordinary ranged carries (power b each, no buff).
# 3 precise: 3 precise + (n-3) ordinary carries, ALL ranged get M and ignore 30% DEF/RES (penetration factor P).
# D2 = 2*M + (n-2)*b ; D3 = P * M * (3 + (n-3)*b)
q22 = {'M_by_L': {}, 'break_even_penetration': {}}
for L in [0,50,100]:
    M = 1.10 + 0.012*L
    q22['M_by_L'][f'L{L}'] = M
    for n in [4,5,6,7,8]:
        # P needed for D3=D2 with b=1 and b=1.2
        for b in [1.0, 1.2]:
            Pstar = (2*M + (n-2)*b) / (M * (3 + (n-3)*b))
            q22['break_even_penetration'].setdefault(f'L{L}_n{n}', {})[f'b{b}'] = Pstar
# physical penetration factor P(d) where d = DEF/ATK, floor 5% damage rule
def P_phys(d):
    d = min(max(d,0.0), 0.99)
    return max(1-0.7*d, 0.05) / max(1-d, 0.05)
def P_arts(r):
    r = min(max(r,0.0), 0.95)
    return (1.0 - 0.7*r) / (1.0 - r)
q22['penetration_examples'] = {
    'phys_DEF_over_ATK_0.3': P_phys(0.3), 'phys_DEF_over_ATK_0.5': P_phys(0.5), 'phys_DEF_over_ATK_0.667': P_phys(0.667), 'phys_DEF_over_ATK_0.8': P_phys(0.8),
    'arts_RES_0': P_arts(0.0), 'arts_RES_30': P_arts(0.3), 'arts_RES_50': P_arts(0.5), 'arts_RES_70': P_arts(0.7),
    'note': '物理：伤害=max(ATK-DEF,5%ATK)；无视30%防御后=max(0.7ATK? 实为 ATK-0.7DEF,5%ATK)，比值P。法术：RES为百分比，无视30%抗性。'
}
# actual D3/D2 for examples with b=1.0, L=100
q22['examples_D3_over_D2'] = {}
for n in [5,6,8]:
    M=1.10+0.012*100
    for d in [0.3,0.5,0.667]:
        P=P_phys(d)
        D2=2*M+(n-2)*1.0; D3=P*M*(3+(n-3)*1.0)
        q22['examples_D3_over_D2'][f'n{n}_DEFd{d}'] = D3/D2
res['Q22'] = q22

# ---------- Q23: 助力 2 vs 3 ----------
q23 = {'by_activation_round': {}}
for r in range(1,15):
    rests = 15-r  # end-of-rest triggers in rounds r..14
    q23['by_activation_round'][r] = {'rests_remaining': rests, 'layers_2person_per_bond': 2*rests, 'layers_3person_per_bond': 4*rests, 'extra_from_3rd_per_bond': 2*rests, 'extra_with_k_active_bonds_k3': 6*rests}
res['Q23'] = q23

# ---------- Q24: 奇迹 chain ----------
q24 = {'p_free_formula': 'p(L)=0.18+0.0025L'}
for L in [0,20,40,60,80,100,120,150,200]:
    p=min(1.0,0.18+0.0025*L)
    q24[f'L{L}']={'p_free':p,'refreshes_per_paid':1/(1-p),'effective_cost':1-p,'free_per_paid':p/(1-p),'expected_free_before_first_paid_fail?':None}
    q24[f'L{L}'].pop('expected_free_before_first_paid_fail?')
res['Q24'] = q24

# ---------- Q25: 远见 economics ----------
q25 = {'gold_per_10_layers': 2, 'gold_per_layer': 0.2, 'breakpoints': {}}
for L in [20,40,60,80,100,120,150,200]:
    q25['breakpoints'][L] = {'gold_generated': 2*(L//10), 'discount_per_vision_op': (1 if L>=80 else 0)+(1 if L>=150 else 0),
                             'net_value_of_1_extra_vision_purchase_at_this_layer': 2*(L//10)}
# discount payback: reaching 80 layers at round r, if buy k vision ops in remaining rounds -> saving 1 each; reaching 150 -> extra 1 each
for r in [4,6,8,10,12]:
    q25[f'reach80_at_R{r}'] = {'max_saving_if_buy_all_vision_ops_after': (14-r)*1, 'note': '每回合买1名远见干员时的最大折扣节省；若买更多则翻倍。'}
res['Q25'] = q25

# ---------- Q26: 炎 6-effect element recovery ----------
q26 = {'formula': '恢复速度倍率 A(L)=1+0.80+0.015L = 1.80+0.015L; 元素损伤每击=20%攻击力。'}
for L in [0,50,100,150,200]:
    A = 1.8 + 0.015*L
    q26[f'L{L}'] = {'recovery_speed_mult': A, 'cooldown10s_after': 10/A, 'cooldown15s_after': 15/A,
                    'bursts_per_120s_if_cooldown_limits_10s': 120/(10/A), 'bursts_per_120s_if_cooldown_limits_15s': 120/(15/A)}
for atk in [1000,1500,2000]:
    q26[f'hits_to_1000_gauge_atk{atk}'] = 1000/(0.2*atk)
res['Q26'] = q26

# ---------- Q27: 萨尔贡 6 sand DPS ----------
q27 = {}
for L in [0,50,100,150,200]:
    per5 = (5000 + 25*L)/5.0
    during_extra = 1200 + 8*L
    slow = (20 + 0.025*L)/100.0
    q27[f'L{L}'] = {'out_of_skill_dps_per_enemy': per5, 'during_skill_dps_per_enemy': per5 + during_extra,
                    'during_skill_dps_5_enemies': 5*(per5+during_extra), 'slow_single': slow, 'slow_during_skill_double': min(1.0, 2*slow)}
res['Q27'] = q27

# ---------- Q28: 谢拉格 snow giant scaling ----------
q28 = {'base_atk': 920, 'base_hp': 21000, 'note': '基础值取自耶拉策略页雪山巨人；通用6谢拉格召唤物基础值可能不同，缩放公式按 ATK*(1+L/100), HP*(1+2L/100)。'}
for L in [0,50,100,150,200,300]:
    q28[f'L{L}'] = {'atk': 920*(1+L/100), 'hp': 21000*(1+2*L/100), 'ice_count': L//100, 'ice_chill_proc_normal_pct': 12, 'ice_chill_proc_advanced_pct': 20,
                    'expected_chill_procs_per_100_hits_with_n_ices': [100*0.12*n if n>0 else 0 for n in [L//100]]}
res['Q28'] = q28

# ---------- Q29: 但书 +9 layers per 3 rounds ----------
q29 = {'unlock_round':4,'cooldown':3,'max_uses_by_R14': 4, 'use_rounds_if_immediate':[4,7,10,13], 'total_layers_per_bond':36,
       'note': '若目标干员有2个已激活盟约，则两个盟约各+9层；主盟约最多获得36层（4次）。'}
q29['main_bond_gain_at_start_L100'] = {}
for name in ['炎','谢拉格(对寒冷/冻结)','维多利亚(携带装备)','莱塔尼亚','卡西米尔(叠满部署增攻)','乌萨斯(攻击力)','阿戈尔(生命值)','叙拉古(攻速窗口, 相对100攻速)']:
    f=core_mult[name]; b={'炎':0.009,'谢拉格(对寒冷/冻结)':0.01,'维多利亚(携带装备)':0.008,'莱塔尼亚':0.01,'卡西米尔(叠满部署增攻)':0.01,'乌萨斯(攻击力)':0.0075,'阿戈尔(生命值)':0.01,'叙拉古(攻速窗口, 相对100攻速)':0.008}[name]
    base=f(100)
    q29['main_bond_gain_at_start_L100'][name] = {'M100':base,'M136':base+b*36,'relative_gain':b*36/base}
res['Q29'] = q29

# ---------- Q30: layer allocation LP ----------
# maximize sum_i w_i*(a_i + b_i L_i), w_i damage share, sum L_i=N
# linear => bang-bang: all to argmax w_i*b_i (with caps); report rule and worked example
q30 = {'rule': '线性目标 sum w_i(a_i+b_i L_i), sum L_i=N -> 全部投给 w_i*b_i 最大的盟约（若有阈值奖励如谢拉格100层不融冰/远见80、150层先补到阈值）。',
       'marginal_coeff_b': {'炎':0.009,'谢拉格':0.01,'莱塔尼亚':0.01,'卡西米尔':0.01,'乌萨斯':0.0075,'维多利亚':0.008,'阿戈尔':0.01,'叙拉古':0.008,'伊比利亚':0.012}}
ex = {'谢拉格_伤害占比50%': 0.5*0.01, '炎_伤害占比25%': 0.25*0.009, '莱塔尼亚_伤害占比25%': 0.25*0.01}
q30['worked_example_marginal'] = ex
q30['worked_example_optimum'] = max(ex, key=ex.get)
# equal share example
ex2 = {k: (1/3)*v for k,v in {'谢拉格':0.01,'炎':0.009,'莱塔尼亚':0.01}.items()}
q30['equal_share_example'] = {'marginals':ex2,'optimum':[k for k,v in ex2.items() if abs(v-max(ex2.values()))<1e-12]}
res['Q30'] = q30

# ---------- Q31: 盟誓/礼包 +15 layers value ranking ----------
q31 = {}
for name in ['炎','谢拉格(对寒冷/冻结)','维多利亚(携带装备)','莱塔尼亚','卡西米尔(叠满部署增攻)','乌萨斯(攻击力)','阿戈尔(生命值)','叙拉古(攻速窗口, 相对100攻速)']:
    f=core_mult[name]; b={'炎':0.009,'谢拉格(对寒冷/冻结)':0.01,'维多利亚(携带装备)':0.008,'莱塔尼亚':0.01,'卡西米尔(叠满部署增攻)':0.01,'乌萨斯(攻击力)':0.0075,'阿戈尔(生命值)':0.01,'叙拉古(攻速窗口, 相对100攻速)':0.008}[name]
    q31[name] = {'gain_L50': b*15/f(50), 'gain_L100': b*15/f(100), 'gain_L150': b*15/f(150)}
res['Q31'] = q31

(OUT/'bonds_results.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
print('Q20:')
for k,v in q20['bonds'].items(): print(' ', k, {kk:(round(vv,3) if isinstance(vv,float) else vv) for kk,vv in v.items()})
print('Q21 sample 炎 L100', q21['threshold_table']['炎']['L100'])
print('Q22 P examples', {k:round(v,3) for k,v in q22['penetration_examples'].items() if isinstance(v,float)})
print('Q22 D3/D2', {k:round(v,3) for k,v in q22['examples_D3_over_D2'].items()})
print('Q23 r7', q23['by_activation_round'][7], 'r1', q23['by_activation_round'][1])
print('Q24', {L:round(q24[f'L{L}']['refreshes_per_paid'],3) for L in [0,40,100,150,200]})
print('Q26', {L:{k:round(v,2) for k,v in q26[f'L{L}'].items()} for L in [0,100,200]})
print('Q27', {L:{k:round(v,1) for k,v in q27[f'L{L}'].items()} for L in [0,100,200]})
print('Q28', {L:(round(q28[f'L{L}']['atk']),round(q28[f'L{L}']['hp'])) for L in [0,100,200]})
print('Q29', {k:round(v['relative_gain'],3) for k,v in q29['main_bond_gain_at_start_L100'].items()})
print('Q31 rank at L100', sorted([(k,round(v['gain_L100'],3)) for k,v in q31.items()], key=lambda x:-x[1]))
