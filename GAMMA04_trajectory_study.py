#!/usr/bin/env python3
"""GAMMA-04 prospective continuous skill-trajectory study; NOT an H3 test."""
import argparse
import csv
import hashlib
import json
import math
import random
from pathlib import Path

import numpy as np
import AP04H3K_studio_minigrid as base

N_AGENTS = 24
TRAIN_EP = 480
CHECKPOINTS = tuple(range(30, 481, 30))
PANELS = ('A', 'B')
PANEL_N = 12
PANEL_SEED = {'A': 2100000, 'B': 3100000}
OUT = Path('risultati_GAMMA04')


def eval_panel(q, agent, age, task, panel):
    env_id = base.SKILLS[task][1]
    successes = 0
    for k in range(PANEL_N):
        world_seed = PANEL_SEED[panel] + task * 10000 + k
        # Independent from training RNG and other panel; fixed across checkpoint.
        policy_seed = (750000000 + agent * 100003 + age * 109 + task * 1009 + k * 7
                       + (0 if panel == 'A' else 50000000))
        r = base.episode(env_id, task, q, world_seed, random.Random(policy_seed),
                         learn=False, shock=False, epsilon=0.0,
                         max_steps=base.EVAL_MAX_STEPS)
        successes += int(r['success'])
    return successes


def train_and_evaluate():
    rows = []
    for i in range(N_AGENTS):
        agent = 40000 + i
        q = {}
        train_rng = random.Random(agent)
        for age in range(1, TRAIN_EP + 1):
            task = (age - 1) % len(base.SKILLS)
            eps = max(.10, .55 * (1 - age / (TRAIN_EP * 1.18)))
            base.episode(base.SKILLS[task][1], task, q, agent * 100000 + age,
                         train_rng, learn=True, epsilon=eps,
                         max_steps=base.TRAIN_MAX_STEPS)
            if age in CHECKPOINTS:
                for t in range(len(base.SKILLS)):
                    for panel in PANELS:
                        count = eval_panel(q, agent, age, t, panel)
                        rows.append(dict(agent=agent, age=age, task=base.SKILLS[t][0],
                                         panel=panel, successes=count, n=PANEL_N,
                                         p=count / PANEL_N))
        print(f'GAMMA04 agent {i+1}/{N_AGENTS} finished', flush=True)
    return rows


def series_metrics(values):
    y = np.array(values, dtype=float)
    diff = np.diff(y)
    # Slope in units of competence probability per checkpoint (30 training episodes).
    late_slope = float(np.polyfit(np.arange(4), y[-4:], 1)[0])
    return dict(net_gain=float(y[-1]-y[0]), negative_steps=int((diff < 0).sum()),
                positive_steps=int((diff > 0).sum()), zero_steps=int((diff == 0).sum()),
                total_variation=float(abs(diff).sum()), early_mean=float(y[:4].mean()),
                late_mean=float(y[-4:].mean()), late_slope=late_slope)


def describe(rows):
    # Complete grid and exact 12-world provenance checks BEFORE estimating metrics.
    expected = {(40000+i,age,skill,panel) for i in range(N_AGENTS)
                for age in CHECKPOINTS for skill,_ in base.SKILLS for panel in PANELS}
    seen = {}
    for row in rows:
        k=(int(row['agent']),int(row['age']),str(row['task']),str(row['panel']))
        if k in seen: raise ValueError(f'duplicate key: {k}')
        if k not in expected: raise ValueError(f'unexpected key: {k}')
        c=int(row['successes'])
        if not (0 <= c <= PANEL_N and int(row['n'])==PANEL_N):
            raise ValueError(f'invalid successes/count: {k}')
        if abs(float(row['p']) - c/PANEL_N) > 1e-12:
            raise ValueError(f'inconsistent p: {k}')
        seen[k]=row
    if set(seen)!=expected:
        raise ValueError(f'incomplete grid: observed {len(seen)} expected {len(expected)}')
    detail=[]
    for i in range(N_AGENTS):
        agent=40000+i
        for skill,_ in base.SKILLS:
            curves={panel:[float(seen[(agent,age,skill,panel)]['p'])
                            for age in CHECKPOINTS] for panel in PANELS}
            met={p:series_metrics(curves[p]) for p in PANELS}
            dA=np.diff(curves['A']);dB=np.diff(curves['B'])
            nonzero=(dA!=0)&(dB!=0)
            consistent=int((np.sign(dA[nonzero])==np.sign(dB[nonzero])).sum())
            n_nonzero=int(nonzero.sum())
            detail.append(dict(agent=agent,task=skill,
                **{f'A_{k}':v for k,v in met['A'].items()},
                **{f'B_{k}':v for k,v in met['B'].items()},
                panel_gap=float(np.mean(abs(np.array(curves['A'])-curves['B']))),
                net_gain_disagreement=abs(met['A']['net_gain']-met['B']['net_gain']),
                both_negative_steps=int(((dA<0)&(dB<0)).sum()),
                trend_sign_agreements=consistent,
                trend_sign_comparable=n_nonzero))
    summary={'status':'COMPLETE_DESCRIPTIVE_STUDY','question':'continuous skill trajectories, NOT H3',
             'training_episodes':N_AGENTS*TRAIN_EP,
             'evaluation_episodes':len(rows)*PANEL_N,
             'rows':len(rows),'agents':N_AGENTS,'checkpoints':len(CHECKPOINTS),
             'panels':list(PANELS),'independent_worlds_per_panel':PANEL_N,
             'per_skill':{}}
    for skill,_ in base.SKILLS:
        group=[r for r in detail if r['task']==skill]
        summary['per_skill'][skill]={
            'series':len(group),
            'mean_net_gain_A':float(np.mean([r['A_net_gain'] for r in group])),
            'mean_net_gain_B':float(np.mean([r['B_net_gain'] for r in group])),
            'agents_with_negative_step_A':sum(r['A_negative_steps']>0 for r in group),
            'agents_with_negative_step_B':sum(r['B_negative_steps']>0 for r in group),
            'mean_panel_gap':float(np.mean([r['panel_gap'] for r in group])),
            'mean_net_gain_disagreement':float(np.mean([r['net_gain_disagreement'] for r in group])),
            'both_negative_steps':sum(r['both_negative_steps'] for r in group),
            'trend_sign_agreement':(sum(r['trend_sign_agreements'] for r in group)
                   /sum(r['trend_sign_comparable'] for r in group)
                   if sum(r['trend_sign_comparable'] for r in group) else None),
            'comparable_transitions':sum(r['trend_sign_comparable'] for r in group),
            'mean_early_A':float(np.mean([r['A_early_mean'] for r in group])),
            'mean_late_A':float(np.mean([r['A_late_mean'] for r in group])),
            'mean_early_B':float(np.mean([r['B_early_mean'] for r in group])),
            'mean_late_B':float(np.mean([r['B_late_mean'] for r in group]))}
    return detail,summary


def write_csv(path, rows):
    if not rows:return
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f, fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def self_test():
    a=series_metrics([0,.1,.2,.3,.2,.3])
    assert a['negative_steps']==1 and a['positive_steps']==4
    assert abs(a['net_gain']-.3)<1e-12
    assert a['zero_steps']==0
    b=series_metrics([.5]*16)
    assert b['negative_steps']==0 and abs(b['late_slope'])<1e-12
    assert len(set(PANEL_SEED.values()))==2
    for t in range(4):
        x={PANEL_SEED['A']+t*10000+k for k in range(PANEL_N)}
        y={PANEL_SEED['B']+t*10000+k for k in range(PANEL_N)}
        assert not(x&y)
    print('GAMMA04 SELF TEST PASS',flush=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--self-test',action='store_true')
    parser.add_argument('--smoke',action='store_true')
    args=parser.parse_args()
    if args.self_test: self_test();return
    if args.smoke:
        self_test();base.smoke();return
    OUT.mkdir(exist_ok=True)
    self_test();base.smoke()
    rows=train_and_evaluate()
    write_csv(OUT/'trajectory_evaluations.csv',rows)
    try:
        metrics,summary=describe(rows)
    except Exception as e:
        (OUT/'summary.json').write_text(json.dumps({'status':'TECHNICAL_NO_GO','error':str(e)},indent=2))
        raise
    write_csv(OUT/'trajectory_metrics.csv',metrics)
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    (OUT/'manifest.json').write_text(json.dumps({
        'protocol_version':'GAMMA04-1.0','script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'base_script_sha256':hashlib.sha256(Path(base.__file__).read_bytes()).hexdigest(),
        'world_panels':PANEL_SEED, 'panel_n':PANEL_N,
        'agents':[40000+i for i in range(N_AGENTS)],'checkpoints':CHECKPOINTS},indent=2),encoding='utf-8')
    print('GAMMA04 RESULT',json.dumps(summary),flush=True)

if __name__=='__main__': main()
