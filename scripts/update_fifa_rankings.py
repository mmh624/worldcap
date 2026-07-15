"""从 FIFA 官方接口刷新本届世界杯球队排名快照。"""
from __future__ import annotations

import argparse
import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen


PROJECT_ROOT = Path(__file__).resolve().parents[1]
TEAMS_PATH = PROJECT_ROOT / "data" / "teams_2026.json"
DEFAULT_OUTPUT = PROJECT_ROOT / "data" / "fifa_rankings_2026-06-11.json"
RANKING_PAGE_URL = "https://inside.fifa.com/fifa-world-ranking/men"
RANKING_API_TEMPLATE = (
    "https://api.fifa.com/api/v3/fifarankings/rankings/"
    "rankingsbyschedule?rankingScheduleId={schedule_id}&language=en"
)
FIFA_CODE_ALIASES = {"CHE": "SUI", "CUR": "CUW"}


def _fetch_json(url: str) -> dict:
    request = Request(url, headers={"User-Agent": "worldcup2026-agent/1.0"})
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def _latest_schedule() -> tuple[str, str]:
    request = Request(RANKING_PAGE_URL, headers={"User-Agent": "worldcup2026-agent/1.0"})
    with urlopen(request, timeout=30) as response:
        html = response.read().decode("utf-8")

    match = re.search(
        r'"dates":\[\{"year":"\d{4}","dates":\[\{"id":"([^"]+)"'
        r'.*?"matchWindowEndDate":"(\d{4}-\d{2}-\d{2})"',
        html,
    )
    if not match:
        raise RuntimeError("Unable to locate the latest FIFA ranking schedule")
    return match.group(1), match.group(2)


def _load_tournament_team_codes() -> dict[str, str]:
    with TEAMS_PATH.open("r", encoding="utf-8") as f:
        teams = json.load(f)["teams"]
    return {
        FIFA_CODE_ALIASES.get(team["id"], team["id"]): team["id"]
        for team in teams
    }


def build_snapshot(schedule_id: str, as_of: str) -> dict:
    api_url = RANKING_API_TEMPLATE.format(schedule_id=schedule_id)
    payload = _fetch_json(api_url)
    tournament_codes = _load_tournament_team_codes()

    rankings = []
    for item in payload.get("Results", []):
        fifa_code = item.get("IdCountry")
        if fifa_code not in tournament_codes:
            continue
        rankings.append({
            "id": tournament_codes[fifa_code],
            "fifa_code": fifa_code,
            "rank": int(item["Rank"]),
            "points": round(float(item["TotalPoints"]), 2),
        })

    rankings.sort(key=lambda item: item["rank"])
    missing = sorted(set(tournament_codes.values()) - {item["id"] for item in rankings})
    if len(rankings) != 48 or missing:
        raise ValueError(f"Expected 48 ranked tournament teams; missing={missing}")

    return {
        "source": "FIFA/Coca-Cola Men's World Ranking",
        "source_url": RANKING_PAGE_URL,
        "api_url": api_url,
        "schedule_id": schedule_id,
        "as_of": as_of,
        "retrieved_at": datetime.now(timezone.utc).date().isoformat(),
        "rankings": rankings,
    }


def write_snapshot(snapshot: dict, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f"{output.name}.", suffix=".tmp", dir=output.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            json.dump(snapshot, f, ensure_ascii=False, indent=2)
            f.write("\n")
        os.replace(temp_name, output)
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--schedule-id", help="FIFA ranking schedule ID; defaults to latest")
    parser.add_argument("--as-of", help="Ranking snapshot date (YYYY-MM-DD)")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    if args.schedule_id:
        if not args.as_of:
            parser.error("--as-of is required when --schedule-id is supplied")
        schedule_id, as_of = args.schedule_id, args.as_of
    else:
        schedule_id, as_of = _latest_schedule()

    snapshot = build_snapshot(schedule_id, as_of)
    write_snapshot(snapshot, args.output.resolve())
    print(f"Updated {len(snapshot['rankings'])} teams from {snapshot['source']} ({as_of})")


if __name__ == "__main__":
    main()
