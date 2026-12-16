# 明日方舟·卫戍协议（规程·序列Ⅰ）数学研究

把「卫戍协议」当成一个可分解的随机运筹/概率问题：**44 个数学问题**、**61 个策略通关概率模型**、**条件最优策略**与**高上限/高下限攻略**。

- **主报告（先看这个）：** [`docs/卫戍协议数学研究报告.md`](docs/卫戍协议数学研究报告.md)
- **完整策略表（CSV）：** [`out/tables/strategies_full.csv`](out/tables/strategies_full.csv)
- **图表：** `docs/figures/`（策略通关率、生命—漏怪存活、盟约层数—倍率）

## 研究范围与声明

- 资料截止 **2026-12-17**，含 2026-12-02「规程」1.0.1 调整；主要场景为**个人标准独立 14 回合**，联机/极速在对应问题中单列。
- 仅使用公开资料与离线 Python 数值计算；**不启动、不修改、不注入任何游戏进程或对局模拟器**。
- 商店/战斗机制存在未公开参数，报告把问题分为“可严格求解”与“依赖模型假设”两类；所有假设、公式与权重均公开，可自行改权重复算。
- 「通关概率」为模型估计值，不是官方统计，也不应被当作实机保证。

## 一页结论

1. **经济：** 14 回合总收入 126；升级 5/8/11/12/13（每回合 −1），栏位 3/4/4/5/5/5。R2 升 2、R5 升 3、R7 升 4 仅花 **20 金**，拿到最高 **63 栏位回合**、余 106 金购物；升 5 本（R9 累计 31）多买 5 阶入口；6 本最早 R12 累计 42（最低 R14 39），只适合找特定 6 阶/100 奇迹/经济溢出局。
2. **抽牌：** 主模型 M_copy 下，5 本找指定 5 阶单刷新 2.33%，6 本找指定 6 阶 1.38%；硬凑 3 张同名 5/6 阶期望约 160/294 金，远不如三合一奖励（4 本三合一命中指定 5 阶 11.54%，命中任意 6 名 5 阶 56.15%）。临界边际票成本 **5.41 金**。
3. **奇迹：** 100 层奇迹让 5 本找指定 5 阶 ×2.42、6 本找指定 6 阶 ×4.38，但让 5 本找指定 4 阶 ×0.80；43% 免费刷新率使有效刷新成本降到 0.57 金/次。
4. **盟约：** 助力（每回合 +2/+4 层）是复利核心；精准 2→3 是“全远程 + 30% 穿透”的相变；6 核心+2 外援只在 `r > M(L)·E6` 时更优；线性盟约翻倍约需 130–183 层。
5. **战斗：** 高漏怪压力下血量是凸性保险（p=0.18 时 24 血存活 51.9%，40 血 99.97%）；20 级「管」R=20 需 31.5k DPS，隐秘核心需 67.0k；联机带队友的临界 DPS 公式 `d_min=(n+1)h0/(120+R+r)−D`；联防在 q=0.7、helper 清 80% 漏怪时可减少 77.8% LP 损失。
6. **策略：** 模型 M3 下综合前五为 **复奏、阿米娅、歌利亚、休露丝、华法琳**；复奏四档估计 91.0/80.0/54.0/41.0%，阿米娅 89.8/78.0/51.2/38.3%，歌利亚 85.5/71.1/42.7/30.4%。单排默认复奏或阿米娅；求稳/联机选歌利亚或 Touch；谨慎选择老鲤、寻宝人、克莱门莎等低下限策略。
7. **最容易踩的坑：** 盲目速 6、为了刷一张牌花光最后购牌金、在 5 本强找 4 阶、把低血策略空城贪经济、无脑 6 核心不带功能外援、野排为了悬赏漏怪。

## 目录结构

```text
.
├─ README.md
├─ docs/
│  ├─ 卫戍协议数学研究报告.md      # 主报告（44 问、攻略、附录）
│  └─ figures/                      # 3 张图
├─ out/
│  ├─ tables/strategies_full.{csv,md}
│  ├─ shop_results.json             # Q1–Q10
│  ├─ econ_results.json             # Q11–Q19
│  ├─ bonds_results.json            # Q20–Q31
│  ├─ combat_results.json           # Q32–Q38
│  ├─ strategy_results.json          # Q39–Q43
│  ├─ strategy_analysis.json
│  ├─ policy_results.json            # Q44
│  └─ boss_hp.json                   # 当前领袖/隐秘血量
├─ data/                             # 公开资料摘录与基础数据
└─ src/                              # 可复算脚本（纯离线数学计算）
```

## 复算

```powershell
$env:PYTHONUTF8='1'; $env:PYTHONIOENCODING='utf-8'
python src/calc_shop.py
python src/calc_econ.py
python src/calc_bonds.py
python src/calc_extra.py
python src/calc_combat.py
python src/calc_policy.py
python src/calc_strategy_score.py
python src/calc_strategy_analysis.py
python src/compile_report_data.py
python src/make_key_tables.py
python src/make_charts.py
python src/inject_table.py
```

依赖：Python 3.13、numpy、scipy、matplotlib。所有数值结果均来自 `data/` 中的公开参数与本目录脚本，不需要联网或运行游戏。
