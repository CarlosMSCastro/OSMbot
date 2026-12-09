"""What the window shows, as plain data: texts with a colour name and bar fractions (D-024, card layout D-026).

Pure functions over the same snapshot as the console board (``dashboard.collect``), so both always agree.
Colours mean the same as on the console: green = done/good, blue = time still to run (and, in a bar, the part
a video skipped), yellow = needs attention, grey = labels / nothing going on, red = errors.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta

from osmbot.countries import country
from osmbot.board.timeline import future_view, past_view
from osmbot.events.calendar import BEGINS, effect_text, span_of
from osmbot.game.ads import MAX_PER_BURST, MAX_TRAINING_VIDEOS, VIDEO_SAVES
from osmbot.game.dashboard import BAR_SECONDS, SPONSOR_SLOTS, coin_jump, money, span, wake_events
from osmbot.inventory.policy import WARN_BEFORE
from osmbot.rewards.texts import amount, mission_text, prize_text

GREEN, BLUE, YELLOW, GREY, RED, ORANGE = "green", "blue", "yellow", "grey", "red", "orange"


def _say(lang: str, pt: str, en: str) -> str:
    """The hover texts made here from the game's own words (the window's ``tr`` only knows fixed Portuguese texts)."""
    return pt if lang == "pt" else en


def _money(amount: int | None) -> str:
    return "?" if amount is None else "0" if amount == 0 else money(amount)


def late_view(club: dict, now: float) -> dict | None:
    """The lamp "Estágio + secreto a 10 min" under the boosts (D-103): green when lit, grey otherwise; the hover says
    the price, and a click asks before lighting it (the window). None when the card has no offer."""
    from osmbot.prematch import camp as rules

    late = (club.get("prep") or {}).get("late")
    match, week = club.get("match"), club.get("week")
    if not late or not match or week is None or match <= now:
        return None
    at = datetime.fromtimestamp(match - rules.LEAD).strftime("%H:%M")
    item = late["offer"]
    parts = ([f"Estágio n.º {item['camp_nr']} ({item['camp']['value']} BC)"] if item.get("camp") else [])
    parts += [f"treino secreto ({item['secret']['value']} BC)"] if item.get("secret") else []
    price = " + ".join(parts) + f" = {item['total']} BC" if parts else ""
    if late["on"]:
        tip = (f"Ligado: o bot marca o treino secreto e o estágio às {at} (aceite: {late.get('accepted')} BC).\n"
               "Prepara já a tática para depois do estágio.\nClica para desligar.")
    elif late.get("why_not"):
        tip = late["why_not"]
    else:
        tip = f"{price}.\nClica para o bot os marcar às {at} (10 min antes do jogo)."
    return {"on": late["on"], "can": not late.get("why_not") or late["on"], "tip": tip,
            "name": "Estágio + secreto a 10 min",
            "question": rules.question(club.get("name", "?"), late.get("opponent"), item, at),
            "lamp": rules.lamp(item, week, match, now), "key": club.get("key")}


def _done(left: float, total: float) -> float:
    """Share of a timer already gone by (0 to 1)."""
    return 1 - min(max(left, 0), total) / total


def _people(people: list[dict], place: str, now: float) -> list[tuple[str, str | None]]:
    """Injured or suspended players as coloured pieces: "Fulano (6 jogos)" and, if applicable, "-> no médico, 7h58"."""
    pieces: list[tuple[str, str | None]] = []
    for index, p in enumerate(people):
        if index:
            pieces.append((" · ", GREY))
        pieces.append((f"{p['name']} ({p['games']} jogos)", YELLOW))
        if p.get("ready"):
            pieces.append((f" → {place} acabou, a levantar", GREEN))
        elif p.get("until"):
            pieces.append((f" → {place} · acaba em {span(p['until'] - now)}", BLUE))
    return pieces or [("0", GREY)]


CASE_SECONDS = 8 * 3600  # doctor and lawyer: 480 min (DISCOVERY.md section 3); when the case has no length


def stadium_rings(stadium: dict | None, now: float) -> list[dict]:
    """The stadium as small rings (D-030, owner 2026-10-09): the part going up fills in the accent colour with the
    time left; the others stand still in grey with their level (green when at the top). ``cycles`` = (done, of) the
    18 h cycles of the level, drawn on hover as ticks round the ring (owner, 2026-10-28)."""
    rings = []
    lengths = (stadium or {}).get("lengths") or {}
    cycles = (stadium or {}).get("cycles") or {}
    for name, level, top, ends in (stadium or {}).get("parts", []):
        if ends and ends > now:
            length = lengths.get(name)
            rings.append({"name": name, "level": f"{level}/{top}", "state": "moving", "left": span(ends - now),
                          "done": _done(ends - now, length) if length else 0.0})
        else:
            rings.append({"name": name, "level": f"{level}/{top}", "state": "top" if level >= top else "still",
                          "left": "no máximo" if level >= top else "parado", "done": level / top if top else 0.0})
        rings[-1]["cycles"] = cycles.get(name) if level < top else None
    return rings


def care_ring(label: str, people: list[dict], now: float, lawyer: bool = False) -> dict:
    """The doctor or the lawyer as one ring: nobody · working on someone (time left) · done, to collect · someone
    waiting · (lawyer) a 1-game suspension, which the lawyer cannot take (owner, 2026-10-09)."""
    if not people:
        return {"label": label, "state": "none", "centre": "—", "name": "ninguém", "sub": "", "done": 0.0}
    first = next((p for p in people if p.get("until") or p.get("ready")), people[0])
    name = first["name"] + (f" +{len(people) - 1}" if len(people) > 1 else "")
    games = f"{first['games']} jogo{'s' if first['games'] != 1 else ''}"
    count = first["games"]  # games out: shown as the number by the cross / the red card (owner, 2026-10-10)
    if first.get("ready"):
        return {"label": label, "state": "ready", "centre": "pronto", "name": name, "sub": "a levantar", "done": 1.0,
                "games": count}
    if first.get("until") and first["until"] > now:
        return {"label": label, "state": "working", "centre": span(first["until"] - now), "name": name, "sub": games,
                "done": _done(first["until"] - now, first.get("length") or CASE_SECONDS), "games": count}
    if lawyer and count < 2:
        return {"label": label, "state": "blocked", "centre": "não dá", "name": name, "sub": "1 jogo · não dá", "done": 0.0,
                "games": count}
    return {"label": label, "state": "waiting", "centre": "à espera", "name": name, "sub": f"{games} · à espera",
            "done": 0.0, "games": count}


UNIVERSAL_SESSION = 6 * 3600  # TrainingUniversalSession: 360 min


def universal_ring(universal: dict | None, now: float) -> dict:
    """The universal trainer beside the doctor and the lawyer (owner, 2026-10-12), only while it is active: who it
    trains and the time left (green when the session is ready to collect), or nobody yet."""
    until = (universal or {}).get("until")
    if not until or until <= now:
        return {"label": "Treinador universal", "state": "none", "centre": "—", "name": "", "sub": "", "done": 0.0}
    active = f"ativo até {datetime.fromtimestamp(until):%H:%M}"
    session = (universal or {}).get("session")
    if not session:
        return {"label": "Treinador universal", "state": "waiting", "centre": "livre", "name": "ninguém", "sub": active, "done": 0.0}
    if session["claimed"] or session["finish"] <= now:
        return {"label": "Treinador universal", "state": "ready", "centre": "pronto", "name": session["name"], "sub": active,
                "done": 1.0}
    return {"label": "Treinador universal", "state": "working", "centre": span(session["finish"] - now), "name": session["name"],
            "sub": active, "done": _done(session["finish"] - now, session.get("length") or UNIVERSAL_SESSION)}


def time_left(seconds: float, lang: str = "pt") -> str:
    """Days and hours, as the owner reads it (2026-10-12): "1 dia e 13 horas", "13 horas", "40 min"."""
    seconds = max(0, int(seconds))
    days, hours, minutes = seconds // 86400, seconds % 86400 // 3600, seconds % 3600 // 60

    def unit(n: int, pt: str, en: str) -> str:
        return f"{n} {_say(lang, pt, en)}{'' if n == 1 else 's'}"

    if days:
        text = unit(days, "dia", "day")
        return text + (_say(lang, " e ", " and ") + unit(hours, "hora", "hour") if hours else "")
    if hours:
        return unit(hours, "hora", "hour")
    return f"{minutes} min"


def inventory_view(items: list[dict] | None, now: float, lang: str = "pt") -> dict | None:
    """The top bar's inventory (owner, 2026-10-12): a yellow dot when an item expires within 24 h; on hover only the
    items that expire, each with the time left in days and hours. None when it could not be read."""
    if items is None:
        return None
    rows, warn = [], False
    for item in sorted((i for i in items if i.get("expires") and i["expires"] > now), key=lambda i: i["expires"]):
        name = prize_text({"type": item["type"], "value": item["value"], "action": item["action"]}, lang)
        if item["type"] == 12:  # universal trainer: its hours, not the bare value
            name = _say(lang, f"treinador universal {round(item['value'] / 60)} h", f"universal trainer {round(item['value'] / 60)} h")
        left = item["expires"] - now
        soon = left <= WARN_BEFORE
        warn = warn or soon
        rows.append((prize_icon(item), f"{name} · {_say(lang, 'expira em', 'expires in')} {time_left(left, lang)}",
                     YELLOW if soon else None))
    if not rows:
        rows = [(None, _say(lang, "Nada a expirar", "Nothing expiring"), GREY)]
    return {"warn": warn, "rows": rows}


def xp_view(xp: dict | None, lines: list[dict] | None, now: float, lang: str = "pt") -> dict | None:
    """The top bar's XP (owner, 2026-12-09): the game's level shield, the rating and a bar through the level; on
    hover every match of the last 7 days with what it moved, newest first. None while the rating is unknown."""
    from datetime import datetime

    from osmbot.analysis import xp as study

    level = study.tier((xp or {}).get("rating"), (xp or {}).get("tiers"))
    if not level:
        return None
    rating = xp["rating"]
    if level["top"]:
        title = _say(lang, f"Nível {level['level']} (o máximo) · {study.n(rating)}", f"Level {level['level']} (the top) · {study.n(rating)}")
    else:
        title = _say(lang, f"Nível {level['level']} · {study.n(rating)} · faltam {study.n(level['left'])} para o nível {level['level'] + 1}",
                     f"Level {level['level']} · {study.n(rating)} · {study.n(level['left'])} to level {level['level'] + 1}")
    kept, total = study.recent(lines or [], now)
    rows = []
    for line in kept:
        value = study.change(line)
        human = line.get("adversario_humano")
        who = (_say(lang, "humano ", "manager ") + study.n(line.get("rating_adversario"))) if human else "CPU"
        rows.append({"when": f"{datetime.fromtimestamp(line.get('t', 0)):%d/%m}", "club": line.get("clube") or "?",
                     "match": f"{line.get('golos') or ''} {line.get('adversario') or '?'}", "rival": who,
                     "result": line.get("resultado") or "", "value": study.signed(value),
                     "colour": GREEN if value > 0 else RED if value < 0 else GREY})
    days = study.RECENT_DAYS
    foot = (_say(lang, f"Últimos {days} dias: {study.signed(total)} em {len(kept)} jogos", f"Last {days} days: {study.signed(total)} in {len(kept)} matches")
            if kept else _say(lang, f"Nenhum jogo registado nos últimos {days} dias", f"No match logged in the last {days} days"))
    return {"level": level["level"], "rating": study.n(rating), "fraction": level["fraction"], "title": title,
            "rows": rows, "foot": foot, "foot_colour": GREEN if total > 0 else RED if total < 0 else GREY}


TOP_PLACES, BOTTOM_PLACES = 2, 3  # squad value: 1st-2nd green, the last 3 red, yellow in between (owner, 2026-10-10)


def squad_view(value: tuple | None, table: list | None = None) -> dict:
    """The squad value: the place by value in colour, the total in white; players and average on hover, and the
    league's table by value around the club when known (owner, 2026-10-15)."""
    if not value:
        return {"place": "", "colour": GREY, "total": "—", "tip": "", "table_tip": None}
    place, total, average, *more = value  # (place, total, average, players, teams); older readings had only 3
    players, teams = more if more else (round(total / average) if average else 0, 0)
    colour = GREEN if place <= TOP_PLACES else RED if teams and place > teams - BOTTOM_PLACES else YELLOW
    tip = f"{players} jogadores · média {money(round(average))}"
    rows = [([str(at), name, money(sum_), str(count), money(round(avg))], mine) for at, name, sum_, count, avg, mine in table or []]
    grid = {"columns": [("#", "r"), ("Clube", "l"), ("Valor", "r"), ("Jogadores", "r"), ("Média", "r")], "rows": rows,
            "foot": ""} if rows else None  # as the game's table by value (owner, 2026-10-15)
    return {"place": f"{place}.º", "colour": colour, "total": money(total), "tip": tip, "table_tip": grid}


CLOSE_STRENGTH = 2  # the opponent's circle: yellow when the strengths are less than 2 apart [S] (THEORY.md section 19)


def opponent_tip(name: str, value: tuple | None) -> dict | None:
    """The hover on the opponent's name: its squad value, players and average, one per line under its name (no
    strength: the circle shows it; owner 2026-10-15: "mais esclarecedor e não 1 linha tudo seguido")."""
    if not value:
        return None
    place, total, average, *more = value
    players = more[0] if more else (round(total / average) if average else 0)
    return {"title": name, "pairs": [("Valor do plantel", money(total)), ("Jogadores", str(players)),
                                     ("Média", money(round(average)))]}


ESTIMATE_TIP = "Estimativa antes da análise: os melhores dele num 4-3-3"


PITCH_PLACES = {"MO": "MCO", "MDC": "MCD"}  # as the owner names them, on the pitch (2026-11-02)
SAME_COLUMN, SIDE_BY_SIDE = 0.08, 0.3  # across the pitch: closer than this (the same column), one step apart in depth, overlap; moved this far (0.15 also moved the 4-5-1 A MCD, 0.125 from its MCs, owner 2026-11-03)
PITCH_DEPTH = {"MCO": 1, "MCD": -1}  # ahead of or behind the line (owner, 2026-11-02: 4-3-3 and the diamond)


def pitch_spots(line: list[dict]) -> list[tuple[float, int, dict]]:
    """Where each player of a line stands: across the pitch (0 to 1) and his depth (1 ahead of the line, -1 behind it,
    0 on it). Players of the same depth share the width, so a diamond has its MCO and MCD in the middle."""
    groups: dict[int, list[dict]] = {}
    for player in line:
        groups.setdefault(PITCH_DEPTH.get(player["place"], 0), []).append(player)
    spots = [[(column + 0.5) / len(group), depth, player] for depth, group in groups.items()
             for column, player in enumerate(group)]
    for one in spots:  # one step apart and in the same column (owner, 2026-11-03: a 4-2-4's MC and MCO on top of
        for other in spots:  # each other): side by side instead, still one ahead
            if one is not other and abs(one[1] - other[1]) == 1 and abs(one[0] - other[0]) < SAME_COLUMN:
                left, right = sorted((one, other), key=lambda s: line.index(s[2]))
                middle = (left[0] + right[0]) / 2
                left[0], right[0] = middle - SIDE_BY_SIDE / 2, middle + SIDE_BY_SIDE / 2
    return [tuple(spot) for spot in spots]


def eleven_view(players: list[dict] | None, before: str = "", slots: dict | None = None,
                shape: str | None = None) -> dict | None:
    """The hover of the club's strength (owner, 2026-11-02): the eleven on a pitch, attack on top. Each player: his
    name, rating and place; green at the eleven's average or above, red 10 or more below it, yellow between; his
    condition only below 80, the line the game turns yellow. Places left to right as the game's lineup numbers them,
    the MCO a little ahead of the midfield and the MCD a little behind it (``pitch_spots``). ``before``: put ahead of
    the title (the opponent's likely eleven, owner 2026-11-03); a player marked ``sub`` stands in for one who left.
    ``slots``: place in the eleven -> the formation's specific position there; with it each player stands and is named
    by his place, not by his own position (owner, 2026-11-03: a DD in the DE place, a diamond's MO read as MC).
    ``shape``: the formation's name for the title ("4-4-2 B"), else counted from the lines."""
    from osmbot.theory.fitness import YELLOW_BELOW
    from osmbot.board.info import GENERAL
    from osmbot.theory.lineup import SPECIFIC, rating

    if not players:
        return None
    slots = {int(k): v for k, v in (slots or {}).items()}  # the keys may come back as text from a cache
    average = sum(rating(p) for p in players) / len(players)
    lines: dict[int, list[dict]] = {}
    for p in sorted(players, key=lambda p: p["lineup"]):
        level = rating(p)
        fitness = p.get("fitness", 100)
        code = slots.get(p["lineup"]) or p.get("specificPosition")
        place = SPECIFIC.get(code, "")
        lines.setdefault(GENERAL.get(slots.get(p["lineup"]), p["position"]), []).append({
            "name": p["name"], "rating": level, "place": PITCH_PLACES.get(place, place), "sub": bool(p.get("sub")),
            "colour": GREEN if level >= average else RED if level <= average - 10 else YELLOW,
            "fitness": fitness if fitness < YELLOW_BELOW else None})
    shape = shape or "-".join(str(len(lines[pos])) for pos in (3, 2, 1) if pos in lines)
    return {"title": f"{before}{shape} · média {average:.0f}", "lines": [lines[pos] for pos in (1, 2, 3, 4) if pos in lines]}


def rival_eleven_view(eleven: dict | None) -> dict | None:
    """The opponent's eleven on the pitch, over his strength (owner, 2026-11-03): the real one after the analysis; before
    it, the likely one, from his last match (or an older one, when he was resting players then)."""
    if not eleven or not eleven.get("players"):
        return None
    if not eleven.get("estimate"):
        return eleven_view(eleven["players"], "Onze dele · ", eleven.get("slots"), eleven.get("shape"))
    skipped = eleven.get("skipped") or []
    rested = f" (J{', J'.join(map(str, skipped))} poupou)" if skipped else ""
    short = 11 - len(eleven["players"])  # no free player for a place (all out or in the eleven already)
    view = eleven_view(eleven["players"], f"Provável: J{eleven['week']}{rested} · ", eleven.get("slots"), eleven.get("shape"))
    return {**view, "title": view["title"] + (f" · falta {short}" if short > 0 else "")}


def rating_badge(strength: int | None, ours: int | None = None, estimate: bool = False) -> dict | None:
    """The team's strength in a circle, the number the game shows (owner, 2026-10-13). The club's own is blue; the
    opponent's (``ours`` given) is green when weaker, red when stronger, yellow when close. Before the analysis the
    opponent's is an estimate, said on hover (owner, 2026-10-25); otherwise no hover (owner, 2026-10-15: redundant).
    None when unknown."""
    if not strength:
        return None
    colour = BLUE
    if ours:
        colour = GREEN if strength <= ours - CLOSE_STRENGTH else RED if strength >= ours + CLOSE_STRENGTH else YELLOW
    return {"text": str(strength), "colour": colour, "tip": ESTIMATE_TIP if estimate else ""}


def table_view(club: dict) -> tuple[str, dict | None]:
    """The club's place ("2.º Campeonato", or "Campeões" once the title is mathematically won) and its hover: the
    top 3 (the top 2 and the club when below 3rd) as the game's table, # · Clube · J · DG · Pts (owner, 2026-10-15),
    and the season's goal under it (THEORY.md section 19), with the green tick when the club is at or above it and the
    yellow mark when below; no mark before the league's first round (owner, 2026-10-15)."""
    table = club.get("table") or {}
    header = "Campeões" if table.get("champion") else (
        f"{club.get('ranking') or '?'}.º Grupo {club['group']}" if club.get("group")  # the Winners Cup's group
        else f"{club.get('ranking') or '?'}.º Campeonato")
    rows = [([str(place), name, str(rest[0]) if rest else "", (f"{rest[1]:+d}" if rest[1] else "0") if len(rest) > 1 else "", str(points)], mine)
            for place, name, points, mine, *rest in table.get("rows") or []]
    if not rows:
        return header, None
    goal = table.get("goal")
    foot = f"Objetivo: {goal}.º" + (" ou acima" if goal > 1 else "") if goal else ""
    started = (club.get("week") or 0) >= 1  # weekNr < 1: the pre-season, the table means nothing yet
    mark = ("done" if club["ranking"] <= goal else "collect") if goal and started and club.get("ranking") else None
    return header, {"columns": [("#", "r"), ("Clube", "l"), ("J", "r"), ("DG", "r"), ("Pts", "r")], "rows": rows, "foot": foot,
                    "mark": mark}


def tired_view(club: dict) -> tuple[str, str]:
    """The tired starters' line and, when one has no cover, the "SALE" players that fit the money (THEORY.md 16)."""
    cover = club.get("cover") or {}
    text = " · ".join(f"{p['name']} {p['fitness']}%" + (f" (sem suplente {p['pos']})" if p["pos"] in cover else "")
                      for p in club.get("tired") or [])
    from osmbot.theory.lineup import SPECIFIC

    tips = []
    for pos, options in cover.items():
        if options:  # each with its specific position, to see it without opening the game (owner, 2026-10-20)
            tips.append(f"SALE {pos} que cabem no dinheiro:\n" + "\n".join(
                f"{SPECIFIC.get(o.get('especifica')) or o['pos']} {o['rating']} · {o['nome']} ({o['idade']} anos) · {money(o['preco'])}"
                for o in options))
        else:
            tips.append(f"Nenhum SALE {pos} cabe no dinheiro")
    return text, "\n\n".join(tips)


SALE_HOVER = 5  # how many the stripe's hover shows (owner, 2026-11-30; was 3); the whole market on click


def sale_view(club: dict) -> dict | None:
    """The "SALE" worth a look (THEORY.md 7.7), for a blue stripe as the game's (owner, 2026-10-15): the best one, its
    price and estimated resale profit ("?" when the league does not sell at the maximum), its marks and how many more;
    on hover the first ``SALE_HOVER`` as a table and on click the whole market the club can pay for by general
    position (``by_pos``), with "suplente" (a specific position with no backup), "reforço" (better than the
    weakest starter) and "pechincha". With no pick the stripe stays (owner, 2026-12-01: "tem que mostrar sempre"),
    to see the market the club can pay for, by position and price against value. None: the board not read yet."""
    if "sale" not in club:
        return None
    sale = club["sale"] or {}
    picks = sale.get("picks") or []
    unsure = "" if sale.get("certo") else "?"

    def tags(p: dict) -> list[str]:
        return ((["treinador"] if p.get("treinador") else []) + (["suplente"] if p.get("suplente") else []) +
                (["reforço"] if p["reforco"] else []) + (["pechincha"] if p["pechincha"] else []))

    def detail(tag: str, p: dict) -> str:  # on hover, why: "suplente (DC sem suplente)", "reforço (> Ndicka 109)"
        why = {"suplente": p.get("suplente"), "reforço": p["fraco"] and f"> {p['fraco']}"}.get(tag)
        return f"{tag} ({why})" if why else tag

    from osmbot.theory.lineup import SPECIFIC

    def pos(p: dict) -> str:  # the specific position (EE, MC), as the reinforcements compare (owner, 2026-10-20)
        return SPECIFIC.get(p.get("especifica")) or p["pos"]

    from osmbot.transfers.engine import BARGAIN, SALE_RATIO

    suggested = {p["jogador"]: p for p in picks if p.get("jogador") is not None}

    def row(p: dict) -> tuple[list[str], bool]:
        return ([pos(p), str(p["rating"]), p["nome"], str(p["idade"]), money(p["preco"]),
                 f"{p['razao']:.2f}".rstrip("0").rstrip(".").replace(".", ",") + "×", f"~{money(p['lucro'])}{unsure}",
                 " · ".join(detail(tag, p) for tag in tags(p))], False)

    def plain(p: dict) -> dict:  # a market row the rule did not pick: only "treinador" and "pechincha"
        return suggested.get(p.get("jogador")) or {**p, "reforco": False, "fraco": None, "pechincha": p["razao"] <= BARGAIN}

    rows = [row(p) for p in picks]
    columns = [("Pos", "l"), ("Força", "r"), ("Jogador", "l"), ("Idade", "r"), ("Preço", "r"), ("× valor", "r"),
               ("Lucro", "r"), ("", "l")]
    note = "? = esta liga não vendeu ao máximo nos últimos 3 dias" if unsure else ""

    def table(chosen: list, foot: str) -> dict:
        return {"columns": columns, "rows": chosen, "foot": " · ".join(text for text in (note, foot) if text)}

    # on click, the whole market the club can pay for, by general position (owner, 2026-11-30: "explorar o mercado"),
    # the rule's marks kept; only the positions that have any, in the game's order
    market = [plain(p) for p in sale["mercado"]] if sale.get("mercado") else picks
    by_pos = {"Todos": table([row(p) for p in market], "")} if market else {}
    for general in ("GR", "DEF", "MED", "ATA"):
        chosen = [row(p) for p in market if p["pos"] == general]
        if chosen:
            by_pos[general] = table(chosen, "")
    if not picks:  # nobody by the rule: the market's cheapest against value on hover, the whole of it on click
        if club["sale"] is None:
            return {"player": "Mercado não lido", "price": "", "sale": False, "profit": "", "tags": [], "more": 0,
                    "tip": None, "by_pos": {}}
        foot = f"clica para ver o mercado: {len(market)} que cabem no dinheiro" if market else ""
        return {"player": "Nenhum SALE pela regra", "sale": False, "tags": [], "more": 0,
                "price": f"{len(market)} no mercado que cabem no dinheiro" if market else "Nenhum cabe no dinheiro",
                "profit": "", "tip": table([row(p) for p in market[:SALE_HOVER]], foot) if market else None,
                "by_pos": by_pos}
    best = picks[0]
    more = len(picks) - SALE_HOVER
    grid = table(rows[:SALE_HOVER], ("+" + str(more) + " · " if more > 0 else "") +
                 f"clica para ver o mercado: {len(market)} que cabem no dinheiro")

    return {"player": f"{pos(best)} {best['rating']} · {best['nome']}", "price": money(best["preco"]),
            "sale": best["razao"] <= SALE_RATIO and not best.get("treinador"),  # the game's ribbon: not every pick has it
            "profit": f"lucro ~{money(best['lucro'])}{unsure}", "tags": tags(best), "more": len(picks) - 1, "tip": grid,
            "by_pos": by_pos}


def sponsor_view(sponsors: dict | None) -> dict:
    """Only the money per round; with an empty slot, ⚠ and the empty slots said on hover (owner, 2026-10-10)."""
    if not sponsors:
        return {"text": "—", "colour": GREY, "tip": ""}
    empty = SPONSOR_SLOTS - sponsors["slots"]
    text = f"{money(sponsors['revenue'])}/ronda"
    if empty <= 0:
        return {"text": text, "colour": None, "tip": ""}  # white, not green (owner, 2026-10-10)
    plural = "s" if empty > 1 else ""
    return {"text": f"⚠ {text}", "colour": YELLOW, "tip": f"{empty} vaga{plural} vazia{plural} nos patrocinadores"}


def fixtures_view(fixtures: list[dict], round_text: str, cup_name: str = "Taça") -> dict | None:
    """The hover of "J15/38" (owner, 2026-10-28): the club's season as the events' calendar, a box per round (no
    dates): "J15 · CASA" (or the cup round), the opponent with his logo, the score in green/yellow/red once played;
    the cup in orange, the rests grey, the next match with a white edge."""
    if not fixtures:
        return None
    sides = {"H": "CASA", "A": "FORA"}
    cells = []
    for f in fixtures:
        cell = {"kind": f["kind"], "past": f["played"], "next": f["next"], "name": "", "key": None, "logo": None,
                "score": "", "colour": None}
        if f["kind"] == "folga":
            cell["top"] = "folga"
        else:
            where = "NEUTRO" if f.get("neutral") else sides.get(f["side"], "")
            cup = f["cup"].replace("-de-final", "").replace("meias-finais", "meias").replace("pré-eliminatória", "pré-elim.")
            cell["top"] = " · ".join(part for part in (f"J{f['round']}" if f["round"] else f"{cup_name} {cup}".strip(), where) if part)
            cell.update(name=f["opponent"], key=f.get("key"), logo=f.get("logo"))
            if f.get("score"):
                cell.update(score=f["score"], colour={"W": GREEN, "D": YELLOW, "L": RED}[f["result"]])
        cells.append(cell)
    strip = [{"colour": cell["colour"], "next": cell["next"]} for cell in cells if cell["kind"] == "liga"]  # a block per league round
    return {"title": f"Época · {round_text}" if round_text else "Época", "cells": cells, "strip": strip}


def newest(snapshot: dict | None, other: dict | None) -> dict | None:
    """The more recent of two readings of the game (the bot's and the window's come in any order), club by club: a
    club read again on its own (its card hovered) after the newer reading keeps that reading, or the bot's older
    full one, shown again on every redraw, would put the hovered club back as it was (owner, 2026-11-11)."""
    if not snapshot or not other:
        return snapshot or other
    base, older = (snapshot, other) if snapshot.get("read_at", 0) >= other.get("read_at", 0) else (other, snapshot)
    fresher = {c.get("name"): c for c in older.get("clubs") or []}
    clubs = [fresher[c.get("name")] if c.get("name") in fresher
             and fresher[c.get("name")].get("read_at", 0) > c.get("read_at", base.get("read_at", 0)) else c
             for c in base.get("clubs") or []]
    return base if all(a is b for a, b in zip(clubs, base.get("clubs") or [])) else {**base, "clubs": clubs}


def merge_club(snapshot: dict | None, club: dict) -> dict | None:
    """The board with one club read again (the card hovered, owner 2026-11-09): that club replaced, by name, the rest
    as it was (and the reading's time kept, so a newer full reading by the bot still wins)."""
    if not snapshot or not club:
        return snapshot
    clubs = [club if c.get("name") == club.get("name") else c for c in snapshot.get("clubs") or []]
    return {**snapshot, "clubs": clubs}


def ticket_text(ticket: dict | None, now: float) -> str:
    """When the Winners Cup ticket expires: "expira a 13/11 às 20:09" (not when the season turns, DISCOVERY.md)."""
    if not ticket or ticket["expires"] <= now:
        return ""
    return f"expira a {datetime.fromtimestamp(ticket['expires']):%d/%m às %H:%M}"


def ticket_reminder(club: dict, now: float) -> list[str]:
    """The ticket once the new season has begun (the pre-match column is back): a line under the steps."""
    expires = ticket_text(club.get("ticket"), now)
    if not expires or season_end_view(club, now):
        return []
    return [f"Bilhete para a Taça dos Vencedores: {expires} (participar no jogo)"]


def season_end_view(club: dict, now: float) -> dict | None:
    """The end of the season (owner, 2026-11-06, D-097): once every league round is played and the club is out of the
    cup or has won it, the pre-match column shows the season's trophies (the game's images, full when won, empty
    when not) and the Winners Cup ticket with when it expires. None while the season goes on."""
    played, total = club.get("round") or (None, None)
    cup, state = club.get("cup") or ("—", "none")
    if not total or played < total or state == "in" or club.get("next"):
        return None
    if club.get("winners") and state == "none":  # groups over, the play-off not drawn yet
        return None
    ranking = club.get("ranking")
    points = next((row[2] for row in (club.get("table") or {}).get("rows") or [] if row[3]), None)
    note = f"{ranking}.º · {points} pontos" if points is not None else (f"{ranking}.º" if ranking else "")
    if club.get("winners"):  # the Winners Cup: the group, then the play-off; no ticket (owner, 2026-11-09)
        rows = [{"icon": "league_empty", "title": f"Grupo {club.get('group') or ''}".strip(), "note": note}]
        if state == "won":
            rows.append({"icon": "cup", "title": "Vencedor da Taça dos Vencedores", "note": ""})
        else:
            rows.append({"icon": "cup_empty", "title": "Playoff", "note": cup[:1].upper() + cup[1:]})
        return {"rows": rows, "ticket": None}
    rows = [{"icon": "league" if ranking == 1 else "league_empty",
             "title": "Campeão da liga" if ranking == 1 else "Liga", "note": note}]
    if state == "won":
        final = next((f for f in reversed(club.get("fixtures") or []) if f.get("kind") == "taça" and f.get("score")), None)
        rows.append({"icon": "cup", "title": "Vencedor da taça",
                     "note": f"final {final['score']} vs {final['opponent']}" if final else ""})
    elif state == "out":
        rows.append({"icon": "cup_empty", "title": "Taça", "note": cup[:1].upper() + cup[1:]})
    expires = ticket_text(club.get("ticket"), now)
    return {"rows": rows, "ticket": {"title": "Taça dos Vencedores", "expires": expires} if expires else None}


def club_view(club: dict, now: float, shortened: dict | None = None) -> dict:
    """One club's card (D-026): header, Liga · Taça · Valor do plantel, money and sales, sponsors, stadium,
    pre-match checklist, trainings, tired starters, injured and suspended players."""
    shortened = shortened or {}
    cup_word = "Playoff" if club.get("winners") else "Taça"  # the Winners Cup has no cup: a play-off (owner, 2026-11-09)
    subtitle: list[tuple[str, str | None]] = []
    nxt = club.get("next")
    rank = f" ({nxt['rank']}.º)" if nxt and nxt.get("rank") else ""
    when = f" · em {span(club['match'] - now)}" if club.get("match") else ""
    if nxt:
        if nxt["danger"]:
            subtitle.append(("⚠ confronto direto · ", YELLOW))
        subtitle.append((f"vs {nxt['opponent']}{rank} ({nxt['side']})" + (f" · {cup_word.lower()}" if nxt["cup"] else "") + when,
                         YELLOW if nxt["danger"] else None))
    else:
        subtitle.append((f"{club.get('league') or ''}{when}".strip(" ·"), GREY))

    cup, state = club.get("cup") or ("—", "none")
    facts = [("Grupo" if club.get("group") else "Liga", f"{club.get('ranking') or '?'}.º", None),
             (cup_word, cup, {"out": GREY, "won": GREEN, "none": GREY}.get(state))]

    free = club.get("free_slots") or 0
    alert = f"{free} vaga{'s' if free > 1 else ''} livre{'s' if free > 1 else ''} na lista de transferências" if free else ""
    alerts = [alert] if alert else []  # the "à venda há" lines are gone (owner, 2026-11-05)
    alerts_tips = [""] * len(alerts)
    funds, savings = club.get("money") or (None, None)
    total = None if funds is None else funds + (savings or 0)
    sales = [f"✓ {s['name']} vendido · +{money(s['price'])}" for s in club.get("sales") or []]

    sponsors = club.get("sponsors")
    sponsor_row = sponsor_view(sponsors)

    still, moving = [], []
    lengths = (club.get("stadium") or {}).get("lengths") or {}
    for name, level, top, ends in (club.get("stadium") or {}).get("parts", []):
        if ends and ends > now:
            length = lengths.get(name)
            moving.append({"text": f"{name} {level}/{top}", "left": span(ends - now),
                           "done": _done(ends - now, length) if length else None})
        else:
            still.append((f"{name} {level}/{top}", GREEN if level >= top else None))

    prep = club.get("prep") or {}
    steps = []  # (kind, name, extra, why): one icon per kind, all the same size (owner, 2026-10-10)
    why = prep.get("why") or {}
    for name, done, analyst in prep.get("steps") or []:
        reasons = why.get(name) or []  # out of the owner's rule: said on hover (THEORY.md section 21)
        if done:  # a done step never has warnings (they make it yellow): its lines are notes, a small "ⓘ" (owner, 2026-10-14)
            steps.append(("done", name, "ⓘ" if reasons else "", reasons))
        elif analyst == "fora da regra":  # done in the game but not as the owner's rule: yellow (owner, 2026-10-12)
            steps.append(("progress", name, "", reasons))
        elif analyst == "treino secreto":  # the game does not allow it: no clock, nothing to collect (owner, 2026-10-29)
            steps.append(("blocked", name, "não dá", reasons))
        elif analyst and analyst > now:
            steps.append(("waiting", name, span(analyst - now), reasons))
        elif analyst:
            steps.append(("collect", name, "por levantar", reasons))
        else:
            steps.append(("open", name, "", reasons))

    boosts = []  # secret training and training camp: the game's icon, green when marked, grey otherwise (owner, 2026-10-14)
    for boost in prep.get("boosts") or []:
        blocked = "Sem jogo nesta jornada" if boost["blocked"].startswith("You don't have a match") else (
            f"Indisponível: {boost['blocked']}" if boost["blocked"] else "")  # the game says why in English
        tip = "Marcado para o próximo jogo" if boost["on"] else blocked or "Não marcado"
        boosts.append({"icon": boost["kind"], "name": boost["name"], "on": boost["on"], "tip": tip})

    trainings = []
    for t in club.get("trainings", []):
        left = t["finish"] - now
        ready = left <= 0 and not t["claimed"]
        length = t.get("length") or BAR_SECONDS  # the session's real length (2 h in some events)
        done = _done(left, length)
        skipped = min(done, max(shortened.get(t.get("id"), 0), 0) / length)
        trainings.append((t["name"], t["pos"], "pronto" if ready else span(left), GREEN if ready else BLUE, done, skipped))

    match = None  # the stripe of the next match (D-030), in the club's colour
    if nxt:
        eleven = rival_eleven_view(nxt.get("eleven"))  # on the pitch instead of the estimate's line (owner, 2026-11-03)
        match = {"text": f"vs {nxt['opponent']}{rank}", "value": rating_badge(nxt.get("strength"), club.get("strength"),
                                                                              nxt.get("estimate", False) and not eleven),
                 "eleven": eleven,
                 "tip": opponent_tip(nxt["opponent"], nxt.get("value")),
                 "tag": ("CASA" if nxt["side"] == "H" else "FORA") + (f" · {cup_word.upper()}" if nxt["cup"] else ""), "danger": nxt["danger"], "left": span(club["match"] - now) if club.get("match") else ""}
    header, table_tip = table_view(club)  # and the cup on a line of its own (owner, 2026-10-09)
    played, season = club.get("round") or (None, None)
    round_text = f"J{played}/{season}" if season else ""  # league matches played, by the place (owner, 2026-10-28)
    cup_line = cup[:1].upper() + cup[1:]
    done_steps = sum(1 for _, done, _ in prep.get("steps") or [] if done)
    prep_title = f"PRÉ-JOGO · {done_steps}/{len(prep.get('steps') or [])}" if prep.get("steps") else "PRÉ-JOGO"
    tired_text, tired_tip = tired_view(club)

    return {"name": club["name"], "key": club.get("key"), "logo": club.get("logo"), "logo_key": club.get("logo_key") or club["name"],
            "competition": "winners" if club.get("winners") else None,  # its emblem by the name (owner, 2026-11-09)
            "country": country(club.get("league_name")),  # the small flag before the place (owner, 2026-11-29)
            "subtitle": subtitle, "facts": facts, "alert": alert, "alerts": alerts, "alerts_tips": alerts_tips, "header": header, "round": round_text, "fixtures": fixtures_view(club.get("fixtures") or [], round_text, cup_word), "cup_line": cup_line, "match": match, "prep_title": prep_title,
            "money": _money(total), "sales": sales, "sponsors": sponsor_row, "squad": squad_view(club.get("value"), club.get("value_table")),
            "stadium": {"still": still, "moving": moving},
            "prep": {"steps": steps, "boosts": boosts, "late": late_view(club, now)},
            "trainings": trainings,
            "tired": tired_text, "tired_tip": tired_tip,
            "morale": " · ".join(f"{p['name']} {p['morale']}" for p in club.get("low_morale") or []), "rest": [  # THEORY.md 16: rest him before the important one
                f"{p['name']} {p['fitness']}%: se jogar contra o {p['first']}, chega a ~{p['then']}% contra o {p['second']}"
                for p in club.get("rest") or []], "reminders": (club.get("reminders") or []) + ticket_reminder(club, now), "sale": sale_view(club),
            "season_end": season_end_view(club, now), "eleven": eleven_view(club.get("eleven"), slots=club.get("places")), "value_badge": rating_badge(club.get("strength")), "table_tip": table_tip,
            "injured": _people(club.get("injured") or [], "no médico", now),
            "suspended": _people(club.get("suspended") or [], "no advogado", now),
            "stadium_rings": stadium_rings(club.get("stadium"), now),
            "care": [care_ring("Médico", club.get("injured") or [], now),
                     care_ring("Advogado", club.get("suspended") or [], now, lawyer=True)],
            "universal": universal_ring(club.get("universal"), now)}


LATE_MISSIONS = 3 * 3600  # this close to the new day, every mission not done is said at the top, not only the owner's


def mission_ready(snapshot: dict | None) -> bool:
    """A daily mission waits to be claimed: nothing else wakes the bot for it (e.g. the owner just finished one by
    hand). Not the day reward: with a full inventory it stays open and would ask for a pass at every read."""
    return bool((((snapshot or {}).get("daily") or {}).get("missions") or {}).get("ready"))


def _missions_to_do(daily: dict, now: float, lang: str) -> list[str]:
    """The daily missions the owner should do himself (owner, 2026-10-25: "avisar lá em cima que falta fazer
    alguma"): those the bot never does (buy, sell, scout, list), and in the last hours of the day any not done."""
    missions, renews = daily.get("missions") or {}, (daily.get("login") or {}).get("renews")
    late = bool(renews) and 0 < renews - now <= LATE_MISSIONS
    return [_say(lang, "Por fazer: ", "To do: ") + f"{mission_text(m['text'], lang)} ({amount(m['progress'], m['goal'])})"
            for m in missions.get("dailies") or []
            if not m["claimed"] and m["progress"] < m["goal"] and (m.get("manual") or late)]


def _daily_parts(daily: dict, now: float, lang: str = "pt") -> list[tuple[str, str, str, str]]:
    """(which, kind, text, colour) per piece; "which" says what its hover is about."""
    parts: list[tuple[str, str, str, str]] = []
    login = daily.get("login")
    if login:
        parts.append(("login", "collect", "Início de sessão por reclamar", YELLOW) if login["claimable"]
                     else ("login", "done", f"Início de sessão (dia {login['day']})", GREEN))
    missions = daily.get("missions")
    if missions and missions["total"]:
        finished = missions["claimed"] >= missions["total"]
        parts.append(("missions", "done", f"Missões {missions['claimed']}/{missions['total']}", GREEN) if finished
                     else ("missions", "progress", f"Missões {missions['claimed']}/{missions['total']}", YELLOW))
        parts += [("missions", "progress", text, YELLOW) for text in _missions_to_do(daily, now, lang)]
        if missions["day_pending"]:
            parts.append(("day", "collect", "Prémio diário por reclamar", YELLOW))
        else:
            parts.append(("day", "done", "Prémio diário", GREEN) if finished else ("day", "open", "Prémio diário", GREY))
    renews = (login or {}).get("renews")
    if renews and renews > now:
        parts.append(("renews", "waiting", f"Novo dia em {span(renews - now)}", BLUE))
    return parts


PRIZE_ICONS = {1: "coins", 8: "funds", 9: "training", 12: "universal", 13: "inventory"}  # the window's pictures; any other prize: the missions one


def prize_icon(prize: dict | None) -> str:
    return PRIZE_ICONS.get((prize or {}).get("type"), "missions")


def daily_tips(daily: dict | None, lang: str = "pt") -> dict[str, list[tuple[str | None, str, str | None]]]:
    """The hover of each daily piece (owner, 2026-10-12), as rows of (icon, text, colour); the icon is a picture
    of the window ("coins", "funds"...) or a step mark ("done", "progress"). Login: only today's prize. Missions:
    the three of today, done or not, with their progress. Day reward: today's, and tomorrow's."""
    daily = daily or {}
    tips = {}
    login = daily.get("login")
    if login:
        prize = login.get("today")
        if prize:
            claim = _say(lang, " (por reclamar)", " (to claim)") if login.get("claimable") else ""
            tips["login"] = [(prize_icon(prize), _say(lang, "Hoje: ", "Today: ") + prize_text(prize, lang) + claim, None)]
        else:  # claimed before this PC ever saw it (on another PC or on the site)
            tips["login"] = [(None, _say(lang, "Hoje: reclamado (prémio não visto)", "Today: claimed (prize not seen)"), GREY)]
        tomorrow = login.get("tomorrow")
        if tomorrow:
            tips["login"].append((prize_icon(tomorrow), _say(lang, "Amanhã: ", "Tomorrow: ") + prize_text(tomorrow, lang), GREY))
    missions = daily.get("missions")
    if missions:
        dailies = missions.get("dailies") or []
        if dailies:
            tips["missions"] = [("done" if m["claimed"] else "progress",
                                 f"{mission_text(m['text'], lang)} ({amount(m['progress'], m['goal'])})", None) for m in dailies]
        week = missions.get("week") or []
        today = missions.get("today")
        first = next((d for d in week if d["day"] == today), None)
        if first:
            state = (_say(lang, "reclamado", "claimed") if first["claimed"] else
                     _say(lang, "por reclamar", "to claim") if missions.get("day_pending") else
                     _say(lang, "depois das 3 missões", "after the 3 missions"))
            rows = [(prize_icon(first["prize"]), _say(lang, "Hoje: ", "Today: ") + f"{prize_text(first['prize'], lang)} ({state})", None)]
        else:
            rows = [(None, _say(lang, "Sem prémio do dia", "No daily prize today"), GREY)]
        tomorrow = next((d for d in week if today is not None and d["day"] == today + 1), None)
        if tomorrow:
            rows.append((prize_icon(tomorrow["prize"]), _say(lang, "Amanhã: ", "Tomorrow: ") + prize_text(tomorrow["prize"], lang), GREY))
        if week or dailies:
            tips["day"] = rows
    return tips


def daily_view(daily: dict | None, now: float) -> tuple[list[tuple[str, str, str]], dict | None]:
    """The daily rewards as (kind, text, colour) pieces, and the accumulated-videos row (or None). The kind is the
    icon the window draws, as in the pre-match list (owner, 2026-10-10)."""
    daily = daily or {}
    parts = [piece[1:] for piece in _daily_parts(daily, now)]
    videos = daily.get("videos")
    row = None
    if videos:
        total = max(1, videos["threshold"])
        if videos["claimable"]:
            row = {"text": "por reclamar", "colour": YELLOW, "done": 1.0}
        else:
            reopen = videos.get("reopen")
            row = {"text": f"{videos['count']}/{videos['threshold']}" + (f" · reabre em {span(reopen - now)}" if reopen and reopen > now else ""),
                   "colour": None, "done": min(1.0, videos["count"] / total)}
    return parts, row


def _timer_row(label: str, info: dict | None, open_text: str, now: float) -> tuple[str, str, str]:
    info = info or {}
    reopen = info.get("reopen")
    if info.get("open"):
        return label, f"● {open_text}", GREEN
    if reopen and reopen > now:
        return label, f"◷ em {span(reopen - now)}", BLUE
    return label, "—", GREY


def coin_changes(entries: list[dict]) -> tuple[int, list[tuple[str | None, str, str | None]]]:
    """The net change of the wallet since the bot started and one hover row per change, newest first
    (owner, 2026-11-19): "09:35  -1 · -1 transferências (Torres)"."""
    rows = []
    for entry in sorted(entries, key=lambda e: e["t"], reverse=True):
        causes = []
        for kind, part in entry["parts"].items():
            players = f" ({', '.join(entry['players'])})" if kind == "transferências" and entry.get("players") else ""
            causes.append(f"{part:+d} {kind}{players}")
        rows.append((None, f"{datetime.fromtimestamp(entry['t']):%H:%M}  {entry['diff']:+d} · " + " · ".join(causes),
                     GREEN if entry["diff"] > 0 else RED))
    return sum(entry["diff"] for entry in entries), rows


def account_view(snapshot: dict, stats: dict | None, now: float, coins_log: list[dict] | None = None) -> dict:
    """The bottom panel: boss coins (and the net change since the bot started, with what moved them in ``jump_tip``)
    and the timers of the account. ``coins_log``: ``wallet.since``; without it, the shop videos' gain."""
    jump = coin_jump(snapshot, stats)
    net, tip = (coin_changes(coins_log) if coins_log is not None and jump is not None else (jump, []))
    coins = f"{snapshot['coins']:,}".replace(",", " ") if snapshot.get("coins") is not None else "?"
    ads = snapshot.get("ads") or {}
    daily, videos = daily_view(snapshot.get("daily"), now)
    cumulative = (videos["text"], YELLOW if videos["colour"] == YELLOW else None) if videos else ("—", GREY)
    timers = [_timer_row("Vídeos da loja", ads.get("shop"), "disponíveis", now),
              _timer_row("Acelerar treinos", ads.get("training"), "disponível", now),
              _timer_row("Vídeos de dinheiro", ads.get("money"), "disponíveis", now),
              ("Reward cumulativo", *cumulative)]
    return {"coins": coins, "jump": f"{net:+d}" if net is not None else "", "jump_tip": tip,
            "jump_colour": RED if net is not None and net < 0 else GREEN, "timers": timers, "daily": daily,
            "since": f"desde que o bot foi ligado ({span(now - stats['start'])})" if stats and stats.get("start") else ""}


def next_check(snapshot: dict | None, now: float) -> str:
    """The status bar: only the next thing the bot waits for."""
    events = wake_events(snapshot, now)
    if not events:
        return ""
    label, ts = events[0]
    return f"próximo: {label} em {span(ts - now)}"


def _training_video(snapshot: dict, now: float, current: int | None = None) -> str | None:
    """The training the next -2h video goes to, as the bot picks it (``ads.pick_session``): the most time left,
    2 h at least. ``current``: the session getting a video right now (it will have 2 h less)."""
    best = None
    for club in snapshot["clubs"]:
        for t in club.get("trainings") or []:
            left = t["finish"] - now - (VIDEO_SAVES if current is not None and t.get("id") == current else 0)
            if not t["claimed"] and left >= VIDEO_SAVES and (best is None or left > best[0]):
                best = (left, t["name"], club["name"])
    return f"vídeo de treino {best[1]} ({best[2]})" if best else None


def _video(kind: str, snapshot: dict, now: float) -> str | None:
    if not ((snapshot.get("ads") or {}).get(kind) or {}).get("open"):
        return None
    if kind == "shop":
        return f"vídeo da loja 1/{MAX_PER_BURST}"
    if kind == "training":
        return _training_video(snapshot, now)
    savings = {c["name"]: (c.get("money") or (0, 0))[1] or 0 for c in snapshot["clubs"]}
    return f"vídeo de dinheiro ({max(savings, key=savings.get)})" if savings else None


def _waited_for(snapshot: dict, now: float) -> str:
    """The next thing the bot waits for, by name: "recolher treino Fulano (Clube) às 15:51"."""
    events = wake_events(snapshot, now)
    if not events:
        return ""
    label, ts = events[0]
    if label in ("treino acaba", "treino por recolher"):
        found = next(((t["name"], c["name"]) for c in snapshot["clubs"] for t in c.get("trainings") or []
                      if not t["claimed"] and (t["finish"] == ts or (label == "treino por recolher" and t["finish"] <= now))), None)
        if found:
            label = f"recolher treino {found[0]} ({found[1]})"
    return label if ts <= now else f"{label} às {datetime.fromtimestamp(ts):%H:%M}"


def doing_view(snapshot: dict | None, doing: dict | None, now: float) -> str:
    """The status bar while the bot works: "agora: vídeo da loja 8/9 · a seguir: vídeo de treino Fulano (Clube)"
    (owner, 2026-10-09: one thing each, in the singular). "A seguir" is the next step the bot will take, worked out
    from the last reading of the game: more of the same video, the next kind of video that is open (shop, training,
    money, in the bot's order), or, with nothing left, the next thing it waits for."""
    if not doing or not snapshot:
        return ""
    kind, count = doing.get("kind"), doing.get("count") or 0
    following = None
    if kind == "shop" and count < MAX_PER_BURST and ((snapshot.get("ads") or {}).get("shop") or {}).get("open"):
        following = f"vídeo da loja {count + 1}/{MAX_PER_BURST}"
    elif kind == "training" and count < MAX_TRAINING_VIDEOS and ((snapshot.get("ads") or {}).get("training") or {}).get("open"):
        following = _training_video(snapshot, now, doing.get("session"))
    if following is None and doing.get("text") != "à espera":
        order = ("shop", "training", "money")
        for later in order[order.index(kind) + 1:] if kind in order else order:
            following = _video(later, snapshot, now)
            if following:
                break
    following = following or _waited_for(snapshot, now)
    return f"agora: {doing['text']}" + (f" · a seguir: {following}" if following else "")


MONTH_NAMES = {"pt": "Janeiro Fevereiro Março Abril Maio Junho Julho Agosto Setembro Outubro Novembro Dezembro".split(),
               "en": "January February March April May June July August September October November December".split()}


def _days(event: dict) -> str:
    start, end = date.fromisoformat(event["inicio"]), date.fromisoformat(event["fim"])
    if start == end:
        return f"{start:%d/%m}"
    return f"{start:%d}–{end:%d/%m}" if start.month == end.month else f"{start:%d/%m}–{end:%d/%m}"


def calendar_view(months: list[dict] | None, now: float, lang: str = "pt") -> dict | None:
    """The events' calendar (owner, 2026-10-12): in the top bar, the event going on or the next one; on hover,
    each whole month as a calendar (a row per week, Monday first), the event's name on its days (orange) and its
    effects on hover over the day. This month (or the last one the bot has, if older) and any later month it has.
    None without a schedule."""
    events = []
    for month in months or []:
        for event in month.get("eventos") or []:
            start, end = span_of(event)
            events.append({**event, "start": start, "end": end})
    if not events:
        return None
    events.sort(key=lambda e: e["start"])
    today = datetime.fromtimestamp(now).date()
    begins = BEGINS * 60  # owner, 2026-11-14: "now" only once it is on in the game (~06:00), "next" until then
    going = next((e for e in events if e["start"] + begins <= now < e["end"]), None)
    coming = next((e for e in events if e["start"] + begins > now), None)
    if going:
        label = [(_say(lang, "Evento agora: ", "Event now: "), GREY), (going["nome"], ORANGE),
                 (_say(lang, " · até ", " · until ") + f"{date.fromisoformat(going['fim']):%d/%m}", None)]
    elif coming:
        label = [(_say(lang, "Próximo evento: ", "Next event: "), GREY), (coming["nome"], ORANGE), (f" · {_days(coming)}", None)]
    else:
        label = [(_say(lang, "Sem eventos marcados", "No events scheduled"), GREY)]
    keys = sorted(m["mes"] for m in months if m.get("eventos"))
    shown = []
    for key in [k for k in keys if k >= f"{today:%Y-%m}"] or keys[-1:]:
        first = date.fromisoformat(key + "-01")
        last = (first + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        weeks, day = [], first - timedelta(days=first.weekday())
        while day <= last:
            week = []
            for _ in range(7):
                if first <= day <= last:
                    found = [e for e in events if e["inicio"] <= day.isoformat() <= e["fim"]]
                    week.append({"day": day.day, "today": day == today, "past": day < today,
                                 "events": [{"name": e["nome"], "when": _days(e),
                                             "effects": [effect_text(line, lang) for line in e.get("efeitos") or []]}
                                            for e in found]})
                else:
                    week.append(None)
                day += timedelta(days=1)
            weeks.append(week)
        shown.append({"title": f"{MONTH_NAMES[lang if lang in MONTH_NAMES else 'en'][first.month - 1]} {first.year}", "weeks": weeks})
    return {"label": label, "months": shown,
            "weekdays": _say(lang, "Seg Ter Qua Qui Sex Sáb Dom", "Mon Tue Wed Thu Fri Sat Sun").split()}


def board_view(snapshot: dict | None, stats: dict | None, now: float, doing: dict | None = None,
               history: list[dict] | None = None, lang: str = "pt", switches: dict | None = None,
               account: dict | None = None, videos: bool = True, coins_log: list[dict] | None = None,
               xp_lines: list[dict] | None = None) -> dict | None:
    """Everything the window shows for one moment (None while there is nothing read yet). ``switches`` and
    ``account`` (D-104) leave out of the timeline what the client turned off."""
    if not snapshot:
        return None
    shortened = (stats or {}).get("shortened") or {}
    tips = daily_tips(snapshot.get("daily"), lang)
    daily = [(kind, text, colour, tips.get(which, []))
             for which, kind, text, colour in _daily_parts(snapshot.get("daily") or {}, now, lang)]
    return {"clubs": [club_view(c, now, shortened) for c in snapshot["clubs"]],
            "account": account_view(snapshot, stats, now, coins_log), "next": next_check(snapshot, now),
            "doing": doing_view(snapshot, doing, now),
            "daily": [piece for piece in daily if piece[0] != "waiting"],  # the new day is on the timeline
            "event": calendar_view(snapshot.get("calendar"), now, lang),
            "inventory": inventory_view(snapshot.get("inventory"), now, lang),
            "xp": xp_view(snapshot.get("xp"), xp_lines, now, lang),
            "timeline": {"future": future_view(snapshot, now, switches, account, videos), "past": past_view(history or []),
                         "now": (doing or {}).get("text") or ""}}
