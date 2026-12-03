#!/usr/bin/env python3
"""AP04H3K pre-run technical smoke. No Q training and no H3 inference."""
import importlib.util
from pathlib import Path
import gymnasium as gym
import minigrid  # noqa: F401

src = Path(__file__).with_name('AP04H3K_studio_minigrid.py')
spec = importlib.util.spec_from_file_location('ap04h3k',src)
study = importlib.util.module_from_spec(spec)
spec.loader.exec_module(study)


def one_turn(env_id, seed, command, shock):
    env = gym.make(env_id)
    try:
        env.reset(seed=seed)
        u = env.unwrapped
        old_dir = int(u.agent_dir)
        executed = 1-command if shock and command in (0, 1) else command
        env.step(executed)
        actual = int(u.agent_dir)
        expected = (old_dir + (-1 if executed == 0 else 1)) % 4
        assert actual == expected, (env_id, command, shock, old_dir, actual, expected)
        return old_dir,actual,executed
    finally:
        env.close()


def main():
    study.smoke()
    for i, (name, env_id) in enumerate(study.SKILLS):
        for command in (0, 1):
            base = one_turn(env_id, 700+i, command, False)
            swapped = one_turn(env_id, 700+i, command, True)
            assert base[0] == swapped[0]
            assert base[2] == command and swapped[2] == 1-command
            assert base[1] != swapped[1]
        print(f'REMAP PASS {name}: both left/right commands reversed on the same initial world')
    print('TECHNICAL SMOKE PASS; NO TRAINING OR H3 DATA PRODUCED')

if __name__ == '__main__':
    main()