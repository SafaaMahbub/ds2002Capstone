"""ACC Reality Check API.

Publishes results from acc.db (SQLite). This app only reads acc.db, which sits
next to this file. It never contacts ESPN or Bart Torvik.

Every value that comes from a request is passed to SQLite with a ? placeholder.
Column names cannot be placeholders, so /leaders checks `stat` against a fixed
dictionary of allowed names before it is used in the query.
"""

import datetime
import os
import sqlite3

from fastapi import FastAPI, HTTPException, Query

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "acc.db")

app = FastAPI(
    title="ACC Reality Check API",
    description=(
        "Which ACC men's basketball teams have earned their records? "
        "Results from our SQLite database of ESPN game data and Bart Torvik ratings."
    ),
)

# stat name from the URL -> column in player_games (never taken from the user)
LEADER_STATS = {
    "points": "points",
    "rebounds": "rebounds",
    "assists": "assists",
    "steals": "steals",
    "blocks": "blocks",
}

# Latest Torvik snapshot, used by every route that reports current ratings.
LATEST = "(SELECT MAX(snapshot_date) FROM ratings)"


def get_db():
    """Open acc.db read-only. A missing file is an error, not a new empty database."""
    if not os.path.exists(DB_PATH):
        raise HTTPException(status_code=503, detail="Database file acc.db was not found.")
    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def query(sql, params=()):
    conn = get_db()
    try:
        return [dict(r) for r in conn.execute(sql, params).fetchall()]
    except sqlite3.OperationalError as exc:  # e.g. "no such table"
        raise HTTPException(status_code=503, detail=f"Database error: {exc}")
    finally:
        conn.close()


def find_team(name, acc_only=False):
    """Look a team up by ESPN name or Torvik name, ignoring case. None if not found."""
    sql = (
        "SELECT team_id, espn_name, torvik_team, is_acc FROM teams "
        "WHERE (LOWER(espn_name) = LOWER(?) OR LOWER(torvik_team) = LOWER(?))"
    )
    if acc_only:
        sql += " AND is_acc = 1"
    rows = query(sql, (name.strip(), name.strip()))
    return rows[0] if rows else None


def team_label(win_pct, margin_rank, record_rank, opp_barthag, median_opp):
    """Short label comparing a team's record, its rating and its schedule."""
    schedule = "tough schedule" if opp_barthag >= median_opp else "soft schedule"
    gap = record_rank - margin_rank  # positive: record is ranked better than the rating
    if gap <= -4:
        view = "Record ahead of its rating"
    elif gap >= 4:
        view = "Rating ahead of its record"
    else:
        view = "Record matches rating"
    return f"{view}, {schedule}"


def team_summaries():
    """One row per ACC team: record, efficiency margin, average opponent Barthag, label."""
    rows = query(
        f"""
        WITH latest AS (
            SELECT * FROM ratings WHERE snapshot_date = {LATEST}
        ),
        record AS (
            SELECT tg.team_id,
                   COUNT(*) AS games,
                   SUM(tg.win) AS wins
            FROM team_games tg
            GROUP BY tg.team_id
        ),
        opp AS (
            SELECT tg.team_id,
                   AVG(o.barthag) AS avg_opp_barthag,
                   COUNT(*) - COUNT(o.barthag) AS unrated_opponents
            FROM team_games tg
            JOIN teams ot ON ot.team_id = tg.opponent_id
            LEFT JOIN latest o ON o.team = ot.torvik_team
            GROUP BY tg.team_id
        )
        SELECT t.espn_name AS team,
               rec.games,
               rec.wins,
               rec.games - rec.wins AS losses,
               ROUND(1.0 * rec.wins / rec.games, 3) AS win_pct,
               ROUND(l.efficiency_margin, 2) AS efficiency_margin,
               ROUND(l.barthag, 4) AS barthag,
               ROUND(opp.avg_opp_barthag, 4) AS avg_opp_barthag,
               opp.unrated_opponents
        FROM teams t
        JOIN record rec ON rec.team_id = t.team_id
        JOIN latest l ON l.team = t.torvik_team
        JOIN opp ON opp.team_id = t.team_id
        WHERE t.is_acc = 1
        ORDER BY t.espn_name
        """
    )
    if not rows:
        return rows
    by_margin = sorted(rows, key=lambda r: -r["efficiency_margin"])
    by_record = sorted(rows, key=lambda r: -r["win_pct"])
    opp_sorted = sorted(r["avg_opp_barthag"] for r in rows)
    median_opp = opp_sorted[len(opp_sorted) // 2]
    for r in rows:
        margin_rank = by_margin.index(r) + 1
        record_rank = by_record.index(r) + 1
        r["label"] = team_label(
            r["win_pct"], margin_rank, record_rank, r["avg_opp_barthag"], median_opp
        )
    return rows


@app.get("/")
def root():
    return {
        "project": "ACC Reality Check",
        "docs": "/docs",
        "routes": ["/teams", "/teams/{team}", "/games?date=YYYY-MM-DD",
                   "/matchup?a=...&b=...", "/leaders?stat=..."],
    }


@app.get("/teams")
def get_teams():
    """All 18 ACC teams with record, efficiency margin, average opponent Barthag and a label."""
    return team_summaries()


@app.get("/teams/{team}")
def get_team(team: str):
    """One team's summary and its last five games. Unknown team returns 404."""
    found = find_team(team, acc_only=True)
    if found is None:
        raise HTTPException(status_code=404, detail=f"Team '{team}' not found among the ACC teams.")
    summary = next(s for s in team_summaries() if s["team"] == found["espn_name"])
    last_five = query(
        """
        SELECT tg.game_date AS date,
               ot.espn_name AS opponent,
               tg.location,
               tg.pts_for,
               tg.pts_against,
               tg.margin,
               CASE WHEN tg.win = 1 THEN 'W' ELSE 'L' END AS result
        FROM team_games tg
        JOIN games g ON g.game_id = tg.game_id
        JOIN teams ot ON ot.team_id = tg.opponent_id
        WHERE tg.team_id = ?
        ORDER BY g.start_time_utc DESC, g.game_id DESC
        LIMIT 5
        """,
        (found["team_id"],),
    )
    return {"summary": summary, "last_five_games": last_five}


@app.get("/games")
def get_games(date: str = Query(..., description="Eastern game date, YYYY-MM-DD")):
    """Every game in the database on that Eastern date."""
    try:
        datetime.date.fromisoformat(date)
    except ValueError:
        raise HTTPException(status_code=400, detail="date must be written YYYY-MM-DD.")
    games = query(
        """
        SELECT g.game_id,
               g.game_date AS date,
               ht.espn_name AS home_team,
               g.home_score,
               at.espn_name AS away_team,
               g.away_score,
               g.neutral_site
        FROM games g
        JOIN teams ht ON ht.team_id = g.home_team_id
        JOIN teams at ON at.team_id = g.away_team_id
        WHERE g.game_date = ?
        ORDER BY g.start_time_utc, g.game_id
        """,
        (date,),
    )
    return {"date": date, "count": len(games), "games": games}


@app.get("/matchup")
def get_matchup(a: str, b: str):
    """Compare two teams' current ratings and name the favorite (higher Barthag)."""
    team_a, team_b = find_team(a), find_team(b)
    for name, found in ((a, team_a), (b, team_b)):
        if found is None:
            raise HTTPException(status_code=404, detail=f"Team '{name}' not found.")
    if team_a["team_id"] == team_b["team_id"]:
        raise HTTPException(status_code=400, detail="Choose two different teams.")

    def rating(found):
        rows = query(
            f"""
            SELECT snapshot_date, barthag, adjoe, adjde, efficiency_margin
            FROM ratings
            WHERE team = ? AND snapshot_date = {LATEST}
            """,
            (found["torvik_team"],),
        )
        if not rows:
            raise HTTPException(
                status_code=404,
                detail=f"No Torvik rating for '{found['espn_name']}'.",
            )
        return {"team": found["espn_name"], **rows[0]}

    ra, rb = rating(team_a), rating(team_b)
    favorite = ra if ra["barthag"] > rb["barthag"] else rb
    return {
        "snapshot_date": ra["snapshot_date"],
        "team_a": ra,
        "team_b": rb,
        "favorite": favorite["team"],
        "barthag_gap": round(abs(ra["barthag"] - rb["barthag"]), 4),
        "efficiency_margin_gap": round(abs(ra["efficiency_margin"] - rb["efficiency_margin"]), 2),
    }


@app.get("/leaders")
def get_leaders(
    stat: str = Query(None, description="points, rebounds, assists, steals or blocks"),
    limit: int = Query(10, ge=1, le=50),
    min_games: int = Query(3, ge=1, description="Only players with at least this many games"),
):
    """ACC players ranked by points, rebounds, assists, steals or blocks per game."""
    if stat not in LEADER_STATS:
        raise HTTPException(
            status_code=400,
            detail=f"stat must be one of: {', '.join(LEADER_STATS)}.",
        )
    column = LEADER_STATS[stat]  # safe: chosen from our own dictionary
    rows = query(
        f"""
        SELECT p.player_name AS player,
               t.espn_name AS team,
               COUNT(*) AS games,
               ROUND(1.0 * SUM(p.{column}) / COUNT(*), 2) AS per_game
        FROM player_games p
        JOIN teams t ON t.team_id = p.team_id
        WHERE t.is_acc = 1
        GROUP BY p.team_id, p.player_id, p.player_name
        HAVING COUNT(*) >= ?
        ORDER BY per_game DESC, games DESC, player
        LIMIT ?
        """,
        (min_games, limit),
    )
    for i, r in enumerate(rows, start=1):
        r["rank"] = i
    return {"stat": stat, "min_games": min_games, "leaders": rows}
