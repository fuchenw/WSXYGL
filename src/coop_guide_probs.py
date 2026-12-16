import json, pathlib
root=pathlib.Path(__file__).resolve().parents[1]; OUT=root/'out'
st=json.loads((OUT/'strategy_results.json').read_text(encoding='utf-8')); sa=json.loads((OUT/'strategy_analysis.json').read_text(encoding='utf-8'))
q={d:sa['Q39']['mean_pass_by_level'][d]['mean'] for d in ['11','14','16','20']}
print('q',q)
for name in ['复奏','阿米娅','歌利亚','休露丝','陈','裁度']:
    r=next(x for x in st['strategies'] if x['name']==name)
    print(name)
    for d in ['11','14','16','20']:
        p=r['pass'][d]; team=1-(1-p)*(1-q[d])**3
        # pair model? at least one of two pairs succeeds where each pair succeeds if either can carry: 1-(1-(1-(1-p)(1-q)))**2? simplify: pair success = 1-(1-p)(1-q); team=1-(1-pair_success)^2
        pair=1-(1-p)*(1-q[d]); team2=1-(1-pair)**2
        print(' ',d,'p',round(100*p,1),'team_carry',round(100*team,1),'team_pair',round(100*team2,1))
