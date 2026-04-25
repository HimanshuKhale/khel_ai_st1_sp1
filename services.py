from collections import defaultdict
from typing import Dict, Any, List, Optional

from schemas import InningsPayload, BattingFormPayload, BallEvent


def format_overs(legal_balls: int) -> str:
    overs = legal_balls // 6
    balls = legal_balls % 6
    return f"{overs}.{balls}"


def calculate_run_rate(total_runs: int, legal_balls: int) -> float:
    if legal_balls == 0:
        return 0.0
    overs = legal_balls / 6
    return round(total_runs / overs, 2)


def calculate_strike_rate(runs: int, balls: int) -> float:
    if balls == 0:
        return 0.0
    return round((runs / balls) * 100, 2)


def ball_label(ball: BallEvent) -> str:
    if ball.wicket_fell:
        return "W"

    if ball.extra_type:
        extra = ball.extra_type.lower()
        if extra in ["wide", "wides"]:
            return f"{ball.extras}wd"
        if extra in ["no_ball", "no ball", "noball"]:
            return f"{ball.runs_off_bat + ball.extras}nb"
        if extra in ["bye", "byes"]:
            return f"{ball.extras}b"
        if extra in ["leg_bye", "leg bye", "legbyes", "lb"]:
            return f"{ball.extras}lb"

    return str(ball.runs_off_bat)


def get_recent_balls(balls: List[BallEvent], limit: int = 12) -> List[Dict[str, Any]]:
    recent = balls[-limit:]

    return [
        {
            "over_ball": f"{ball.over_number}.{ball.ball_number}",
            "striker": ball.striker.name,
            "bowler": ball.bowler.name if ball.bowler else None,
            "runs": ball.runs_off_bat + ball.extras,
            "wicket": ball.wicket_fell,
            "label": ball_label(ball),
        }
        for ball in recent
    ]


def build_batter_scorecard(payload: InningsPayload) -> List[Dict[str, Any]]:
    batters = defaultdict(
        lambda: {
            "player_id": None,
            "name": "Unknown",
            "runs": 0,
            "balls": 0,
            "fours": 0,
            "sixes": 0,
            "strike_rate": 0.0,
        }
    )

    for ball in payload.balls:
        batter_id = ball.striker.id
        key = batter_id if batter_id is not None else ball.striker.name

        batters[key]["player_id"] = batter_id
        batters[key]["name"] = ball.striker.name
        batters[key]["runs"] += ball.runs_off_bat

        if ball.is_legal_delivery:
            batters[key]["balls"] += 1

        if ball.runs_off_bat == 4:
            batters[key]["fours"] += 1

        if ball.runs_off_bat == 6:
            batters[key]["sixes"] += 1

    scorecard = []

    for batter in batters.values():
        batter["strike_rate"] = calculate_strike_rate(
            batter["runs"],
            batter["balls"],
        )
        scorecard.append(batter)

    scorecard.sort(
        key=lambda x: (
            x["runs"],
            x["strike_rate"],
            x["fours"] + x["sixes"],
        ),
        reverse=True,
    )

    return scorecard


def get_top_batter(payload: InningsPayload) -> Optional[Dict[str, Any]]:
    scorecard = build_batter_scorecard(payload)

    if not scorecard:
        return {
            "message": "No batting data available",
            "top_batter": None,
        }

    return scorecard[0]


def build_innings_summary(payload: InningsPayload) -> Dict[str, Any]:
    total_runs = sum(ball.runs_off_bat + ball.extras for ball in payload.balls)
    wickets = sum(1 for ball in payload.balls if ball.wicket_fell)
    legal_balls = sum(1 for ball in payload.balls if ball.is_legal_delivery)

    batters = build_batter_scorecard(payload)
    top_batter = batters[0] if batters else None

    return {
        "match": payload.match.title,
        "innings_id": payload.innings.id,
        "innings_number": payload.innings.innings_number,
        "batting_team": payload.innings.batting_team,
        "bowling_team": payload.innings.bowling_team,
        "total_runs": total_runs,
        "wickets": wickets,
        "legal_balls": legal_balls,
        "overs": format_overs(legal_balls),
        "run_rate": calculate_run_rate(total_runs, legal_balls),
        "batters": batters,
        "top_batter": top_batter,
        "recent_balls": get_recent_balls(payload.balls),
    }


def build_match_scoreboard(payload: InningsPayload) -> Dict[str, Any]:
    summary = build_innings_summary(payload)

    return {
        "match": payload.match.title,
        "venue": payload.match.venue,
        "innings_number": payload.innings.innings_number,
        "batting_team": payload.innings.batting_team,
        "bowling_team": payload.innings.bowling_team,
        "score": f"{summary['total_runs']}/{summary['wickets']}",
        "overs": summary["overs"],
        "run_rate": summary["run_rate"],
        "top_batter": summary["top_batter"],
        "recent_balls": summary["recent_balls"],
    }


def build_batting_form(payload: BattingFormPayload) -> Dict[str, Any]:
    total_runs = 0
    total_balls = 0
    total_boundaries = 0
    innings_count = 0
    player_name = "Unknown"

    for innings_payload in payload.innings_payloads:
        scorecard = build_batter_scorecard(innings_payload)

        for batter in scorecard:
            if batter["player_id"] == payload.player_id:
                innings_count += 1
                player_name = batter["name"]
                total_runs += batter["runs"]
                total_balls += batter["balls"]
                total_boundaries += batter["fours"] + batter["sixes"]

    return {
        "player_id": payload.player_id,
        "player": player_name,
        "innings_count": innings_count,
        "runs": total_runs,
        "balls": total_balls,
        "strike_rate": calculate_strike_rate(total_runs, total_balls),
        "boundaries": total_boundaries,
    }