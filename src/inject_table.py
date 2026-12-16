import pathlib
root=pathlib.Path(__file__).resolve().parents[1]
doc=root/'docs'/'卫戍协议数学研究报告.md'
tbl=(root/'out'/'tables'/'strategies_full.md').read_text(encoding='utf-8')
t=doc.read_text(encoding='utf-8')
t=t.replace('<!-- STRATEGY_TABLE -->', tbl)
doc.write_text(t,encoding='utf-8')
print('injected; lines', len(t.splitlines()), 'chars', len(t))
