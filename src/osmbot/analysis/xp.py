"""The manager's XP for the window (owner, 2026-12-09): the level shield and bar on the top bar, its hover (the last
7 days) and Ver → Experiência (chart, matches, averages, seasons). Pure: the lines come from ``logs/*/xp``
(``game/xplog.read_lines``) and the seasons from ``logs/*/xp/epocas.json`` (``game/xplog.read_seasons``)."""
from __future__ import annotations

from datetime import datetime

DAY = 86400
RECENT_DAYS = 7  # the hover: every change of the last 7 days (owner, 2026-12-09)


def tier(rating: int | None, tiers: list[dict] | None) -> dict | None:
    """The level the rating is in: its number, range, how far into it (0–1) and how much is left to the next one."""
    if rating is None:
        return None
    for row in sorted(tiers or [], key=lambda t: t.get("startRange", 0)):
        start, end = row.get("startRange", 0), row.get("endRange", 0)
        if start <= rating <= end:
            top = row is max(tiers, key=lambda t: t.get("startRange", 0))
            return {"level": row.get("level"), "start": start, "end": end, "top": top,
                    "fraction": max(0.0, min(1.0, (rating - start) / (end - start))) if end > start else 1.0,
                    "left": end + 1 - rating}
    return None


def change(line: dict) -> int | None:
    """What one match moved the rating: the sum of its bonuses (always equal to the change in that league when read
    one round later: 275 of 275 lines, 2026-12-09); without bonuses, the change in the league."""
    bonus = line.get("bonus") or []
    if bonus:
        return sum(b.get("valor") or 0 for b in bonus)
    return line.get("liga_variacao")


SEASON_BONUSES = ("fim de época (liga)", "fim de época (taça)")


def match_change(line: dict) -> int | None:
    """What the match itself was worth: its bonuses without the end of season's (which come in the last round and
    are worth thousands); without bonuses, the change in the league."""
    bonus = [b for b in line.get("bonus") or [] if b.get("tipo") not in SEASON_BONUSES]
    if bonus:
        return sum(b.get("valor") or 0 for b in bonus)
    return None if line.get("bonus") else line.get("liga_variacao")


def rival(line: dict) -> str:
    return "humano" if line.get("adversario_humano") else "CPU"


def recent(lines: list[dict], now: float, days: int = RECENT_DAYS) -> tuple[list[dict], int]:
    """The matches of the last ``days`` days, newest first, and their sum."""
    kept = [line for line in lines if line.get("t", 0) >= now - days * DAY and change(line) is not None]
    kept.sort(key=lambda line: line.get("t", 0), reverse=True)
    return kept, sum(change(line) for line in kept)


def n(value: int | None) -> str:
    return "—" if value is None else f"{value:,}".replace(",", " ")


def signed(value: int | None) -> str:
    return "" if value is None else ("+" if value > 0 else "") + n(value)


def bonus_text(line: dict) -> str:
    return " · ".join(f"{b.get('tipo')} {signed(b.get('valor'))}" for b in line.get("bonus") or [])


def table_rows(lines: list[dict]) -> list[dict]:
    """Every match, newest first, as the window's table shows it."""
    rows = []
    for line in sorted(lines, key=lambda line: line.get("t", 0), reverse=True):
        human = line.get("adversario_humano")
        rows.append({"data": f"{datetime.fromtimestamp(line.get('t', 0)):%d/%m/%Y %H:%M}",
                     "clube": line.get("clube") or "?", "comp": line.get("tipo") or "", "jornada": line.get("semana"),
                     "adversario": line.get("adversario") or "?", "golos": line.get("golos") or "",
                     "resultado": line.get("resultado") or "",
                     "rival": f"humano {n(line.get('rating_adversario'))}" if human else "CPU",
                     "variacao": change(line), "bonus": bonus_text(line), "total": line.get("rating")})
    return rows


def points(lines: list[dict]) -> list[tuple[float, int]]:
    """The account's rating after each read, oldest first (one point per read: the matches of one round share it)."""
    seen: dict[float, int] = {}
    for line in lines:
        if line.get("rating") is not None:
            seen[line.get("t", 0)] = line["rating"]
    return sorted(seen.items())


RESULTS = {"V": "Vitória", "E": "Empate", "D": "Derrota"}


def averages(lines: list[dict]) -> list[dict]:
    """How much each result is worth, against a manager and against the CPU: average, lowest, highest, matches (the
    match only: ``match_change``)."""
    groups: dict[tuple[str, str], list[int]] = {}
    for line in lines:
        value = match_change(line)
        if value is not None and line.get("resultado") in RESULTS:
            groups.setdefault((line["resultado"], rival(line)), []).append(value)
    order = {"V": 0, "E": 1, "D": 2}
    return [{"resultado": RESULTS[res], "rival": who, "media": round(sum(v) / len(v)), "min": min(v), "max": max(v),
             "jogos": len(v), "positivo": sum(v) >= 0}
            for (res, who), v in sorted(groups.items(), key=lambda item: (order[item[0][0]], item[0][1]))]


def season_rows(seasons: list[dict], lines: list[dict] | None = None, rating: int | None = None,
                running: list[dict] | None = None) -> list[dict]:
    """Every season, newest first. ``pontos`` = what it gave, net (the game's ``skillRating`` of the season: losses
    taken off, end-of-season bonus in; equal to the matches logged, 2026-12-09). ``conta`` = the account's real
    rating at the season's end, from the first XP line read after it (only from 2026-10-17, when the log began).

    ``total`` = the account after it. The seasons alone add up to more than the account has (DISCOVERY.md,
    2026-12-09: −13 273 lost between 05/2025 and 10/2026 with no season in the history, cause unknown), so with the
    account's ``rating`` and the leagues still ``running`` (their balance) two rows close the sum: "a decorrer" on
    top and "fora do histórico" (the rest) just before the first season that ended after the XP log began (or on
    top, without a log). Then the newest total is the account's rating."""
    lines = sorted((line for line in lines or [] if line.get("rating") is not None), key=lambda line: line.get("t", 0))
    ordered = sorted(seasons, key=lambda s: s.get("t") or 0)
    rows: list[dict] = []
    for season in ordered:
        end = season.get("t") or 0
        after = next((line["rating"] for line in lines if line.get("t", 0) >= end), None) if lines and lines[0]["t"] <= end + DAY else None
        rows.append({"data": f"{datetime.fromtimestamp(end):%d/%m/%Y}", "clube": season.get("clube") or "?",
                     "liga": season.get("liga") or "?", "posicao": season.get("posicao"), "objetivo": season.get("objetivo"),
                     "cumpriu": (season.get("posicao") or 99) <= (season.get("objetivo") or 0),
                     "taca": season.get("taca") or "", "taca_ganha": bool(season.get("taca_ganha")),
                     "pontos": season.get("pontos"), "conta": after, "extra": False, "t": end})
    if rating is not None:
        balance = sum(r.get("saldo") or 0 for r in running or [])
        missing = rating - sum(r["pontos"] or 0 for r in rows) - balance
        if missing:
            start = lines[0]["t"] if lines else None
            at = next((i for i, r in enumerate(rows) if start is not None and r["t"] >= start), len(rows))
            since = rows[at - 1]["data"][3:] if at else "?"
            until = f"{datetime.fromtimestamp(start):%m/%Y}" if start else "hoje"
            rows.insert(at, {"data": "", "clube": "Fora do histórico", "liga": f"entre {since} e {until} (causa desconhecida)",
                             "posicao": None, "objetivo": None, "cumpriu": True, "taca": "", "taca_ganha": False,
                             "pontos": missing, "conta": None, "extra": True, "t": 0})
        if running:
            names = ", ".join(r.get("clube") or "?" for r in running)
            rows.append({"data": "", "clube": "Ligas a decorrer", "liga": names, "posicao": None, "objetivo": None,
                         "cumpriu": True, "taca": "", "taca_ganha": False, "pontos": balance, "conta": None, "extra": True, "t": 0})
    total = 0
    for row in rows:
        total += row["pontos"] or 0
        row["total"] = total if rating is not None else None
    return rows[::-1]
