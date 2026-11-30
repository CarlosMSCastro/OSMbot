"""The extra facts of the club card (D-026), read from the game (GET only).

Next match, cup, squad value, transfer list and sales, the pre-match checklist, injured and suspended players.
Slow-changing reads are kept for a while: the fixtures and cup rounds for 10 minutes, the squad values of the
whole league (one read per club) for an hour (the own club's always from its fresh squad). Ver → Atualizar
forgets them all (``forget``).
"""
from __future__ import annotations

import time

from osmbot.board.info import (cup_phase, eleven_seen, formation_slots, formation_title, league_round, likely_eleven, league_summary, next_match, next_matches,
                               opponent_rating, season_fixtures, squad_value, team_rating, value_table)
from osmbot.game import market as market_watch, sales
from osmbot.game.transfers import saved_transfers
from osmbot.game.specialists import captain_note, check
from osmbot.theory.lineup import age_warnings, bench_notes, centre_notes, formation_name, listed_starters, bench_warnings, empty_places, places, position_warnings, tactic_check, tactic_notes, tactic_warnings
from osmbot.medical.policy import open_cases
from osmbot.prematch.policy import friendlies_played
from osmbot.theory.fitness import important_match, rest_warnings, spare_for
from osmbot.theory.tactics import COUNTER, HOME_PCT, match_strength, pitch_pct

API_V11 = "https://web-api.onlinesoccermanager.com/api/v1.1"  # the analyst's report is v1.1 only
GUESS_FORMATION = 433  # [S] another club's eleven is unknown before the analysis: his best 4-3-3 (THEORY.md 1, 16)

FIXTURES_FOR = 10 * 60.0
SPECIALISTS_STEP = 4  # matchpreparation step "Select specialists"
RULE = "fora da regra"  # a step the game ticks but the owner's rule does not
HIDDEN = "treino secreto"  # the analysis the game does not allow: the opponent is on a secret training
VALUES_FOR = 3600.0
BENCH_STEP, ELEVEN_STEP, POSITIONS_STEP = 1, 0, 2
TACTIC_STEP = "tactic"  # not a step of the game: the owner's rule for the tactics (D-073)
CHECKLIST = [(7, "Amigável"), (5, "Análise"), (0, "Onze"), (TACTIC_STEP, "Tática"), (2, "Posições"), (3, "Em forma"), (1, "Banco"),
             (4, "Especialistas"), (6, "4 treinos")]  # matchpreparation step types, in the card's order
BOOSTS = [(8, "secret", "Treino secreto"), (9, "camp", "Estágio")]  # matchpreparation steps bought with boss coins: shown under the checklist
ANALYSIS_STEP = 5
WINNERS_CUP = 3  # the league's ``mode`` in the Winners Cup (``LeagueMode.WinnersLeague``, DISCOVERY.md)
FRIENDLY_STEP = 7
_cache: dict[tuple, tuple[float, object]] = {}


def _cached(key: tuple, seconds: float, read):
    hit = _cache.get(key)
    if hit and time.time() - hit[0] < seconds:
        return hit[1]
    value = read()
    _cache[key] = (time.time(), value)
    return value


def forget() -> None:
    """Drop the kept reads, so the next board read asks the game again (Ver → Atualizar)."""
    _cache.clear()


def forget_fixtures(league: str) -> None:
    """Read the league's fixtures again next time (the bot just played a friendly)."""
    _cache.pop(("matches", league), None)


def _list(client, path: str) -> list:
    status, body = client.get(path)  # several of these answer 404 when the list is empty
    return body if status == 200 and isinstance(body, list) else []


def _values(client, league: str, teams: list[dict]) -> dict[int, tuple[int, int]]:
    from osmbot.game.dashboard import get_many

    answers = get_many(client, [f"{league}/teams/{t['id']}/players" for t in teams])
    values = {}
    for t, (status, players) in zip(teams, answers):
        players = players if status == 200 and isinstance(players, list) else []
        values[t["id"]] = (sum(p.get("value") or 0 for p in players), len(players))
    return values


def _as_list(answer: tuple[int, object]) -> list:
    status, body = answer
    return body if status == 200 and isinstance(body, list) else []


def _timer(case: dict) -> dict | None:
    timer = case.get("countdownTimer")
    return timer if timer and not timer.get("isClaimed") else None


def _people(players: list[dict], cases: list[dict], minutes: int) -> list[dict]:
    """[{name, games, until, ready, length}]: ``until`` = when the doctor/lawyer case ends, ``ready`` = ended, to
    collect, ``length`` = how long the case lasts in all (the game gives only its end; ``minutes`` = the timer now)."""
    from osmbot.game.dashboard import CASE_NORMAL, session_length

    by_player = {c["playerId"]: _timer(c) for c in open_cases(cases)}
    now = time.time()
    result = []
    for p in players:
        timer = by_player.get(p["id"])
        end = timer["finishedTimestamp"] if timer else None
        length = session_length(("case", timer.get("id") or p["id"]), end - now, minutes * 60, CASE_NORMAL) \
            if end and end > now else None
        result.append({"name": p["name"], "games": p.get("unavailable") or 0, "until": end,
                       "ready": bool(end and end <= now), "length": length})
    return result


def _settings(client, league_id: int) -> list[dict]:
    """The league's game settings, kept for a while (an event changes them: DISCOVERY.md §6b)."""
    return _cached(("gamesettings", league_id), FIXTURES_FOR, lambda: _list(client, f"leagues/{league_id}/gamesettings"))


def max_listed(client, league_id: int) -> int:
    """The game's limit of players on the transfer list (4 normally, 6 in events), kept for a while."""
    from osmbot.game.slots import MAX_SLOTS_SETTING

    return next((g["value"] for g in _settings(client, league_id) if g["name"] == MAX_SLOTS_SETTING), 4)


def timer_minutes(client, league_id: int, name: str) -> int:
    """How long the game's timer ``name`` lasts now in this league, in minutes (the doctor: 480 normally, 180 in the
    Super Staff), kept for a while."""
    from osmbot.events.calendar import NORMAL

    return next((g["value"] for g in _settings(client, league_id) if g["name"] == name and g.get("value")), NORMAL[name])


def league_sells_at_max(client, league_id: int) -> bool:
    """Whether a club of this league sold at the maximum lately (the league's transfers, kept for a while): without
    it, the resale profit of a "SALE" is uncertain (THEORY.md 7.7)."""
    from osmbot.transfers.engine import sells_at_max

    transfers = _cached(("transfers", league_id), FIXTURES_FOR, lambda: _list(client, f"leagues/{league_id}/transfers"))
    return sells_at_max(transfers, time.time())


def session_minutes(client, league_id: int) -> tuple[int, int]:
    """How long a training and a universal trainer's session last now in this league, in minutes (480 and 360
    normally, 120 and 90 in the Super Staff)."""
    return timer_minutes(client, league_id, "TrainingSession"), timer_minutes(client, league_id, "TrainingUniversalSession")


def _boost(client, path: str, key: tuple) -> int:
    """A manager's match boost from the daily logins (the game's "+3 %"), kept for a while; 0 when unreadable."""
    def read():
        status, answer = client.get(path)
        return (answer.get("matchBoost") or 0) if status == 200 and isinstance(answer, dict) else 0
    return _cached(key, FIXTURES_FOR, read)


def secret_training(step: dict | None) -> bool:
    """Whether the analysis step is off because the opponent is on a secret training ("The opponent is on a secret
    training", DISCOVERY.md, 2026-10-29). The game also turns it off with no match this round ("You don't have a match
    scheduled this matchday.", e.g. a pre-season day): that is not a secret training (Real Betis, 2026-11-09)."""
    if not step or step.get("enabled", True):
        return False
    return "secret" in (step.get("disabledText") or "").lower()


def hidden_boost(settings: dict) -> float:
    """What an opponent on a secret training is taken to have (owner, 2026-11-02, THEORY.md 1): the secret training and
    the camp, which cannot be seen. [S] the camp is a guess: better than thinking ourselves 33 % stronger when 9 % weaker."""
    return (settings.get("SecretBoostPercentage") or 0) + (settings.get("CampBoostPercentage") or 0)


def _match_strengths(client, team: dict, league: str, teams: list[dict], week: int, upcoming: dict | None,
                     strength: float | None, done: dict, hidden: bool = False, lamp: bool = False) -> tuple[float | None, float | None]:
    """Both sides' strength for the formation rule (THEORY.md section 1): team rating, match boosts (own daily logins,
    camp and secret training when marked; the opponent's daily logins once analysed and only with a human manager,
    as the site shows them, or ``hidden_boost`` when he is on a secret training) and the home advantage (not on neutral
    ground). His camp in his last match against us is not assumed: a camp is circumstantial (owner, 2026-11-26, D-123).
    With the lamp lit (D-103) our camp and secret training count already: the bot books them 10 min before."""
    from osmbot.theory.tactics import match_strength

    if not strength or not upcoming or not upcoming.get("strength"):
        return strength, None
    settings = {g["name"]: g["value"] for g in _settings(client, team["leagueId"])}
    own = _boost(client, "user/dailylogin", ("matchboost", "me"))
    own += sum(settings.get(name) or 0 for kind, name in ((9, "CampBoostPercentage"), (8, "SecretBoostPercentage"))
               if done.get(kind) or lamp)
    rival = upcoming["opponent_id"]
    user = next((t.get("userId") for t in teams if t["id"] == rival), None)
    theirs = _boost(client, f"user/dailylogin/{user}/matchboost", ("matchboost", user, week)) \
        if user and done.get(ANALYSIS_STEP) else 0
    if hidden:
        theirs += hidden_boost(settings)
    home, base = not upcoming.get("neutral"), f"{league}/teams/{team['id']}"
    return (match_strength(strength, boost_pct=own, home=home and upcoming.get("side") == "H", home_pct=own_pitch(client, base)),
            match_strength(upcoming["strength"], boost_pct=theirs, home=home and upcoming.get("side") == "A",
                           home_pct=rival_pitch(client, base, rival)))


def _late_offer(client, team: dict, base: str, week: int, matches: list[dict], upcoming: dict | None,
                blocked: bool) -> dict | None:
    """The lamp "Estágio + secreto a 10 min" of the pre-match (D-103): the price now, whether it can be lit, whether
    it is. None without a next match this round (the game does not let them be booked) or when the read fails."""
    from osmbot import settings
    from osmbot.game import camp
    from osmbot.prematch import camp as rules

    try:
        item = camp.read_offer(client, team, base, week, matches)
        light = camp.lamp(settings.club_key(team))
    except OSError:
        raise
    except Exception:
        return None
    on = bool(light) and light.get("semana") == week
    return {"on": on, "accepted": (light or {}).get("total") if on else None, "offer": item,
            "why_not": "Sem jogo nesta jornada" if blocked or not upcoming else rules.why_not(item),
            "opponent": (upcoming or {}).get("opponent")}


def plays_counter(client, base: str, rival: int) -> bool:
    """The analyst's report shows him in counter-attack (D-079); False with no report on him."""
    return any(r.get("overallMatchTactics") == COUNTER for r in _reports_on(client, base, rival))


def uses_camp(client, base: str, rival: int) -> bool:
    """The analyst's report shows his training camp (owner, 2026-11-02); False with no report on him."""
    return any(r.get("isUsingTrainingCamp") for r in _reports_on(client, base, rival))


def own_pitch(client, base: str) -> float:
    """The home advantage of the own stadium's pitch (owner, 2026-11-03)."""
    def read():
        status, stadium = client.get(f"{base}/stadium")
        parts = stadium.get("stadiumParts") if status == 200 and isinstance(stadium, dict) else None
        return next((p.get("level") for p in parts or [] if p.get("stadiumPartType") == 1), None)
    return pitch_pct(_cached(("pitch", base), VALUES_FOR, read))


def rival_pitch(client, base: str, rival: int) -> float:
    """His pitch's home advantage, from the analyst's report (``stadiumPitchBonus``, owner 2026-11-03): this round's,
    or the last one kept in ``logs/*/analista`` or with a match; unknown: the average ``HOME_PCT``."""
    def read():
        bonus = next((r.get("stadiumPitchBonus") for r in _reports_on(client, base, rival)
                      if isinstance(r.get("stadiumPitchBonus"), (int, float))), None)
        return bonus if bonus is not None else logged_pitch(base.rsplit("/teams/", 1)[0].rsplit("/", 1)[-1], rival)
    bonus = _cached(("rival_pitch", base, rival), VALUES_FOR, read)
    return float(bonus) if bonus is not None else HOME_PCT


def logged_reports(league: str, rival: int) -> list[dict]:
    """The analyst's reports on ``rival`` kept in the repo's logs (any PC), newest first, one per round."""
    import json
    from osmbot import logs

    repo = logs.repo_folder()
    if repo is None:
        return []
    found = {}
    for path in list((repo / "logs").glob("*/analista/*.jsonl")) + list((repo / "logs").glob("*/jogos/*.jsonl")):
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except OSError:
            continue
        for line in lines:
            if f'"teamId":{rival},' not in line.replace(" ", ""):
                continue
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            reports = [entry["relatorio"]] if "relatorio" in entry else entry.get("analise") or []
            for report in reports if isinstance(reports, list) else [reports]:
                if isinstance(report, dict) and report.get("teamId") == rival and str(report.get("leagueId")) == league:
                    week, t = report.get("weekNr"), entry.get("t", 0)
                    if week not in found or t >= found[week][0]:
                        found[week] = (t, report)
    return [report for _, report in sorted(found.values(), key=lambda pair: -pair[0])]


def his_style(client, base: str, rival: int) -> tuple[int, str] | None:
    """His style of play for the 4-3-3's (D-092): this round's report, or the most frequent of his last reports kept
    in the logs (owner, 2026-11-04: "usar os últimos relatórios"); with where it came from. None without a report."""
    from osmbot.theory.tactics import REPORTS_LOOKED, his_plan

    now = next((r["overallMatchTactics"] for r in _reports_on(client, base, rival)
                if isinstance(r.get("overallMatchTactics"), int)), None)
    if now is not None:
        return now, "relatório desta jornada"
    league = base.rsplit("/teams/", 1)[0].rsplit("/", 1)[-1]
    plans = [r["overallMatchTactics"] for r in logged_reports(league, rival) if isinstance(r.get("overallMatchTactics"), int)]
    plan = his_plan(plans)
    if plan is None:
        return None
    count = min(len(plans), REPORTS_LOOKED)
    return plan, "último relatório" if count == 1 else f"últimos {count} relatórios"


def logged_against(league: str | int, me: int, rival: int) -> dict | None:
    """His last official match against us in the repo's match records (any PC; D-100, ``tactics.against_us``)."""
    import json
    from osmbot import logs
    from osmbot.theory.tactics import against_us

    repo = logs.repo_folder()
    if repo is None:
        return None
    records = []
    for path in (repo / "logs").glob("*/jogos/*.jsonl"):
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except OSError:
            continue
        for line in lines:
            if f'"{league}_' in line:
                try:
                    records.append(json.loads(line))
                except ValueError:
                    continue
    return against_us(records, league, me, rival)


def vs_us_note(vs_us: dict | None) -> str | None:
    """Where the rule took what he plays from (D-100): "Contra nós jogou 5-2-3 com estágio (liga, semana 24)"."""
    if not vs_us:
        return None
    shape = formation_name({"formation": vs_us["formation"], "formationDetail": vs_us.get("detail")})
    camp = " com estágio" if vs_us.get("camp") else ""
    return f"Contra nós jogou {shape}{camp} ({vs_us.get('type')}, semana {vs_us.get('week')})"


def logged_pitch(league: str, rival: int) -> float | None:
    """The last pitch bonus of ``rival`` in the analyst's reports kept in the repo's logs (any PC); None without."""
    import json
    from osmbot import logs

    repo = logs.repo_folder()
    if repo is None:
        return None
    found = (0, None)
    for path in list((repo / "logs").glob("*/analista/*.jsonl")) + list((repo / "logs").glob("*/jogos/*.jsonl")):
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except OSError:
            continue
        for line in lines:
            if f'"teamId":{rival},' not in line.replace(" ", ""):
                continue
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            reports = [entry["relatorio"]] if "relatorio" in entry else entry.get("analise") or []
            for report in reports:
                if (isinstance(report, dict) and report.get("teamId") == rival and str(report.get("leagueId")) == league
                        and isinstance(report.get("stadiumPitchBonus"), (int, float)) and entry.get("t", 0) >= found[0]):
                    found = (entry.get("t", 0), report["stadiumPitchBonus"])
    return found[1]


def _reports_on(client, base: str, rival: int) -> list[dict]:
    status, reports = client.get(f"{API_V11}/{base}/spyresults")
    if status != 200 or not isinstance(reports, list):
        return []
    return [r for r in reports if isinstance(r, dict) and r.get("teamId") == rival]


def club_extra(client, team: dict, base: str, players: list[dict], slot, market: list[dict]) -> dict:
    from osmbot.game.dashboard import get_many

    league = base.rsplit("/teams/", 1)[0]
    got = get_many(client, [league, f"{league}/teams", f"{base}/matchpreparation",
                            f"{base}/spyinstructions", f"{base}/players/injured", f"{base}/doctortreatments",
                            f"{base}/specialists", f"{base}/teamtactics"])
    week = got[0][1]["weekNr"]
    teams = _as_list(got[1])
    matches = _cached(("matches", league), FIXTURES_FOR, lambda: _list(client, f"{league}/matches/filter"))
    rounds = _cached(("rounds", league), FIXTURES_FOR, lambda: _list(client, f"{league}/cuprounds"))
    values = _cached(("values", league), VALUES_FOR, lambda: _values(client, league, teams))
    values = {**values, team["id"]: (sum(p.get("value") or 0 for p in players), len(players))}  # own squad: fresh

    squad = {p["id"] for p in players}
    values_now = {p["id"]: p.get("value") or 0 for p in players}
    listed = {item["player"]["id"]: {"name": item["player"].get("name", "?"), "price": item.get("price") or 0,
                                     "value": values_now[item["player"]["id"]], "since": item.get("timeStampForSale")}
              for item in market if item["player"]["id"] in squad}
    sold = sales.update(f"{league}/{team['id']}", listed, squad, team.get("name", "?"),
                        transfers=lambda: _list(client, f"{league}/transfers") + saved_transfers(team["leagueId"]),
                        team_id=team["id"])
    owner = next((t.get("userId") for t in teams if t["id"] == team["id"]), None)
    try:  # the engine records (D-034): never in the way of the card
        market_watch.watch(client, got[0][1]["id"], got[0][1].get("name", ""), market, owner)
    except OSError:
        raise
    except Exception:
        pass
    free = max(0, slot.maximum - slot.listed) if slot else 0
    sold = sold if free else []  # the green arrows go once the slots are full again (owner, 2026-10-13)

    status, prep = got[2]
    prep = prep if status == 200 and isinstance(prep, dict) else {}
    done = {s["type"]: s.get("progressAmount", 0) >= s.get("completionAmount", 1) for s in prep.get("steps") or []}
    status, tactic = got[7]
    tactic = tactic if status == 200 and isinstance(tactic, dict) else None
    strength = team_rating(players, (tactic or {}).get("formation"))
    upcoming = next_match(matches, teams, team["id"], week)
    if upcoming:  # the opponent's strength in a circle, its squad value on hover (owner, 2026-10-13); before the
        rival = upcoming["opponent_id"]  # analysis an estimate, read again as soon as it is done (owner, 2026-10-25)
        upcoming["value"] = squad_value(values, rival)

        def rival_strength() -> tuple[int | None, bool, int | None, bool, bool, dict | None]:
            squad_of = [{**p, "name": p.get("name") or p.get("fullName", "?")} for p in _list(client, f"{league}/teams/{rival}/players")]
            seen = eleven_seen(squad_of)  # his forwards, once the analysis shows his eleven (THEORY.md 2)
            forwards = sum(1 for p in squad_of if 1 <= (p.get("lineup") or 0) <= 11 and p.get("position") == 1) if seen else None
            strength = opponent_rating(squad_of, GUESS_FORMATION)
            if seen:  # his real eleven, on hover of the circle (owner, 2026-11-03)
                report = next(iter(_reports_on(client, base, rival)), {})  # his formation, for the places on the pitch
                eleven = {"players": [p for p in squad_of if 1 <= (p.get("lineup") or 0) <= 11], "estimate": False,
                          "formation": report.get("formation"),  # his, for the midfield (THEORY.md 2)
                          "slots": formation_slots(report.get("formation"), report.get("formationDetail")),
                          "shape": formation_title(report.get("formation"), report.get("formationDetail"))}
            else:  # before the analysis: his likely eleven, and the circle is its average (owner, 2026-11-03: "tem que
                likely = likely_eleven(squad_of, _list(client, f"{league}/teams/{rival}/playergrades/"), matches, rival,
                                       human=upcoming["human"])  # the computer does not rest players for us
                eleven = ({**likely, "estimate": True, "shape": formation_title(likely["formation"], likely["detail"])}
                          if likely else None)  # bater certo os 2"); none: the 4-3-3 guess
                strength = round(likely["average"]) if likely else strength
            return (strength, not seen, forwards, bool(seen) and plays_counter(client, base, rival),
                    bool(seen) and uses_camp(client, base, rival), eleven)

        (upcoming["strength"], upcoming["estimate"], upcoming["forwards"], upcoming["counter"], upcoming["camp"],
         upcoming["eleven"]) = _cached(("strength", league, rival, week, bool(done.get(ANALYSIS_STEP))), FIXTURES_FOR,
                                       rival_strength)
    by_type = {s["type"]: s for s in prep.get("steps") or []}
    rival = (upcoming or {}).get("opponent_id")
    analyst = None  # only the analyst sent to the next opponent: one going round the league is not his analysis
    for entry in _as_list(got[3]):
        timer = _timer(entry)
        if entry.get("weekNr") == week and timer and entry.get("instructionTeamId") in (None, rival):
            analyst = timer["finishedTimestamp"]
    hidden = secret_training(by_type.get(ANALYSIS_STEP))  # the opponent's secret training (2026-10-29)
    steps = [(name, done.get(kind, False), (HIDDEN if hidden else analyst) if kind == ANALYSIS_STEP and not done.get(kind) else None)
             for kind, name in CHECKLIST]
    friendlies = friendlies_played(matches, team["id"], week)  # owner, 2026-10-11: "Amigáveis (1)" … "(4)", green from the 1st
    steps = [(f"Amigáveis ({friendlies})", friendlies >= 1, None) if kind == FRIENDLY_STEP else step
             for (kind, _), step in zip(CHECKLIST, steps)]
    referees = _cached(("referees", league), FIXTURES_FOR, lambda: _list(client, f"{league}/referees"))
    strictness = next((r.get("strictness") for r in referees if upcoming and r["id"] == upcoming.get("referee_id")), None)
    vs_us = (_cached(("against_us", team["leagueId"], team["id"], rival), VALUES_FOR,  # what he played against us (D-100)
                     lambda: logged_against(team["leagueId"], team["id"], rival))
             if upcoming and upcoming.get("human") else None)
    likely = (upcoming or {}).get("eleven") or {}  # no match against us: his likely eleven's formation (D-108)
    plan_vs = vs_us or ({"formation": likely["formation"], "detail": likely.get("detail"), "provavel": True}
                        if upcoming and upcoming.get("human") and likely.get("estimate") and likely.get("formation") else None)
    late = _late_offer(client, team, base, week, matches, upcoming,
                       not (by_type.get(9) or {}).get("enabled", True))  # the lamp of the last 10 min (D-103)
    mine, theirs = _match_strengths(client, team, league, teams, week, upcoming, strength, done, hidden,
                                    lamp=bool(late and late["on"]))
    if upcoming:  # for the reminder of a decisive match: what is known of the day (THEORY.md 21)
        upcoming["match"], upcoming["boosted"] = (mine, theirs), hidden or upcoming["camp"]

    def important(match: dict) -> dict:  # stronger opponent or a close direct rival (owner, 2026-10-29, THEORY.md 16)
        if match.get("undrawn"):  # the play-off's first leg not drawn yet: a knockout, strength unknown (2026-11-16)
            return {"opponent": match["opponent"], "important": True, "difficulty": None}
        rival = match["opponent_id"]
        rating = _cached(("strength_guess", league, rival, week), FIXTURES_FOR,  # [S] his eleven unknown: best 4-3-3
                         lambda: team_rating(_list(client, f"{league}/teams/{rival}/players"), GUESS_FORMATION))
        home = not match.get("neutral")
        theirs = match_strength(rating, home=home and match["side"] == "A", home_pct=rival_pitch(client, base, rival)) if rating else None
        ours = match_strength(strength, home=home and match["side"] == "H", home_pct=own_pitch(client, base)) if strength else None
        return {"opponent": match["opponent"], "important": important_match(theirs, ours, match["danger"]),
                "difficulty": theirs / ours if theirs and ours else None}

    winners = got[0][1].get("mode") == WINNERS_CUP  # groups, then a play-off (DISCOVERY.md, 2026-11-08)
    pair = [important(m) for m in next_matches(matches, teams, team["id"], week, rounds=rounds, groups=winners)]
    rest = rest_warnings(players, *(pair + [None, None])[:2])
    spare = spare_for(*(pair + [None, None])[:2])  # rest them before the harder one (THEORY.md 1, 16)
    away = bool(upcoming) and upcoming.get("side") == "A" and not upcoming.get("neutral")  # the 4-3-3 B away (THEORY.md 1)
    unseen = bool(upcoming) and bool(upcoming.get("human")) and bool(upcoming.get("estimate"))  # his boosts unknown (D-115)
    status, current = got[6]  # the game ticks any 4 specialists; yellow when they are not the owner's rule (D-042)
    current = current if status == 200 and isinstance(current, dict) else None
    why = {SPECIALISTS_STEP: check(players, current),
           BENCH_STEP: bench_warnings(players, spare),  # THEORY.md section 21: yellow with the reason on hover
           ELEVEN_STEP: empty_places(players, tactic) + listed_starters(players, listed)
           + tactic_warnings(tactic, mine, theirs, players, away, plan_vs, unseen),
           POSITIONS_STEP: position_warnings(players, tactic)}  # who is out of position, on the hover
    why[TACTIC_STEP], tactic_tips, known = tactic_check(tactic, strictness, mine, theirs, players, away,
                                                        (upcoming or {}).get("forwards"), bool((upcoming or {}).get("counter")),
                                                        bool(upcoming) and not upcoming.get("human"),
                                                        _cached(("his_style", base, rival, week, bool(done.get(ANALYSIS_STEP))), VALUES_FOR,
                                                                lambda: his_style(client, base, rival))
                                                        if upcoming and upcoming.get("human") else None, plan_vs,
                                                        ((upcoming or {}).get("eleven") or {}).get("formation")
                                                        if (upcoming or {}).get("eleven") and not upcoming["eleven"].get("estimate") else None,
                                                        unseen)
    steps = [(step[0], known, step[2]) if kind == TACTIC_STEP else step for (kind, _), step in zip(CHECKLIST, steps)]
    steps = [(name, False, RULE) if why.get(kind) and done_ else (name, done_, extra)
             for (kind, _), (name, done_, extra) in zip(CHECKLIST, steps)]
    reasons = {name: why[kind] for (kind, _), (name, _, _) in zip(CHECKLIST, steps) if why.get(kind)}
    notes = {ELEVEN_STEP: ([vs_us_note(vs_us)] if vs_us else []) + age_warnings(players) + centre_notes(players, tactic)
             + tactic_notes(tactic, players, mine, theirs, away, plan_vs, unseen),  # within the
             BENCH_STEP: bench_notes(players, pair[1]["opponent"] if spare else None), TACTIC_STEP: tactic_tips,
             SPECIALISTS_STEP: captain_note(players, current)}  # rule: the step keeps its colour
    for (kind, _), (name, _, _) in zip(CHECKLIST, steps):
        if notes.get(kind):  # after any warning of the same step (the tackling may still be out of the rule)
            reasons[name] = reasons.get(name, []) + notes[kind]
    if hidden:  # the game does not let the analyst see him: say so, and what the estimate leaves out
        camp = {g["name"]: g["value"] for g in _settings(client, team["leagueId"])}.get("CampBoostPercentage")
        reasons[dict(CHECKLIST)[ANALYSIS_STEP]] = ["O adversário está em treino secreto: o jogo não deixa analisar",
                                    "A força dele é estimada (onze e tática não se veem)"] + (
            [f"Conta-se como se tivesse feito estágio (+{camp} %), suposição: não se vê"] if camp else [])
    boosts = [{"kind": key, "name": name, "on": done.get(kind, False),  # marked for the next match (owner, 2026-10-14)
               "blocked": "" if (by_type.get(kind) or {}).get("enabled", True) else by_type[kind].get("disabledText") or "?"}
              for kind, key, name in BOOSTS]

    by_id = {p["id"]: p for p in players}
    injured = [{**p, "unavailable": by_id.get(p["id"], p).get("unavailable")} for p in _as_list(got[4])]
    injured_ids = {p["id"] for p in injured}
    suspended = [p for p in players if p.get("unavailable") and p["id"] not in injured_ids]
    doctor = _as_list(got[5])
    lawyer = _list(client, f"{base}/lawyercases") if suspended else []
    logo = next((a.get("path") for a in team.get("assets") or [] if a.get("type") == 4), None)
    standings = _cached(("standings", league), FIXTURES_FOR, lambda: _list(client, f"{league}/standings"))
    group = team.get("poule") if winners else None
    cup = cup_phase(rounds, matches, team["id"], week, groups=winners)
    return {
        "team_id": team["id"], "week": week, "logo": logo, "logo_key": team.get("baseId") or str(team["id"]),
        "winners": winners, "group": group,
        "league_name": None if winners else got[0][1].get("name"),  # a country's league is named after it (the card's flag)
        "next": upcoming, "places": places(tactic),  # the formation's places, for the buying card
        "cup": cup, "round": league_round(matches, team["id"], week),
        "fixtures": season_fixtures(matches, teams, rounds, team["id"], week,
                                    still_in=cup[1] == "in" or (winners and cup[1] == "none")),
        "value": squad_value(values, team["id"]), "strength": strength,
        "value_table": value_table(values, {t["id"]: t["name"] for t in teams}, team["id"]),
        "table": league_summary(standings, teams, matches, team["id"], week, team.get("goal"), group),
        "free_slots": free, "sales": sold, "rest": rest,
        "prep": {"pct": prep.get("completionPercentage"), "steps": steps, "why": reasons, "boosts": boosts, "late": late},
        "injured": _people(injured, doctor, timer_minutes(client, team["leagueId"], "DoctorTreatmentTimer")),
        "suspended": _people(suspended, lawyer, timer_minutes(client, team["leagueId"], "LawyerCaseTimer")),
    }
