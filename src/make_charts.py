import json, pathlib, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from scipy.stats import binom
ROOT=pathlib.Path(__file__).resolve().parents[1]; OUT=ROOT/'out'; FIG=ROOT/'docs'/'figures'; FIG.mkdir(parents=True,exist_ok=True)
# Chinese font
for fp in [r'C:\Windows\Fonts\msyh.ttc', r'C:\Windows\Fonts\simhei.ttf', r'C:\Windows\Fonts\msyhbd.ttc']:
    if pathlib.Path(fp).exists():
        fm.fontManager.addfont(fp); plt.rcParams['font.family']=fm.FontProperties(fname=fp).get_name(); break
plt.rcParams['axes.unicode_minus']=False
st=json.loads((OUT/'strategy_results.json').read_text(encoding='utf-8'))
S=sorted(st['strategies'],key=lambda x:x['rank'])[:15]
# fig1 strategy pass
fig,ax=plt.subplots(figsize=(9,5.2),dpi=150)
x=range(len(S)); w=0.2
for i,(d,c) in enumerate(zip(['11','14','16','20'],['#4C78A8','#F58518','#54A24B','#E45756'])):
    ax.bar([v+(i-1.5)*w for v in x],[r['pass'][d]*100 for r in S],w,label=f'规程等级 {d}',color=c)
ax.set_xticks(list(x)); ax.set_xticklabels([r['name'] for r in S],rotation=35,ha='right')
ax.set_ylabel('模型估计通关率 (%)'); ax.set_title('模型 M3：前 15 名策略的四档通关率估计'); ax.legend(ncol=4,fontsize=8); ax.grid(axis='y',alpha=.25)
fig.tight_layout(); fig.savefig(FIG/'strategy_pass.png'); plt.close(fig)
# fig2 HP survival
fig,ax=plt.subplots(figsize=(8,4.6),dpi=150)
ps=[i/1000 for i in range(40,241,5)]
for h,c in [(18,'#E45756'),(22,'#F58518'),(24,'#B279A2'),(25,'#4C78A8'),(28,'#54A24B'),(40,'#222222')]:
    ax.plot(ps,[binom.cdf(h-1,130,p)*100 for p in ps],label=f'HP={h}',color=c,lw=2)
ax.set_xlabel('单回合单个威胁漏过概率 p（每回合10个威胁，13回合）'); ax.set_ylabel('活到领袖轮概率 (%)'); ax.set_title('目标生命与漏怪压力：存活概率'); ax.legend(); ax.grid(alpha=.25)
fig.tight_layout(); fig.savefig(FIG/'hp_survival.png'); plt.close(fig)
# fig3 layer scaling
fig,ax=plt.subplots(figsize=(8,4.6),dpi=150)
Ls=list(range(0,301,5))
series=[('炎 (1.23+0.009L)',lambda L:1.23+0.009*L,'#E45756'),('谢拉格 寒冷/冻结 (1.35+0.01L)',lambda L:1.35+0.01*L,'#4C78A8'),('莱塔尼亚 (1.30+0.01L)',lambda L:1.30+0.01*L,'#54A24B'),('卡西米尔 叠满 (1.50+0.01L)',lambda L:1.50+0.01*L,'#F58518'),('乌萨斯 攻击 (1.35+0.0075L)',lambda L:1.35+0.0075*L,'#B279A2')]
for name,f,c in series: ax.plot(Ls,[f(L) for L in Ls],label=name,color=c,lw=2)
ax.set_xlabel('盟约层数 L'); ax.set_ylabel('3 人基础效果倍率 (相对无盟约=1)'); ax.set_title('核心盟约层数—倍率（线性段）'); ax.legend(fontsize=8); ax.grid(alpha=.25)
fig.tight_layout(); fig.savefig(FIG/'layer_scaling.png'); plt.close(fig)
print('figs saved')
