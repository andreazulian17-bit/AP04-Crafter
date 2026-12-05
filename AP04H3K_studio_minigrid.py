#!/usr/bin/env python3
"""AP04H3K: matched competence, differing recent capability growth.
Scientific design: preregistered exploratory predictive test; not EIM/AGI.
Requires: minigrid 3.2.0, gymnasium, numpy.
"""
import argparse
import copy
import csv
import hashlib
import json
import math
import os
import random
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import networkx as nx

SKILLS = (
    ("navigate", "MiniGrid-Empty-Random-5x5-v0"),
    ("goto", "MiniGrid-GoToObject-6x6-N2-v0"),
    ("fetch", "MiniGrid-Fetch-5x5-N2-v0"),
    ("unlock", "MiniGrid-DoorKey-5x5-v0"),
)
ACTIONS = (0, 1, 2, 3, 5, 6)  # turn L/R, forward, pickup, toggle, done
AGES = (120, 240, 360, 480)  # training episodes total; 30 per skill per window
EVAL_N = 12
WINDOW = 120
MIN_PROF = 8  # >= 8/12 canonical successes = operational skill
N_AGENTS = 24
N_PAIRS = 6
POST_EP_PER_SKILL = 24
TRAIN_MAX_STEPS = 65
EVAL_MAX_STEPS = 90
POST_MAX_STEPS = 90
ALPHA = 0.25
GAMMA_Q = 0.92
OUT = Path("risultati_AP04H3K")


def skill_name(j):
    return SKILLS[j][0]


def clamp(x, b=3):
    return int(max(-b, min(b, x)))


def get_target(u, task_index):
    mission = str(getattr(u, 'mission', '')).lower()
    if task_index in (1, 2):
        words = mission.split()
        for col in ('red', 'green', 'blue', 'purple', 'yellow', 'grey'):
            if col in words:
                for kind in ('key', 'ball', 'box'):
                    if kind in words:
                        got = [(x, y) for x in range(u.width) for y in range(u.height)
                               if (o := u.grid.get(x,y)) is not None
                               and o.type == kind and o.color == col]
                        if got:
                            return got[0], kind
    if task_index == 3:
        if u.carrying is None:
            keys = [(x,y) for x in range(u.width) for y in range(u.height)
                    if (o := u.grid.get(x,y)) is not None and o.type == 'key']
            if keys:
                return keys[0], 'key'
        doors = [(x,y) for x in range(u.width) for y in range(u.height)
                 if (o := u.grid.get(x,y)) is not None and o.type == 'door' and not o.is_open]
        if doors:
            return doors[0], 'door'
    goals = [(x,y) for x in range(u.width) for y in range(u.height)
             if (o := u.grid.get(x,y)) is not None and o.type == 'goal']
    if goals:
        return goals[0], 'goal'
    return (u.width - 2, u.height - 2), 'goal'


def state_feature(env, task):
    # Privileged full-grid object locations: scientific simplification, not a visual POMDP agent.
    u = env.unwrapped
    (tx, ty), kind = get_target(u, task)
    x, y = map(int, u.agent_pos)
    dx, dy = tx - x, ty - y
    dirs = ((1,0),(0,1),(-1,0),(0,-1))
    face = int(u.agent_dir)
    fx, fy = dirs[face]
    rx, ry = dirs[(face + 1) % 4]
    forward, sideways = dx*fx + dy*fy, dx*rx + dy*ry
    ahead = u.grid.get(x+fx, y+fy)
    front = 'empty' if ahead is None else ahead.type
    front_code = {'empty':0,'wall':1,'key':2,'door':3,'goal':4,
                  'ball':5,'box':6,'lava':7}.get(front,8)
    door_state = 0
    if front == 'door':
        door_state = (1 if ahead.is_locked else 2 if not ahead.is_open else 3)
    held = u.carrying.type if u.carrying else 'none'
    held_code = {'none':0,'key':1,'ball':2,'box':3}.get(held,4)
    kind_code = {'goal':0,'key':1,'door':2,'ball':3,'box':4}.get(kind,5)
    feature = (task, clamp(forward), clamp(sideways), min(4,abs(dx)+abs(dy)),
               front_code, door_state, held_code, kind_code)
    distance = abs(dx)+abs(dy)
    return feature, distance, held, door_state


def choose(q, feat, rng, epsilon):
    if rng.random() < epsilon:
        return rng.randrange(len(ACTIONS))
    values = q.get(feat)
    if values is None:
        return rng.randrange(len(ACTIONS))
    mx = max(values)
    tied = [k for k,v in enumerate(values) if abs(v-mx)<1e-10]
    return tied[rng.randrange(len(tied))]


def episode(env_id, task, q, seed, rng, learn=False, shock=False, epsilon=0.1,
            max_steps=TRAIN_MAX_STEPS):
    import gymnasium as gym
    import minigrid  # noqa: F401; registers MiniGrid environments
    env = gym.make(env_id)
    obs, info = env.reset(seed=int(seed))
    success = False
    block_count = 0
    steps = 0
    reward_sum = 0.0
    try:
        for _ in range(max_steps):
            feat, old_dist, before_held, before_door = state_feature(env, task)
            idx = choose(q, feat, rng, epsilon)
            requested = ACTIONS[idx]
            executed = 1-requested if shock and requested in (0,1) else requested
            if executed != requested:
                block_count += 1
            obs, reward, terminated, truncated, info = env.step(executed)
            steps += 1
            reward_sum += float(reward)
            success = bool((terminated or truncated) and reward > 0)
            feat_next, new_dist, after_held, after_door = state_feature(env, task)
            if learn:
                # Shaping influences acquisition, but ability is scored ONLY on canonical env reward.
                delta_dist = max(-1, min(1, old_dist - new_dist))
                shaped = 5.0*float(reward) - 0.03 + 0.08*delta_dist
                if before_held == 'none' and after_held != 'none':
                    shaped += 0.7
                if before_door in (1,2) and after_door == 3:
                    shaped += 0.7
                v = q.setdefault(feat, [0.0]*len(ACTIONS))
                nxt = q.get(feat_next)
                boot = 0.0 if (terminated or truncated) else max(nxt) if nxt else 0.0
                v[idx] += ALPHA * (shaped + GAMMA_Q*boot - v[idx])
            if terminated or truncated:
                break
    finally:
        env.close()
    return dict(success=int(success), steps=steps, canonical_reward=round(reward_sum, 6),
                switched_turns=block_count)


def eval_agent(q, run_seed, age):
    # Common held-out seeds for all agents, unlike private training seeds.
    outcomes=[]
    for t, (_, env_id) in enumerate(SKILLS):
        acc=0
        for k in range(EVAL_N):
            eval_seed=2_000_000+t*10000+k
            rng=random.Random(900_000+run_seed*31+age*7+t*23+k)
            res=episode(env_id,t,q,eval_seed,rng,epsilon=0.0,
                        learn=False,max_steps=EVAL_MAX_STEPS)
            acc+=res['success']
        outcomes.append(acc/EVAL_N)
    return outcomes


def train_population(n_agents=N_AGENTS):
    all_records=[]; snaps={}
    for i in range(n_agents):
        rs=30000+i
        rng=random.Random(rs)
        q={}
        counts=[0]*len(SKILLS)
        previous_R=0
        for e in range(1,AGES[-1]+1):
            task=(e-1)%len(SKILLS)
            counts[task]+=1
            eps=max(0.10,0.55*(1-e/(AGES[-1]*1.18)))
            episode(SKILLS[task][1],task,q,rs*100000 + e,rng,
                    learn=True,epsilon=eps,max_steps=TRAIN_MAX_STEPS)
            if e in AGES:
                probs=eval_agent(q,rs,e)
                bits=tuple(int(p>=MIN_PROF/EVAL_N) for p in probs)
                R=sum(bits)
                rec=dict(agent=rs,age=e,R=R,delta_R=(R-previous_R) if e>AGES[0] else None,
                         skill_vector=''.join(map(str,bits)),
                         avg_success=round(sum(probs)/len(probs),6),
                         episode_counts=list(counts),probs=[round(p,6) for p in probs])
                all_records.append(rec)
                snaps[(rs,e)]=copy.deepcopy(q)
                previous_R=R
        print(f'train {i+1}/{n_agents} agent={rs} last_R={R}',flush=True)
    return all_records,snaps


def match_cohorts(records, n_pairs=N_PAIRS):
    # Strict equality of current repertoire, age and counts; gamma difference >= 1 capacity/window.
    candidates=[]
    byage=defaultdict(list)
    for r in records:
        if r['delta_R'] is not None:
            byage[(r['age'],r['skill_vector'])].append(r)
    for (age, vec), group in byage.items():
        if vec == '0000':
            continue
        for i in range(len(group)):
            for j in range(i+1,len(group)):
                a,b=group[i],group[j]
                if a['delta_R'] == b['delta_R']:
                    continue
                if abs(a['avg_success']-b['avg_success'])>0.10:
                    continue
                if any(abs(x-y)>0.25 for x,y in zip(a['probs'],b['probs'])):
                    continue
                hi,lo=(a,b) if a['delta_R']>b['delta_R'] else (b,a)
                candidates.append(((-abs(hi['delta_R']-lo['delta_R']),
                                    sum(abs(x-y) for x,y in zip(a['probs'],b['probs'])),
                                    age,hi['agent'],lo['agent']),hi,lo))
    # PRE-RUN EMENDMENT 1.1: maximum-cardinality matching, rather than greedy.
    # All eligibility thresholds and independent-agent constraints remain unchanged.
    candidates.sort(key=lambda c:c[0])
    graph = nx.Graph()
    edge_choice = {}
    for key, hi, lo in candidates:
        node_pair = tuple(sorted((hi['agent'], lo['agent'])))
        # One agent pair may be eligible at several ages; retain the first,
        # following the original candidate preference order.
        edge_choice.setdefault(node_pair, (key, hi, lo))
    for rank, (nodes, (_key, hi, lo)) in enumerate(sorted(
            edge_choice.items(), key=lambda item: item[1][0])):
        graph.add_edge(*nodes, weight=len(edge_choice)-rank)
    # maxcardinality=True takes precedence over tie-breaking weights.
    chosen = nx.algorithms.matching.max_weight_matching(
        graph, maxcardinality=True, weight='weight')
    selected = [edge_choice[tuple(sorted(nodes))] for nodes in chosen]
    selected.sort(key=lambda item: item[0])
    pairs = [(hi, lo) for _key, hi, lo in selected[:n_pairs]]
    return pairs, len(candidates)


def shock_followup(agent_row,q,role,pair_id):
    rows=[]
    # Cloned Q-tables and random states per branch; learning remains ON under both conditions.
    for condition in ('normal','shock'):
        q_copy=copy.deepcopy(q)
        random_policy=random.Random(50_000_000+agent_row['agent']*7+agent_row['age'])
        for round_idx in range(POST_EP_PER_SKILL):
            for task,(_,env_id) in enumerate(SKILLS):
                # The same shock test worlds for every pair, policy age and condition.
                seed=8_000_000 + task*100000 + round_idx
                result=episode(env_id,task,q_copy,seed,random_policy,
                               learn=True,shock=(condition=='shock'),epsilon=0.15,
                               max_steps=POST_MAX_STEPS)
                rows.append(dict(pair=pair_id,role=role,agent=agent_row['agent'],
                                 age=agent_row['age'],current_R=agent_row['R'],
                                 gamma_count=agent_row['delta_R'],condition=condition,
                                 round_idx=round_idx,skill=skill_name(task),**result))
    return rows


def analyse_followup(rows,pairs):
    grouped=defaultdict(list)
    for r in rows:
        grouped[(r['pair'],r['role'],r['condition'])].append(r['success'])
    costs={}
    for pair_idx in range(len(pairs)):
        for role in ('fast','slow'):
            normal=grouped[(pair_idx,role,'normal')]
            shock=grouped[(pair_idx,role,'shock')]
            costs[(pair_idx,role)]=float(np.mean(shock)-np.mean(normal))
    deltas=[costs[(i,'fast')]-costs[(i,'slow')] for i in range(len(pairs))]
    rng=np.random.default_rng(20261203)
    bs=[float(np.mean(rng.choice(deltas,size=len(deltas),replace=True))) for _ in range(5000)]
    ci=list(map(float,np.percentile(bs,[2.5,97.5])))
    exposed=sum(r['switched_turns'] for r in rows if r['condition']=='shock')
    return dict(number_independent_pairs=len(pairs),difference_in_shock_cost_fast_minus_slow=round(float(np.mean(deltas)),6),
                bootstrap_CI95=[round(x,6) for x in ci],pairs=[round(x,6) for x in deltas],
                blocked_or_remapped_turns=exposed,
                interpretation=('INCONCLUSIVE' if ci[0]<=0<=ci[1] else
                    'POSITIVE_PRELIMINARY' if ci[0]>0 else 'NEGATIVE_PRELIMINARY'))


def dump_csv(path, rows):
    if not rows:return
    columns=list(rows[0].keys())
    with open(path,'w',encoding='utf-8',newline='') as fh:
        writer=csv.DictWriter(fh,fieldnames=columns)
        writer.writeheader()
        for row in rows:
            writer.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(tuple,list)) else v for k,v in row.items()})


def smoke():
    import gymnasium as gym
    import minigrid
    for idx,(name,env_id) in enumerate(SKILLS):
        env=gym.make(env_id)
        try:
            env.reset(seed=999)
            feat,dist,held,door=state_feature(env,idx)
            assert len(feat)==8 and isinstance(dist,int),feat
            _obs,reward,done,truncated,info=env.step(0)
            print('SMOKE PASS',name,env_id,feat,flush=True)
        finally:env.close()


def self_test():
    a={'agent':1,'age':240,'delta_R':1,'R':2,'skill_vector':'1100','probs':[0.75,0.75,0.25,0.0],'avg_success':0.4375}
    b={'agent':2,'age':240,'delta_R':0,'R':2,'skill_vector':'1100','probs':[0.75,0.75,0.25,0.0],'avg_success':0.4375}
    pairs,count=match_cohorts([a,b],n_pairs=1)
    assert len(pairs)==1 and pairs[0][0]['agent']==1
    bad={**b,'age':360,'agent':3}
    assert len(match_cohorts([a,bad],1)[0])==0
    sample=[]
    for k in range(6):
        for role in ('fast','slow'):
            for condition in ('normal','shock'):
                for z in range(10):
                    success=int(condition=='normal' or (role=='fast' and z<8) or (role=='slow' and z<4))
                    sample.append(dict(pair=k,role=role,condition=condition,success=success,switched_turns=int(condition=='shock')))
    result=analyse_followup(sample,[None]*6)
    assert result['difference_in_shock_cost_fast_minus_slow']>0
    print('SELF-TEST PASS',result,flush=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--self-test',action='store_true')
    parser.add_argument('--smoke',action='store_true')
    parser.add_argument('--agents',type=int,default=N_AGENTS)
    args=parser.parse_args()
    if args.self_test:
        self_test();return
    if args.smoke:
        smoke();return
    OUT.mkdir(exist_ok=True)
    smoke()
    records,snaps=train_population(args.agents)
    dump_csv(OUT/'train_checkpoints.csv',records)
    matches,candidates=match_cohorts(records)
    match_descriptions=[]
    for i,(hi,lo) in enumerate(matches):
        match_descriptions.append(dict(pair=i,age=hi['age'],skills=hi['skill_vector'],
                                       fast_agent=hi['agent'],slow_agent=lo['agent'],
                                       fast_delta_R=hi['delta_R'],slow_delta_R=lo['delta_R'],
                                       fast_success=hi['probs'],slow_success=lo['probs']))
    with open(OUT/'matching.json','w') as f:
        json.dump(dict(candidate_edges=candidates,valid_pairs=len(matches),
                       required_pairs=N_PAIRS,pairs=match_descriptions),f,indent=2)
    if len(matches)<N_PAIRS:
        outcome=dict(status='NO_GO',reason='Fewer than six independent, competence-matched pairs with differing recent repertoire growth.',
                     population=args.agents,valid_pairs=len(matches),candidate_edges=candidates)
    else:
        followup=[]
        for i,(hi,lo) in enumerate(matches):
            for role,agent in (('fast',hi),('slow',lo)):
                followup.extend(shock_followup(agent,snaps[(agent['agent'],agent['age'])],role,i))
            print(f'controlled shock pair {i+1}/{len(matches)}',flush=True)
        dump_csv(OUT/'shock_episodes.csv',followup)
        test=analyse_followup(followup,matches)
        outcome=dict(status=('VALID_TEST' if test['blocked_or_remapped_turns']>0 else 'NO_GO'),
                     note='Exploratory predictive association; not a causal demonstration of Gamma or EIM.',
                     **test)
    with open(OUT/'verdict.json','w') as f:
        json.dump(outcome,f,indent=2)
    print('AP04H3K RESULT',json.dumps(outcome),flush=True)

if __name__=='__main__':main()
