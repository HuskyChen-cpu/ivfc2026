#!/usr/bin/env python3
"""CPU-only check of CaRL's CARLA 0.9.16 port surface.

CaRL ships two leaderboard forks:
  * `custom_leaderboard` for RL training (gym port, NextRoute, 3-arg setup);
  * `original_leaderboard` for evaluation (standard leaderboard API).

The evaluation agent is close to the official 0.9.16 API, but the training
environment is not: `env_agent.py` imports `NextRoute`, which exists only in
CaRL's custom leaderboard. Porting the full training stack is a project, not a
version swap.

No CARLA, no GPU, no model weights.
"""
from __future__ import annotations

from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
CARL = REPO / "repos/ad_models/carl_carla_src"
OFFICIAL = REPO / "repos/ad_models/leaderboard_0916/leaderboard/autoagents"


def main() -> None:
    readme = (CARL / "README.md").read_text()
    setup = (CARL / "setup_carla.sh").read_text()
    req = (CARL / "team_code_requirements.txt").read_text()
    eval_agent = (CARL / "eval_agent.py").read_text()
    env_agent = (CARL / "env_agent.py").read_text()
    custom_wrapper = (CARL / "custom_leaderboard_agent_wrapper.py").read_text()
    custom_eval = (CARL / "custom_leaderboard_evaluator.py").read_text()
    original_eval = (CARL / "original_leaderboard_evaluator.py").read_text()

    # The whole CARLA folder is pinned to 0.9.15.
    assert "CARLA 0.9.15" in readme
    assert "carla-0-9-15-linux" in setup
    assert "carla==0.9.15" in req
    assert "torch==2.5.1" in req

    # The two forks have different jobs.
    assert "custom_leaderboard" in readme and "used to train models" in readme
    assert "original_leaderboard" in readme and "used for evaluating models" in readme

    # Training stack needs CaRL's custom leaderboard.
    assert "from leaderboard.autoagents.agent_wrapper import NextRoute" in env_agent
    assert "raise NextRoute(" in env_agent
    assert "def setup(self, exp_folder, port, route_config):" in env_agent
    assert "class NextRoute(Exception):" in custom_wrapper
    assert "self.agent_instance.setup(args.agent_config, args.gym_port, config)" in custom_eval
    assert '"--gym_port"' in custom_eval or "'--gym_port'" in custom_eval

    # Official 0.9.16 does not provide NextRoute.
    official_wrapper = (OFFICIAL / "agent_wrapper.py").read_text()
    official_agent = (OFFICIAL / "autonomous_agent.py").read_text()
    assert "NextRoute" not in official_wrapper
    assert "NextRoute" not in official_agent
    assert "class Track(Enum):" in official_agent
    assert "MAP = 'MAP'" in official_agent

    # Evaluation agent: MAP track, no sensors, standard CDP calls.
    assert "def setup(self, path_to_conf_file, route_index=None):" in eval_agent
    assert "self.track = autonomous_agent.Track.MAP" in eval_agent
    assert "def sensors(self):" in eval_agent
    assert "sensors = []" in eval_agent
    assert "NextRoute" not in eval_agent
    assert "gym_port" not in eval_agent
    assert "CarlaDataProvider.get_hero_actor()" in eval_agent
    assert "CarlaDataProvider.get_map()" in eval_agent
    assert "CarlaDataProvider.get_all_actors().filter('vehicle*')" in eval_agent

    cdp = (REPO / "repos/ad_models/scenario_runner_0916/srunner/scenariomanager/carla_data_provider.py").read_text()
    for method in ("def get_hero_actor()", "def get_map(world=None)", "def get_all_actors()"):
        assert method in cdp, method

    # Evaluator setup signatures differ: CaRL passes a second route string,
    # official 0.9.16 passes only the config path.
    assert "self.agent_instance.setup(args.agent_config, self.route_date_string)" in original_eval
    official_eval = (REPO / "repos/ad_models/leaderboard_0916/leaderboard/leaderboard_evaluator.py").read_text()
    assert "self.agent_instance.setup(args.agent_config)" in official_eval

    # Consequence: on official 0.9.16, route_index stays None. Debug logging
    # concatenates it into a path, so SAVE_PATH + debug would raise TypeError.
    assert "self.route_index = route_index" in eval_agent
    assert "f'{self.config.exp_name}_{self.route_index}.avi'" in eval_agent

    print("OK: CaRL CARLA 0.9.16 port check (CPU only).")
    print("  training: CARLA 0.9.15 + custom leaderboard (NextRoute, gym_port, 3-arg setup)")
    print("  official 0.9.16: no NextRoute -> env_agent import fails")
    print("  eval: MAP track, no sensors; get_hero_actor/get_map/get_all_actors exist in 0.9.16")
    print("  eval caveat: 0.9.16 calls setup(path) only -> route_index=None; debug paths break")
    print("  recommendation: run CaRL eval in isolated 0.9.15 first; do not port full training stack")


if __name__ == "__main__":
    main()
