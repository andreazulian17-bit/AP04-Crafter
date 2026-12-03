"""Pre-run tests for prospective matching amendment; never uses MiniGrid data."""
import importlib.util
import itertools
import random
from pathlib import Path
import networkx as nx
p=Path(__file__).resolve().parents[1] / 'AP04H3K_studio_minigrid.py'
spec=importlib.util.spec_from_file_location('study',p)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
# Fixed synthetic case from audit; count successes out of 12.
vals=[(8,12,4,0),(11,12,3,0),(11,12,0,6),(9,9,6,5),(9,9,1,2),(9,8,6,5),
      (10,12,3,3),(8,12,2,2),(12,11,5,2),(8,9,1,5),(11,10,7,4),(9,9,7,3)]
rows=[]
for i,t in enumerate(vals):
    p=[v/12 for v in t]
    rows.append(dict(agent=i,age=240,delta_R=int(i<6),R=2,
                     skill_vector='1100',probs=p,avg_success=sum(p)/4))
pairs, candidates=m.match_cohorts(rows)
assert len(pairs)==6,(len(pairs),candidates)
assert len({r['agent'] for pair in pairs for r in pair})==12
assert all(hi['delta_R']>lo['delta_R'] for hi,lo in pairs)
assert all(hi['skill_vector']==lo['skill_vector'] and hi['age']==lo['age'] for hi,lo in pairs)
assert all(abs(hi['avg_success']-lo['avg_success'])<=0.1 for hi,lo in pairs)
assert all(all(abs(a-b)<=.25 for a,b in zip(hi['probs'],lo['probs'])) for hi,lo in pairs)
assert m.match_cohorts(rows)==m.match_cohorts(rows), 'Non-deterministic pairing'
print('REGRESSION PASS:',len(pairs),'pairs from',candidates,'candidate edges',[(x['agent'],y['agent']) for x,y in pairs])
# 300 synthetic populations; compare full unconstrained matching cardinality.
rng=random.Random(274)
for z in range(300):
    rec=[]
    for i in range(16):
        a=(rng.randrange(8,13),rng.randrange(8,13),rng.randrange(0,8),rng.randrange(0,8))
        probs=[x/12 for x in a]
        rec.append(dict(agent=i,age=240,delta_R=int(i<8),R=2,skill_vector='1100',probs=probs,avg_success=sum(probs)/4))
    g=nx.Graph()
    for a,b in itertools.combinations(rec,2):
        if a['delta_R']==b['delta_R']: continue
        if abs(a['avg_success']-b['avg_success'])>0.1:continue
        if any(abs(x-y)>0.25 for x,y in zip(a['probs'],b['probs'])):continue
        g.add_edge(a['agent'],b['agent'])
    expected=min(6,len(nx.max_weight_matching(g,maxcardinality=True)))
    actual,_=m.match_cohorts(rec)
    assert len(actual)==expected,(z,len(actual),expected)
print('RANDOMIZED SYNTHETIC MATCHING PASS: 300 populations')