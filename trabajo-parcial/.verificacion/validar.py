import json,statistics as st
from pathlib import Path
from itertools import product
p=Path(__file__).resolve().parent
data=json.loads((p/'resultados.json').read_text(encoding='utf-8')); pilo=data['piloto']
assert len(data['corridas'])==40
rows=[]; curvas=[]; dec=0
for ob in data['corridas']:
    r, met, eps, pena= ob['replica'],ob['algoritmo'],ob['eps_final'],ob['penalidad']
    assert len(ob['historial'])==pilo['presupuesto_train']
    assert len(ob['filas'])==pilo['partidas_eval']
    assert ob['estados_learned'] > 0
    if 'q_demo' in ob: assert all(len(s)==5 and 1<=s[0]<=15 and len(qq)==4 for s,qq in ob['q_demo'])
    for y in ob['historial']:
        assert y%10==0
        if not pena: assert y>=0, (r,met,eps,pena,y)
    for f in ob['filas']:
        assert f['puntaje']%10==0 and 0<=f['puntaje']<10000
        assert 1<=f['pasos']<=pilo['presupuesto_eval'] and 0<=f['vidas_perdidas']<=3
        assert f['truncada']==(f['vidas_perdidas']<3)
        assert f['truncada']==(f['pasos']==pilo['presupuesto_eval']) or f['vidas_perdidas']==3
    curvas.append((met,eps,pena,r))
    rows+=ob['filas']
    dec+=len(ob['historial'])
assert len(set(curvas))==40 and len(rows)==80
for met in ['Q-learning','SARSA']:
    for eps,pena in [(0.05,0),(0.01,0),(0.2,0),(0.05,50)]:
        fs=[f for f in rows if (f['algoritmo'],f['eps_final'],f['penalidad'])==(met,eps,pena)]
        per=[st.mean(f['puntaje'] for f in fs if f['replica']==r) for r in range(5)]
        print(met,eps,pena,'score',round(st.mean(per),1),'+/-',round(st.stdev(per),1),'lost',round(st.mean(x['vidas_perdidas'] for x in fs),1),'cuts',sum(x['truncada'] for x in fs))
print('Total decision steps: train',dec,'eval',sum(f['pasos'] for f in rows))
print('Number of novel states learned, across 40 runs:',min(o['estados_learned'] for o in data['corridas']),max(o['estados_learned'] for o in data['corridas']))
print('Max level:',max(f['nivel'] for f in rows))

