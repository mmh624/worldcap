"""
数据加载工具 — 从JSON文件读取球队信息，构建Pandas DataFrame
"""
import json
import os
import pandas as pd
from typing import Dict

# 允许从模块任意位置导入
_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(_DIR, "..", "data")
TEAMS_PATH = os.path.join(DATA_DIR, "teams_2026.json")
RANKINGS_PATH = os.path.join(DATA_DIR, "fifa_rankings_2026-06-11.json")


def _read_json(path: str) -> Dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _validate_teams(df: pd.DataFrame) -> None:
    """在模型运行前验证48队分组与ID完整性。"""
    if len(df) != 48:
        raise ValueError(f"Expected 48 teams, found {len(df)}")
    if df["id"].duplicated().any():
        duplicates = df.loc[df["id"].duplicated(), "id"].tolist()
        raise ValueError(f"Duplicate team IDs: {duplicates}")

    group_counts = df.groupby("group").size().to_dict()
    expected_groups = set("ABCDEFGHIJKL")
    if set(group_counts) != expected_groups or any(count != 4 for count in group_counts.values()):
        raise ValueError(f"Invalid group composition: {group_counts}")


def load_teams() -> pd.DataFrame:
    """
    加载48支球队信息，返回DataFrame。

    字段说明：
        id, name, name_en, flag, fifa_rank, group, confederation,
        world_cup_wins, world_cup_finals, world_cup_semis,
        attack_score, defense_score, player_strength, recent_form, home_boost
    """
    data = _read_json(TEAMS_PATH)
    teams = pd.DataFrame(data["teams"])
    _validate_teams(teams)

    ranking_data = _read_json(RANKINGS_PATH)
    rankings = pd.DataFrame(ranking_data["rankings"])[
        ["id", "fifa_code", "rank", "points"]
    ].rename(columns={"rank": "fifa_rank", "points": "fifa_points"})

    teams = teams.drop(columns=["fifa_rank"], errors="ignore").merge(
        rankings,
        on="id",
        how="left",
        validate="one_to_one",
    )
    missing = teams.loc[teams["fifa_rank"].isna(), "id"].tolist()
    if missing:
        raise ValueError(f"Missing FIFA ranking snapshot for: {missing}")

    teams["fifa_rank"] = teams["fifa_rank"].astype(int)
    return teams


def load_data_metadata() -> Dict:
    """返回页面展示所需的数据来源与快照日期。"""
    teams_data = _read_json(TEAMS_PATH)
    ranking_data = _read_json(RANKINGS_PATH)
    return {
        "group_source": teams_data.get("group_source", ""),
        "group_data_as_of": teams_data.get("group_data_as_of", ""),
        "ranking_source": ranking_data.get("source", ""),
        "ranking_source_url": ranking_data.get("source_url", ""),
        "ranking_as_of": ranking_data.get("as_of", ""),
        "ranking_schedule_id": ranking_data.get("schedule_id", ""),
    }


def get_teams_by_group(df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    """按小组分组，返回 {group_label: DataFrame}"""
    return {g: sub.reset_index(drop=True) for g, sub in df.groupby("group")}


def get_team_by_id(df: pd.DataFrame, team_id: str) -> Dict:
    """根据id取单支球队信息，返回dict"""
    row = df[df["id"] == team_id]
    if row.empty:
        raise ValueError(f"Team not found: {team_id}")
    return row.iloc[0].to_dict()


def team_display(t: Dict) -> str:
    """返回 '🇦🇷 阿根廷' 格式的显示字符串"""
    return f"{t['flag']} {t['name']}"
