"""
Layer 1 — 泊松单场比赛预测
Layer 2 — 小组赛积分榜模拟
─────────────────────────────────────────────────────────
泊松模型核心公式：
  λ_home = AVG × attack_home × (1/defense_away) × home_boost
  λ_away = AVG × attack_away × (1/defense_home)

  P(进X球) = λ^X * e^(-λ) / X!
  P(胜) = ΣΣ P(i>j)，P(平) = ΣΣ P(i=j)，P(负) = ΣΣ P(i<j)
─────────────────────────────────────────────────────────
"""
import math
import pandas as pd
import numpy as np
from typing import Tuple, Dict, List, Optional
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config.settings import (
    LEAGUE_AVG_GOALS, POISSON_K_MAX, HOME_BOOST_FACTOR, RANDOM_SEED
)

# ── 基础泊松工具 ──────────────────────────────────────

def _poisson_pmf(k: int, lam: float) -> float:
    """P(X=k) = λ^k * e^(-λ) / k!"""
    if lam <= 0:
        return 1.0 if k == 0 else 0.0
    return (lam ** k) * math.exp(-lam) / math.factorial(k)


def compute_lambdas(
    atk_a: float, def_a: float,
    atk_b: float, def_b: float,
    a_is_home: bool = False,
    b_is_home: bool = False,
) -> Tuple[float, float]:
    """
    计算A、B两队的期望进球数λ（泊松参数）。

    λ_A = AVG × atk_A × (1/def_B) × [home_boost if A is host]
    λ_B = AVG × atk_B × (1/def_A) × [home_boost if B is host]
    """
    base = LEAGUE_AVG_GOALS
    lam_a = base * atk_a * (1.0 / max(def_b, 0.1))
    lam_b = base * atk_b * (1.0 / max(def_a, 0.1))
    if a_is_home:
        lam_a *= HOME_BOOST_FACTOR
    if b_is_home:
        lam_b *= HOME_BOOST_FACTOR
    return round(lam_a, 4), round(lam_b, 4)


def win_draw_loss_probs(lam_a: float, lam_b: float) -> Tuple[float, float, float]:
    """
    从两个独立泊松分布计算 P(A胜), P(平), P(A负)。
    截断到 POISSON_K_MAX 个进球。
    """
    p_win, p_draw, p_loss = 0.0, 0.0, 0.0
    for i in range(POISSON_K_MAX + 1):
        pi = _poisson_pmf(i, lam_a)
        for j in range(POISSON_K_MAX + 1):
            pj = _poisson_pmf(j, lam_b)
            prob = pi * pj
            if i > j:
                p_win  += prob
            elif i == j:
                p_draw += prob
            else:
                p_loss += prob
    total = p_win + p_draw + p_loss
    if total <= 0:
        return 0.33, 0.34, 0.33
    return p_win / total, p_draw / total, p_loss / total


def predict_score(lam_a: float, lam_b: float) -> Tuple[int, int]:
    """
    用泊松分布的众数（最大概率比分）作为预测比分。
    返回 (goals_a, goals_b)
    """
    best_prob = -1
    best_score = (1, 1)
    for i in range(POISSON_K_MAX + 1):
        for j in range(POISSON_K_MAX + 1):
            p = _poisson_pmf(i, lam_a) * _poisson_pmf(j, lam_b)
            if p > best_prob:
                best_prob = p
                best_score = (i, j)
    return best_score


def sample_score(lam_a: float, lam_b: float, rng: np.random.Generator) -> Tuple[int, int]:
    """
    蒙特卡洛用：从泊松分布随机采样一个比分。
    """
    return int(rng.poisson(lam_a)), int(rng.poisson(lam_b))


def predict_match(team_a: dict, team_b: dict, a_home: bool = False, b_home: bool = False) -> dict:
    """
    给定两支球队的数据字典，返回完整的比赛预测结果。

    返回dict字段:
        team_a, team_b, lam_a, lam_b,
        prob_win, prob_draw, prob_loss,
        predicted_score_a, predicted_score_b,
        win_pct_a, win_pct_b  (仅供参考)
    """
    lam_a, lam_b = compute_lambdas(
        team_a["attack_lambda"], team_a["defense_factor"],
        team_b["attack_lambda"], team_b["defense_factor"],
        a_is_home=a_home, b_is_home=b_home,
    )
    p_win, p_draw, p_loss = win_draw_loss_probs(lam_a, lam_b)
    score_a, score_b = predict_score(lam_a, lam_b)

    return {
        "team_a":             team_a["id"],
        "team_a_name":        team_a["name"],
        "team_a_flag":        team_a["flag"],
        "team_b":             team_b["id"],
        "team_b_name":        team_b["name"],
        "team_b_flag":        team_b["flag"],
        "lam_a":              lam_a,
        "lam_b":              lam_b,
        "prob_win":           round(p_win,  3),
        "prob_draw":          round(p_draw, 3),
        "prob_loss":          round(p_loss, 3),
        "predicted_score_a":  score_a,
        "predicted_score_b":  score_b,
    }


# ── 小组赛积分榜 ─────────────────────────────────────

def _points(win: bool, draw: bool) -> int:
    return 3 if win else (1 if draw else 0)


def _simulate_group_records(
    group_teams: List[dict],
    mode: str = "deterministic",
    rng: Optional[np.random.Generator] = None,
) -> List[dict]:
    """小组赛模拟核心，返回按晋级规则排序的纯Python记录。"""
    if rng is None:
        rng = np.random.default_rng(RANDOM_SEED)

    stats = {t["id"]: {"id": t["id"], "name": t["name"], "flag": t["flag"],
                       "fifa_rank": t.get("fifa_rank", 999),
                       "played": 0, "wins": 0, "draws": 0, "losses": 0,
                       "gf": 0, "ga": 0, "gd": 0, "points": 0}
             for t in group_teams}

    for i, a in enumerate(group_teams):
        for b in group_teams[i + 1:]:
            lam_a, lam_b = compute_lambdas(
                a["attack_lambda"], a["defense_factor"],
                b["attack_lambda"], b["defense_factor"],
                a_is_home=a.get("home_boost", False),
                b_is_home=b.get("home_boost", False),
            )
            if mode == "sample":
                goals_a, goals_b = sample_score(lam_a, lam_b, rng)
            else:
                goals_a, goals_b = predict_score(lam_a, lam_b)

            for tid, goals_for, goals_against in [
                (a["id"], goals_a, goals_b),
                (b["id"], goals_b, goals_a),
            ]:
                team_stats = stats[tid]
                team_stats["played"] += 1
                team_stats["gf"] += goals_for
                team_stats["ga"] += goals_against
                team_stats["gd"] += goals_for - goals_against
                if goals_for > goals_against:
                    team_stats["wins"] += 1
                    team_stats["points"] += 3
                elif goals_for == goals_against:
                    team_stats["draws"] += 1
                    team_stats["points"] += 1
                else:
                    team_stats["losses"] += 1

    records = sorted(
        stats.values(),
        key=lambda row: (-row["points"], -row["gd"], -row["gf"], row["fifa_rank"]),
    )
    for rank, record in enumerate(records, start=1):
        record["rank"] = rank
    return records


def simulate_group(
    group_teams: List[dict],
    mode: str = "deterministic",
    rng: Optional[np.random.Generator] = None,
) -> pd.DataFrame:
    """
    模拟一组小组赛（6场轮循赛），返回积分榜DataFrame。

    mode:
      'deterministic' — 用预测比分（众数）计算积分
      'sample'        — 从泊松采样比分（蒙特卡洛用）

    积分榜字段：
        id, name, flag, played, wins, draws, losses,
        gf, ga, gd, points
    """
    return pd.DataFrame(_simulate_group_records(group_teams, mode=mode, rng=rng))


def simulate_all_groups(
    scored_df: pd.DataFrame,
    mode: str = "deterministic",
    rng: Optional[np.random.Generator] = None,
) -> Dict[str, pd.DataFrame]:
    """
    模拟全部12组小组赛，返回 {group: 积分榜DataFrame}
    """
    from utils.data_loader import get_teams_by_group
    if rng is None:
        rng = np.random.default_rng(RANDOM_SEED)
    groups_dict = get_teams_by_group(scored_df)
    results = {}
    for g, df in groups_dict.items():
        teams_list = df.to_dict("records")
        results[g] = simulate_group(teams_list, mode=mode, rng=rng)
    return results


def simulate_all_groups_records(
    group_teams: Dict[str, List[dict]],
    rng: np.random.Generator,
) -> Dict[str, List[dict]]:
    """蒙特卡洛热路径：避免每次模拟重复创建12个DataFrame。"""
    return {
        group: _simulate_group_records(teams, mode="sample", rng=rng)
        for group, teams in group_teams.items()
    }


def get_group_qualifiers(group_results: Dict[str, pd.DataFrame]) -> Tuple[List[dict], List[dict]]:
    """
    根据小组赛结果确定32强出线名单。
    规则：每组前2名直接出线，8支最好的第三名出线。

    返回: (直接出线队伍列表, 最佳第三名出线队伍列表)
    """
    top2 = []
    thirds = []

    for g, table in group_results.items():
        top2.append({"group": g, "pos": 1, **table.iloc[0].to_dict()})
        top2.append({"group": g, "pos": 2, **table.iloc[1].to_dict()})
        if len(table) >= 3:
            thirds.append({"group": g, "pos": 3, **table.iloc[2].to_dict()})

    # 最佳第三名：按积分→净胜球→进球数排序取前8
    thirds_sorted = sorted(thirds, key=lambda x: (x["points"], x["gd"], x["gf"]), reverse=True)
    best_thirds = thirds_sorted[:8]

    return top2, best_thirds


def get_group_qualifiers_records(
    group_results: Dict[str, List[dict]],
) -> Tuple[List[dict], List[dict]]:
    """纯Python版本的32强出线筛选，供蒙特卡洛热路径使用。"""
    top2 = []
    thirds = []
    for group, table in group_results.items():
        top2.append({"group": group, "pos": 1, **table[0]})
        top2.append({"group": group, "pos": 2, **table[1]})
        thirds.append({"group": group, "pos": 3, **table[2]})

    thirds.sort(key=lambda row: (-row["points"], -row["gd"], -row["gf"], row["fifa_rank"]))
    return top2, thirds[:8]


if __name__ == "__main__":
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
    from utils.data_loader import load_teams
    from models.team_rating import compute_overall_scores

    teams = load_teams()
    scored = compute_overall_scores(teams)
    group_results = simulate_all_groups(scored)

    for g, table in sorted(group_results.items()):
        print(f"\n=== 小组 {g} ===")
        print(table[["rank", "flag", "name", "played", "wins", "draws", "losses",
                      "gf", "ga", "gd", "points"]].to_string(index=False))
