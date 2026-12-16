import json, pathlib, collections
p=pathlib.Path('data/sp')
def load(n): return json.loads((p/n).read_text(encoding='utf-8'))
chess=load('v3_1_1_chess.json'); bonds=load('v3_1_1_bonds.json'); items=load('v3_1_1_items.json'); bands=load('bands.json'); bosses=load('bosses.json'); choices=load('v3_1_1_choices.json'); cfg=load('v3_1_1_config.json')
base=[c for c in chess.values() if not c['isGolden']]
print('base count', len(base))
print('tier counts', collections.Counter(c['tier'] for c in base))
print('types', collections.Counter(c['chessType'] for c in base))
for t in range(1,7):
    xs=[c for c in base if c['tier']==t]
    print('T',t,'n',len(xs),'prices',collections.Counter(c['price'] for c in xs),'names', [c['name'] for c in xs][:40])
print('\nbonds:')
for bid,b in bonds.items():
    mem=[c['name'] for c in base if bid in c['bonds']]
    print(bid, b['name'], 'core', b['isCore'], 'active', b['activeCount'], 'thr', b['thresholds'], 'weight', b.get('weight'), 'countMode', b.get('countMode'), 'n', len(mem), ','.join(mem[:14]))
print('\nitems:')
bitems=[i for i in items.values() if not i['isGolden']]
print('item base', len(bitems), 'tiers', collections.Counter(i['tier'] for i in bitems))
for t in range(1,7):
    xs=[i for i in bitems if i['tier']==t]
    print('IT',t,'n',len(xs),[(i['name'],i['price'],'shop' if not i.get('shopExcluded') else 'excl') for i in xs])
print('\nbands:')
for bid,b in bands.items():
    print(bid, b['name'], 'hp', b['totalHp'], 'modes', b.get('modeTypeList'), 'effect', b.get('effectName'), '|', b.get('desc','')[:90])
