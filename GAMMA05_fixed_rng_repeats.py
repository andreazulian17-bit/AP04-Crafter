#!/usr/bin/env python3
"""GAMMA-05: fixed evaluation seeds with repeated stochastic tie-breaking.
Independent methodology study; neither H3 nor shock.
"""
import argparse
import csv
import hashlib
import json
import random
from pathlib import Path
import numpy as np
import AP04H3K_studio_minigrid as base

N_AGENTS=24
AGES=tuple(range(30,481,30))
TASKS=(1,2)
PANELS=('A','B')
PANEL_SEED={'A':2100000,'B':3100000}
REPEATS=(0,1)
N_WORLDS=12
OUT=Path('risultati_GAMMA05')


def policy_seed(agent,task,world,panel,replica):
    return (610000000 + agent*100003 + task*1009 + world*7
            + (0 if panel=='A' else 50000000) + replica*200000000)


def evaluate(q,agent,task,panel,replica):
    total=0
    for k in range(N_WORLDS):
        world_seed=PANEL_SEED[panel]+task*10000+k
        rnd=random.Random(policy_seed(agent,task,k,panel,replica))
        result=base.episode(base.SKILLS[task][1],task,q,world_seed,rnd,
                            learn=False,epsilon=0.,max_steps=base.EVAL_MAX_STEPS)
        total+=int(result['success'])
    return total


def train_and_measure():
    rows=[]
    for agent in range(41000,41000+N_AGENTS):
        q={};rng=random.Random(agent)
        for age in range(1,481):
            task=(age-1)%len(base.SKILLS)
            epsilon=max(.10,.55*(1-age/(480*1.18)))
            base.episode(base.SKILLS[task][1],task,q,agent*100000+age,rng,
                         learn=True,epsilon=epsilon,max_steps=base.TRAIN_MAX_STEPS)
            if age in AGES:
                for t in TASKS:
                    for p in PANELS:
                        for rep in REPEATS:
                            c=evaluate(q,agent,t,p,rep)
                            rows.append(dict(agent=agent,age=age,task=base.SKILLS[t][0],
                                             panel=p,replica=rep,successes=c,n=N_WORLDS,
                                             p=c/N_WORLDS))
        print('GAMMA05 agent',agent,'finished',flush=True)
    return rows


def analyze(rows):
    exp={(a,t,base.SKILLS[s][0],p,r) for a in range(41000,41000+N_AGENTS)
         for t in AGES for s in TASKS for p in PANELS for r in REPEATS}
    seen={}
    for x in rows:
        k=(int(x['agent']),int(x['age']),str(x['task']),str(x['panel']),int(x['replica']))
        if k not in exp or k in seen: raise ValueError('bad or duplicate row '+str(k))
        if int(x['n'])!=N_WORLDS or not(0<=int(x['successes'])<=N_WORLDS):
            raise ValueError('invalid count '+str(k))
        if abs(float(x['p'])-int(x['successes'])/N_WORLDS)>1e-12:
            raise ValueError('invalid proportion '+str(k))
        seen[k]=float(x['p'])
    if set(seen)!=exp: raise ValueError('incomplete grid')
    transitions=[];summary={}
    for skill in ('goto','fetch'):
        cs=[];gains=[];rep_gaps=[]
        for agent in range(41000,41000+N_AGENTS):
            curves={(p,r):np.array([seen[(agent,age,skill,p,r)] for age in AGES])
                    for p in PANELS for r in REPEATS}
            for p in PANELS:
                for j,age in enumerate(AGES):
                    rep_gaps.append(abs(curves[(p,0)][j]-curves[(p,1)][j]))
            for v in curves.values(): gains.append(float(v[-1]-v[0]))
            d={key:np.diff(v) for key,v in curves.items()}
            for j in range(len(AGES)-1):
                delta=[float(d[(p,r)][j]) for p in PANELS for r in REPEATS]
                downs=sum(x<0 for x in delta);ups=sum(x>0 for x in delta)
                x=dict(agent=agent,task=skill,age_from=AGES[j],age_to=AGES[j+1],
                       A0_change=delta[0],A1_change=delta[1],
                       B0_change=delta[2],B1_change=delta[3],
                       n_down=downs,n_up=ups,fourfold_down=int(downs==4),
                       fourfold_up=int(ups==4),any_down=int(downs>0),
                       two_or_more_down=int(downs>=2),
                       across_replica_sign_disagree_A=int(np.sign(delta[0])!=np.sign(delta[1])),
                       across_replica_sign_disagree_B=int(np.sign(delta[2])!=np.sign(delta[3])))
                cs.append(x);transitions.append(x)
        summary[skill]={
            'transitions':len(cs),'any_down':sum(x['any_down'] for x in cs),
            'two_or_more_down':sum(x['two_or_more_down'] for x in cs),
            'fourfold_down':sum(x['fourfold_down'] for x in cs),
            'fourfold_up':sum(x['fourfold_up'] for x in cs),
            'mean_within_checkpoint_replica_gap':float(np.mean(rep_gaps)),
            'zero_replica_gap_fraction':float(np.mean(np.array(rep_gaps)==0)),
            'mean_net_gain':float(np.mean(gains)),
            'sign_disagree_replica_A':sum(x['across_replica_sign_disagree_A'] for x in cs),
            'sign_disagree_replica_B':sum(x['across_replica_sign_disagree_B'] for x in cs),
            'mean_by_age':{str(age):{p+str(rep):float(np.mean([
                  seen[(a,age,skill,p,rep)] for a in range(41000,41000+N_AGENTS)]))
                  for p in PANELS for rep in REPEATS}
                  for age in AGES}
        }
    return transitions,summary


def csv_out(path,rows):
    with path.open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)


def self_test():
    assert len({policy_seed(41000,1,1,p,r) for p in PANELS for r in REPEATS})==4
    assert len({PANEL_SEED[p]+t*10000+k for p in PANELS for t in TASKS for k in range(12)})==48
    # Signature has no age: policy seed cannot change with checkpoint.
    assert policy_seed(41000,1,0,'A',0)==policy_seed(41000,1,0,'A',0)
    toy=[]
    for a in range(41000,41000+N_AGENTS):
        for age in AGES:
            for skill in ('goto','fetch'):
                for panel in PANELS:
                    for rep in REPEATS:
                        s=age//30 if skill=='goto' else 16-age//30
                        s=max(0,min(s,12))
                        toy.append(dict(agent=a,age=age,task=skill,panel=panel,
                                        replica=rep,successes=s,n=12,p=s/12))
    transitions,summary=analyze(toy)
    assert len(transitions)==24*15*2
    assert summary['fetch']['fourfold_down']==24*12
    assert summary['goto']['fourfold_up']==24*11
    print('GAMMA05 synthetic preflight PASS',flush=True)


def main():
    ar=argparse.ArgumentParser();ar.add_argument('--self-test',action='store_true');ar.add_argument('--smoke',action='store_true')
    args=ar.parse_args()
    self_test()
    if args.self_test:return
    if args.smoke:base.smoke();return
    base.smoke()
    rows=train_and_measure()
    OUT.mkdir(exist_ok=True)
    csv_out(OUT/'trajectory_replications.csv',rows)
    try:
        transitions,per_skill=analyze(rows)
    except Exception as exc:
        (OUT/'summary.json').write_text(json.dumps({'status':'TECHNICAL_NO_GO','error':str(exc)},indent=2))
        raise
    csv_out(OUT/'transition_metrics.csv',transitions)
    result={'status':'COMPLETE_DESCRIPTIVE_STUDY','question':'replicated policy evaluation with fixed tie-break seeds; NOT H3',
            'agents':N_AGENTS,'training_episodes':N_AGENTS*480,
            'evaluation_episodes':len(rows)*12,'rows':len(rows),'transitions':len(transitions),
            'per_skill':per_skill}
    (OUT/'summary.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    (OUT/'manifest.json').write_text(json.dumps({
        'protocol_version':'GAMMA05-v1.0',
        'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'base_script_sha256':hashlib.sha256(Path(base.__file__).read_bytes()).hexdigest(),
        'world_panels':PANEL_SEED,'skills':['goto','fetch'],'policy_rng_age_independent':True,
        'repeats':list(REPEATS),'training_agents':list(range(41000,41000+N_AGENTS)),
        'checkpoints':AGES},indent=2),encoding='utf-8')
    print('GAMMA05 COMPLETE',json.dumps({k:v for k,v in result.items() if k!='per_skill'}),flush=True)
    for k,v in per_skill.items():print('GAMMA05 SKILL',k,json.dumps({m:n for m,n in v.items() if m!='mean_by_age'}),flush=True)

if __name__=='__main__':main()
