"""
Layer 2 — 淘汰赛三阶段制胜模型
─────────────────────────────────────────────────────────
阶段1: 90分钟正常时间（泊松比分）
阶段2: 平局→加时赛（λ × EXTRA_TIME_FACTOR）
阶段3: 加时仍平→点球大战（强队55%胜率为基础）
─────────────────────────────────────────────────────────
"""
import math
import pandas as pd
import numpy as np
from typing import Tuple, Dict, List, Optional
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config.settings import (
    EXTRA_TIME_FACTOR, PENALTY_WIN_PROB_BASE, RANDOM_SEED, POISSON_K_MAX
)
from models.group_stage import compute_lambdas, predict_score, sample_score, _poisson_pmf


def penalty_win_prob(overall_a: float, overall_b: float) -> float:
    """
    点球大战：根据综合实力差距微调胜率。
    基础55%，差距每10分调整2%。
    """
    diff = overall_a - overall_b
    p = PENALTY_WIN_PROB_BASE + (diff / 10.0) * 0.02
    return max(0.35, min(0.65, p))   # 约束在[35%, 65%]


def simulate_knockout_match(
    team_a: dict,
    team_b: dict,
    mode: str = "deterministic",
    rng: Optional[np.random.Generator] = None,
) -> dict:
    """
    模拟一场淘汰赛。

    mode:
      'deterministic' — 概率最高路径（预测比分）
      'sample'        — 蒙特卡洛随机采样

    返回dict:
        winner_id, loser_id, winner_name, winner_flag,
        score_a, score_b, decided_by ('regular'/'extra_time'/'penalty'),
        prob_a_win (全程胜率)
    """
    if rng is None:
        rng = np.random.default_rng(RANDOM_SEED)

    a_home = team_a.get("home_boost", False)
    b_home = team_b.get("home_boost", False)

    lam_a, lam_b = compute_lambdas(
        team_a["attack_lambda"], team_a["defense_factor"],
        team_b["attack_lambda"], team_b["defense_factor"],
        a_is_home=a_home, b_is_home=b_home,
    )

    # ── 阶段1: 90分钟 ────────────────────────────────
    if mode == "sample":
        ga, gb = sample_score(lam_a, lam_b, rng)
    else:
        ga, gb = predict_score(lam_a, lam_b)

    decided_by = "regular"

    if ga != gb:
        winner_id = team_a["id"] if ga > gb else team_b["id"]
    else:
        # ── 阶段2: 加时赛 ────────────────────────────
        et_lam_a = lam_a * EXTRA_TIME_FACTOR
        et_lam_b = lam_b * EXTRA_TIME_FACTOR

        if mode == "sample":
            et_a, et_b = sample_score(et_lam_a, et_lam_b, rng)
        else:
            et_a, et_b = predict_score(et_lam_a, et_lam_b)

        ga += et_a
        gb += et_b

        if ga != gb:
            winner_id = team_a["id"] if ga > gb else team_b["id"]
            decided_by = "extra_time"
        else:
            # ── 阶段3: 点球大战 ──────────────────────
            decided_by = "penalty"
            p_a = penalty_win_prob(
                team_a.get("overall_score", 50),
                team_b.get("overall_score", 50),
            )
            if mode == "sample":
                winner_id = team_a["id"] if rng.random() < p_a else team_b["id"]
            else:
                # deterministic: 综合实力强的胜
                winner_id = team_a["id"] if team_a.get("overall_score", 50) >= team_b.get("overall_score", 50) else team_b["id"]

    winner = team_a if winner_id == team_a["id"] else team_b
    loser  = team_b if winner_id == team_a["id"] else team_a

    return {
        "team_a":       team_a["id"],
        "team_a_name":  team_a["name"],
        "team_a_flag":  team_a["flag"],
        "team_b":       team_b["id"],
        "team_b_name":  team_b["name"],
        "team_b_flag":  team_b["flag"],
        "score_a":      ga,
        "score_b":      gb,
        "decided_by":   decided_by,
        "winner_id":    winner["id"],
        "winner_name":  winner["name"],
        "winner_flag":  winner["flag"],
        "loser_id":     loser["id"],
        "loser_name":   loser["name"],
    }


def build_bracket_r32(
    top2: List[dict],
    best_thirds: List[dict],
    scored_df: pd.DataFrame,
    team_lookup: Optional[Dict[str, dict]] = None,
) -> List[Tuple[dict, dict]]:
    """
    按FIFA公布的2026世界杯32强种子槽构建对阵。

    八个小组第一对阵最佳第三名时，依据每个比赛槽允许的小组集合
    做确定性匹配；返回顺序按后续淘汰赛树排列，保证16强到决赛的
    连线与官方赛程一致。

    返回: [(team_a, team_b), ...] 共16场对阵
    """
    if len(top2) != 24 or len(best_thirds) != 8:
        raise ValueError(
            f"Round of 32 requires 24 top-two teams and 8 third-place teams; "
            f"got {len(top2)} and {len(best_thirds)}"
        )

    id_to_row = team_lookup or {
        row["id"]: row.to_dict() for _, row in scored_df.iterrows()
    }
    group_firsts = {q["group"]: q for q in top2 if q["pos"] == 1}
    group_seconds = {q["group"]: q for q in top2 if q["pos"] == 2}
    thirds_by_group = {q["group"]: q for q in best_thirds}

    third_slots = {
        74: set("ABCDF"),
        77: set("CDFGH"),
        79: set("CEFHI"),
        80: set("EHIJK"),
        81: set("BEFIJ"),
        82: set("AEHIJ"),
        85: set("EFGIJ"),
        87: set("DEIJL"),
    }

    def assign_thirds(slot_numbers: List[int], remaining_groups: set) -> Optional[Dict[int, str]]:
        if not slot_numbers:
            return {}
        slot = min(
            slot_numbers,
            key=lambda number: len(third_slots[number] & remaining_groups),
        )
        rest = [number for number in slot_numbers if number != slot]
        for group in sorted(third_slots[slot] & remaining_groups):
            assigned = assign_thirds(rest, remaining_groups - {group})
            if assigned is not None:
                return {slot: group, **assigned}
        return None

    third_assignment = assign_thirds(list(third_slots), set(thirds_by_group))
    if third_assignment is None:
        groups = "".join(sorted(thirds_by_group))
        raise ValueError(f"Unable to allocate best third-place groups: {groups}")

    def full_team(qualifier: dict) -> dict:
        return {**id_to_row.get(qualifier["id"], {}), **qualifier}

    def direct(group_a: str, pos_a: int, group_b: str, pos_b: int) -> Tuple[dict, dict]:
        source_a = group_firsts if pos_a == 1 else group_seconds
        source_b = group_firsts if pos_b == 1 else group_seconds
        return full_team(source_a[group_a]), full_team(source_b[group_b])

    def versus_third(first_group: str, match_number: int) -> Tuple[dict, dict]:
        third_group = third_assignment[match_number]
        return full_team(group_firsts[first_group]), full_team(thirds_by_group[third_group])

    matches = {
        73: direct("A", 2, "B", 2),
        74: versus_third("E", 74),
        75: direct("F", 1, "C", 2),
        76: direct("C", 1, "F", 2),
        77: versus_third("I", 77),
        78: direct("E", 2, "I", 2),
        79: versus_third("A", 79),
        80: versus_third("L", 80),
        81: versus_third("D", 81),
        82: versus_third("G", 82),
        83: direct("K", 2, "L", 2),
        84: direct("H", 1, "J", 2),
        85: versus_third("B", 85),
        86: direct("J", 1, "H", 2),
        87: versus_third("K", 87),
        88: direct("D", 2, "G", 2),
    }

    bracket_order = [74, 77, 73, 75, 83, 84, 81, 82, 76, 78, 79, 80, 86, 88, 85, 87]
    return [matches[number] for number in bracket_order]


def simulate_full_knockout(
    bracket: List[Tuple[dict, dict]],
    scored_df: pd.DataFrame,
    mode: str = "deterministic",
    rng: Optional[np.random.Generator] = None,
    team_lookup: Optional[Dict[str, dict]] = None,
) -> Dict:
    """
    完整模拟淘汰赛各轮：32强→16强→8强→4强→决赛→冠军。

    返回完整的淘汰赛结构dict:
    {
      "r32": [match_result, ...],
      "r16": [...],
      "qf":  [...],
      "sf":  [...],
      "final": match_result,
      "champion": team_dict,
      "bracket_tree": [...],   # 嵌套赛程树（前端可视化用）
    }
    """
    if rng is None:
        rng = np.random.default_rng(RANDOM_SEED)

    id_to_row = team_lookup or {
        row["id"]: row.to_dict() for _, row in scored_df.iterrows()
    }
    rounds_map = {16: "r32", 8: "r16", 4: "qf", 2: "sf", 1: "final"}
    all_rounds = {}
    current_matchups = bracket

    for round_size in [16, 8, 4, 2]:
        round_key = rounds_map[round_size]
        results = []
        next_round = []

        for ta, tb in current_matchups:
            # 补充评分字段（如未存在）
            for t in [ta, tb]:
                if "overall_score" not in t or pd.isna(t.get("overall_score")):
                    base = id_to_row.get(t["id"], {})
                    t.update({k: v for k, v in base.items() if k not in t})

            match_res = simulate_knockout_match(ta, tb, mode=mode, rng=rng)
            results.append(match_res)

            winner_id = match_res["winner_id"]
            winner_base = id_to_row.get(winner_id, {})
            winner_full  = {**winner_base, "winner_flag": match_res["winner_flag"],
                           "winner_name": match_res["winner_name"]}
            next_round.append(winner_full)

        all_rounds[round_key] = results

        # 下一轮配对（顺序两两）
        current_matchups = []
        for i in range(0, len(next_round) - 1, 2):
            current_matchups.append((next_round[i], next_round[i + 1]))

    # ── 决赛 ────────────────────────────────────────
    if current_matchups:
        ta, tb = current_matchups[0]
        for t in [ta, tb]:
            if "overall_score" not in t or (isinstance(t.get("overall_score"), float) and math.isnan(t["overall_score"])):
                base = id_to_row.get(t.get("id", ""), {})
                t.update({k: v for k, v in base.items() if k not in t})

        final_match = simulate_knockout_match(ta, tb, mode=mode, rng=rng)
        all_rounds["final"] = [final_match]
        champion_id = final_match["winner_id"]
        champion = id_to_row.get(champion_id, {"id": champion_id,
                                                "name": final_match["winner_name"],
                                                "flag": final_match["winner_flag"]})
        all_rounds["champion"] = champion

    return all_rounds
