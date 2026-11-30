"""Watch the game's transfer engine in one league, from reads of its transfer list (D-034). Pure: no network.

The game buys players listed by managers a few times a day ("8 times a day at random intervals", staff;
DISCOVERY.md section 6c) and, on each of those rounds, lowers a little the price of the players it listed itself
(clubs from outside the league, ``team.isForeignTeam``). So, between two reads of the list:

- a game listing that is cheaper than before = the engine went round (hypothesis to check with these records);
- a manager's listing that is gone = sold (if it shows in the league's transfers) or taken off the list.

Each change is one record: when (between which two reads), what was for sale at the read before (price, value,
age, ratings, whose), and what left. With time this says how likely a sale is per price and per % of the maximum.
"""
from __future__ import annotations

GAP = 15 * 60  # s: reads further apart than this can't place a round well; the record says so ("lacuna")
MAX_PRICE = 2.5  # the game's maximum asking price ≈ 2.5 × value (THEORY.md 7.5)
SALE_RATIO = 1.5  # the "SALE" ribbon: price <= 1.5 × value (gamesettings SaleTransferLabelRatio = 150, web code; 2026-10-12)
MAIN_STAT = {1: "statAtt", 2: "statOvr", 3: "statDef", 4: "statDef"}  # the number in bold for each position
POSITIONS = {1: "ATA", 2: "MED", 3: "DEF", 4: "GR"}
# player.rarity (the site's PlayerRarity, DISCOVERY.md section 3): recorded to measure whether an "In Form" is a good
# buy (owner, 2026-10-28; OSMPro updates point 2). 0 = a normal player: None
RARITIES = {1: "lenda", 2: "in form", 3: "evolução"}


def _row(item: dict, owner: int | None) -> dict:
    player, team = item.get("player") or {}, item.get("team") or {}
    value = player.get("value") or 0
    price = item.get("price") or 0
    return {"anuncio": item["id"], "jogador": player.get("id"), "equipa": item.get("teamId"),
            "utilizador": bool(team.get("userId")), "dono": bool(owner) and team.get("userId") == owner,
            "preco": price, "valor": value, "do_maximo": round(price / (MAX_PRICE * value), 3) if value else None,
            "idade": player.get("age"), "pos": player.get("position"), "ovr": player.get("statOvr"),
            "att": player.get("statAtt"), "def": player.get("statDef"), "desde": item.get("timeStampForSale"),
            "raridade": RARITIES.get(player.get("rarity"))}


def split(market: list[dict], owner: int | None = None) -> tuple[dict[str, int], dict[str, dict]]:
    """({game listing id: price}, {manager listing id: row}). Keys are text, to survive a JSON round trip."""
    game, people = {}, {}
    for item in market:
        if (item.get("team") or {}).get("isForeignTeam"):
            game[str(item["id"])] = item.get("price") or 0
        else:
            people[str(item["id"])] = _row(item, owner)
    return game, people


def observe(state: dict | None, market: list[dict], now: float, owner: int | None = None) -> tuple[dict, dict | None]:
    """The new state of the league and, when something changed since the last read, the record of it."""
    game, people = split(market, owner)
    new_state = {"t": now, "jogo": game, "pessoas": people}
    if not state:  # the first read only learns what is listed
        return new_state, None
    before_game, before_people = state.get("jogo") or {}, state.get("pessoas") or {}
    drops = sum(1 for key, price in game.items() if key in before_game and price < before_game[key])
    gone = [key for key in before_people if key not in people]
    if not drops and not gone:
        return new_state, None
    record = {"t": now, "antes": state.get("t"), "lacuna": now - (state.get("t") or 0) > GAP,
              "descidas": drops, "jogo_novos": sum(1 for key in game if key not in before_game),
              "jogo_saidos": sum(1 for key in before_game if key not in game),
              "a_venda": list(before_people.values()), "sairam": [before_people[key]["jogador"] for key in gone]}
    return new_state, record


def sale_rows(market: list[dict], ratio: float = SALE_RATIO, managers: bool = False) -> dict[str, dict]:
    """The game's players with the "SALE" ribbon (never a manager's: the owner buys only from the game, THEORY.md 7.6).
    ``managers``: the managers' listings too (``treinador``), for the card's buys (owner, 2026-11-25)."""
    rows = {}
    for item in market:
        player, team = item.get("player") or {}, item.get("team") or {}
        value, price = player.get("value") or 0, item.get("price") or 0
        if (team.get("userId") and not managers) or not value or price > ratio * value:
            continue
        position = player.get("position")
        rows[str(item["id"])] = {"anuncio": item["id"], "jogador": player.get("id"), "nome": player.get("name"),
                                 "pos": POSITIONS.get(position), "especifica": player.get("specificPosition"),
                                 "rating": player.get(MAIN_STAT.get(position, "statOvr")),
                                 "idade": player.get("age"), "preco": price, "valor": value,
                                 "razao": round(price / value, 2), "fora_da_liga": bool(team.get("isForeignTeam")),
                                 "desde": item.get("timeStampForSale"), "raridade": RARITIES.get(player.get("rarity")),
                                 "treinador": bool(team.get("userId"))}
    return rows


def sale_options(market: list[dict], position: str, budget: int, count: int = 3) -> list[dict]:
    """The "SALE" players of one position (ATA/MED/DEF/GR) the club can pay for, best rating first (THEORY.md 16)."""
    rows = [r for r in sale_rows(market).values() if r["pos"] == position and r["preco"] <= budget]
    return sorted(rows, key=lambda r: (-(r["rating"] or 0), r["preco"]))[:count]


BARGAIN = 1.25  # a "SALE" at no more than this × value is a bargain (owner, 2026-10-15: the game sells from ~1.19×)
BIG_SALE, BIG_SALE_SHARE = 150e6, 0.75  # above 150 M the owner asks 75 % of the maximum (THEORY.md 7.5, 2026-10-26)
FLIP_VALUE = (10e6, 60e6)  # bought to sell again at once: up to a 150 M maximum (owner, 2026-11-02, was 40 M)
BEST_FLIP = (24e6, 60e6)  # a 60-150 M maximum: what a sale slot earns per hour grows with it (DISCOVERY.md 3)
LAST_ROUNDS = 8  # the season's last league rounds: no buying only to sell again, the money must reach the eleven [S]
SELLS_AT_MAX = 2.4  # a league sale at this × value or more: the league buys at the maximum (THEORY.md 7.7)


def resale(value: float) -> float:
    """What the owner would ask for a player when listing it: the maximum (≈ 2.5 × value, a hypothesis from the
    sales of 2026-10-14), or 75 % of it above 150 M."""
    top = MAX_PRICE * value
    return BIG_SALE_SHARE * top if top > BIG_SALE else top


def sells_at_max(transfers: list[dict], now: float, days: float = 3) -> bool:
    """Whether a club of this league sold at the maximum in the last days (else the resale profit is uncertain:
    a league whose market buys only below it, DISCOVERY.md)."""
    return any(not (t.get("sourceTeam") or {}).get("isForeignTeam") and (t.get("sourceTeam") or {}).get("id")
               and t.get("value") and t.get("price", 0) >= SELLS_AT_MAX * t["value"]
               and t.get("timestamp", 0) >= now - days * 86400 for t in transfers)


def _spot(player: dict):
    """What a player is compared by: his specific position (MC is not MCO, THEORY.md 7.9), or the general one when
    the game does not say it."""
    return player.get("specificPosition") or ("pos", player.get("position"))


def _eleven(players: list[dict], listed: set[int], places: dict[int, int] | None = None) -> tuple[list, list[dict]]:
    """The eleven as it would play and the players left outside it. A starter on the transfer list, or an empty place
    of the formation (``places``: place -> specific position, ``theory.lineup.places``), counts as whoever would take
    it: the best of the rest of the squad in that specific position, available and not on the list (none: 0, the
    place is open); each of them covers one place only. ([(spot, level, text)], [the rest])."""
    from osmbot.theory.lineup import rating

    starters = [p for p in players if p.get("lineup") in range(1, 12)]
    taken = {p["lineup"] for p in starters}
    empty = [(place, spot) for place, spot in sorted((places or {}).items()) if place not in taken]
    if not starters:
        return [], []
    rest = [p for p in players if p not in starters and p["id"] not in listed and not p.get("unavailable")]
    used: set = set()

    def cover(spot, missing: str) -> tuple[int, str]:
        best = max((q for q in rest if _spot(q) == spot and q["id"] not in used), key=rating, default=None)
        if not best:
            return 0, missing
        used.add(best["id"])
        return rating(best), f"{best['name']} {rating(best)}"

    eleven = [(_spot(p), *(cover(_spot(p), f"{p['name']} à venda") if p["id"] in listed else (rating(p), f"{p['name']} {rating(p)}")))
              for p in starters]
    eleven += [(spot, *cover(spot, f"lugar {place} vazio")) for place, spot in empty]
    return eleven, [q for q in rest if q["id"] not in used]


def weak_spots(players: list[dict], listed: set[int], places: dict[int, int] | None = None) -> dict:
    """The eleven's places worth strengthening (THEORY.md 7.9): for each specific position, the weakest starter, if
    he is below the average of the eleven as it would play (``_eleven``: a listed starter or an empty place counts as
    whoever would take it). A better player of the same specific position on the bench counts as the starter: the
    starter is only resting him (owner, 2026-11-02: a goalkeeper of 50 in for one match is no place to strengthen).
    {spot: (level, text for "reforço (> …)")}."""
    from osmbot.theory.lineup import rating

    eleven, rest = _eleven(players, listed, places)
    if not eleven:
        return {}
    for spot in {place[0] for place in eleven}:
        here = [place for place in eleven if place[0] == spot]
        bench = [(spot, rating(q), f"{q['name']} {rating(q)}") for q in rest if _spot(q) == spot]
        eleven = [place for place in eleven if place[0] != spot] + sorted(here + bench, key=lambda x: -x[1])[:len(here)]
    average = sum(level for _, level, _ in eleven) / len(eleven)  # the eleven as it would play
    spots: dict = {}
    for spot, level, text in eleven:
        if spot not in spots or level < spots[spot][0]:
            spots[spot] = (level, text)
    return {spot: weak for spot, weak in spots.items() if weak[0] < average}


GOALKEEPER = 4
GENERAL = {6: 4, 3: 3, 9: 3, 12: 3, 1: 2, 2: 2, 5: 2, 7: 2, 10: 2, 4: 1, 8: 1, 11: 1}  # specific -> general position


def depth_gaps(players: list[dict], listed: set[int], places: dict[int, int] | None = None) -> dict:
    """The general positions (GR, DEF, MED, ATA) of the eleven, as it would play, with no backup (THEORY.md 7.9,
    owner 2026-10-18: by the general position, not the specific one): nobody of that position outside it, available,
    not on the list and not tired (below the yellow line). {position code: text for "suplente (…)"}. A goalkeeper is
    asked for only when fewer than 2 can play (owner, 2026-11-02): the game keeps 2 in the squad, and a tired one still
    covers the place."""
    from osmbot.theory.fitness import YELLOW_BELOW

    eleven, rest = _eleven(players, listed, places)
    needed = {spot[1] if isinstance(spot, tuple) else GENERAL.get(spot) for spot, _, _ in eleven}
    keepers = sum(1 for p in players if p.get("position") == GOALKEEPER and p["id"] not in listed and not p.get("unavailable"))

    def covered(pos: int) -> bool:
        if pos == GOALKEEPER:
            return keepers >= 2
        return any(q.get("position") == pos and q.get("fitness", 100) >= YELLOW_BELOW for q in rest)

    return {pos: f"{POSITIONS[pos]} sem suplente" for pos in sorted(needed - {None}, reverse=True) if not covered(pos)}


def market_rows(market: list[dict], players: list[dict], money: float) -> list[dict]:
    """The whole transfer list the club can pay for, to look through on the card (owner, 2026-11-30: "explorar o
    mercado"): the game's and the managers' listings at any price against their value, never the club's own, cheapest
    against their value first; each with its resale profit, as the picks."""
    squad = {p["id"] for p in players}
    rows = [{**row, "lucro": resale(row["valor"]) - row["preco"]}
            for row in sale_rows(market, ratio=float("inf"), managers=True).values()
            if row["preco"] <= money and row["jogador"] not in squad]
    return sorted(rows, key=lambda r: (r["razao"], -r["lucro"]))


def sale_picks(market: list[dict], players: list[dict], money: float, count: int = 3,
               places: dict[int, int] | None = None, rounds_left: int | None = None) -> list[dict]:
    """The game's players worth buying now (THEORY.md 7.7, owner 2026-10-15): to sell again at once, those valued
    10-60 M, and to strengthen the eleven, any that beats the weakest starter of its specific position where he is
    below the eleven's average (``reforco``, ``weak_spots``); those the club can pay for, at any price against their
    value, and also a manager's (``treinador``; owner, 2026-11-25, in place of "only SALE" of 2026-10-20), never the
    club's own; and 1 at most of a general position of the eleven with no backup (``suplente``, ``depth_gaps``), first, whatever its
    rating (owner, 2026-11-02: it used to fill the card). Then the reinforcements and those valued 24-60 M, cheapest
    against their value first, then the biggest profit. In the last ``LAST_ROUNDS`` league rounds nobody only to sell
    again. ``pechincha``: at most 1.25 × value. ``places``: the formation's places, so an empty one counts."""
    squad = {p["id"] for p in players}
    listed = {(item.get("player") or {}).get("id") for item in market  # the club's own listings, not the game's
              if not (item.get("team") or {}).get("isForeignTeam")} & squad
    spots = weak_spots(players, listed, places)
    gaps = depth_gaps(players, listed, places)
    flips = rounds_left is None or rounds_left > LAST_ROUNDS
    picks = []
    for row in sale_rows(market, ratio=float("inf"), managers=True).values():
        if row["preco"] > money or row["jogador"] in squad:
            continue
        spot = row["especifica"] or ("pos", next((k for k, v in POSITIONS.items() if v == row["pos"]), None))
        weak = spots.get(spot)
        better = bool(weak) and (row["rating"] or 0) > weak[0]
        general = next((k for k, v in POSITIONS.items() if v == row["pos"]), None)
        flip = flips and FLIP_VALUE[0] <= row["valor"] <= FLIP_VALUE[1]
        if not better and general not in gaps and not flip:
            continue
        picks.append({**row, "lucro": resale(row["valor"]) - row["preco"], "reforco": better,
                      "fraco": weak[1] if better else None, "suplente": gaps.get(general),
                      "ganho": (row["rating"] or 0) - weak[0] if better else 0, "revenda": flip,
                      "pechincha": row["razao"] <= BARGAIN})
    picks.sort(key=lambda r: (not r["suplente"],  # a backup: only the cheapest against its value
                              not r["suplente"] and not (r["reforco"] or (r["revenda"] and BEST_FLIP[0] <= r["valor"] <= BEST_FLIP[1])),
                              r["razao"], -r["lucro"]))
    kept, backup = [], False
    for pick in picks:
        if pick["suplente"] and backup:
            if not (pick["reforco"] or pick["revenda"]):
                continue
            pick = {**pick, "suplente": None}
        backup = backup or bool(pick["suplente"])
        kept.append(pick)
    return sorted(kept, key=lambda r: not r["suplente"])[:count]  # stable: the order above


def idle_money(market: list[dict], players: list[dict], money: float, rounds_left: int | None,
               places: dict[int, int] | None = None) -> str | None:
    """In the season's last rounds, money that could still reach the eleven (owner, 2026-11-02; THEORY.md 7.7): money
    left at the end is lost. The biggest upgrade of an outfield place first; a goalkeeper rested for a match is no gap."""
    if rounds_left is None or rounds_left > LAST_ROUNDS:
        return None
    upgrades = [p for p in sale_picks(market, players, money, count=len(market) or 1, places=places, rounds_left=rounds_left)
                if p["reforco"]]
    best = min(upgrades, key=lambda p: (p["pos"] == "GR", -p["ganho"]), default=None)
    if not best:
        return None
    return (f"{money / 1e6:.0f} M parados a {rounds_left} jornadas do fim: {best['nome']} {best['rating']} "
            f"por {best['preco'] / 1e6:.0f} M reforça {best['fraco']}")


def sale_changes(before: dict | None, rows: dict[str, dict], now: float) -> tuple[dict, list[dict], list[dict]]:
    """(new state, those that appeared, those that left) between two reads of the game's listings ("SALE" or all of
    them). Each keeps when it was first seen and its price then (``preco_inicial``: the game lowers its prices day by
    day, DISCOVERY.md 3); one that left says its last price. The first read only learns what is there."""
    old = before or {}
    state = {key: {**row, "visto": old.get(key, {}).get("visto", now),
                   "preco_inicial": old.get(key, {}).get("preco_inicial", row["preco"])} for key, row in rows.items()}
    if before is None:
        return state, [], []
    appeared = [state[key] for key in rows if key not in before]
    gone = [{**row, "durou": now - row["visto"]} for key, row in before.items() if key not in rows]
    return state, appeared, gone


def describe_sales(appeared: list[dict], league: str, money) -> str:
    """The log line for new "SALE" players, best first."""
    best = sorted(appeared, key=lambda r: -(r["rating"] or 0))
    shown = "; ".join(f"{r['pos']} {r['rating']} {r['nome']} ({r['idade']} anos) {money(r['preco'])}" for r in best[:5])
    more = f" e mais {len(best) - 5}" if len(best) > 5 else ""
    return f"SALE novos ({league}): {len(best)} · {shown}{more}"


def classify(record: dict, transfers: list[dict], slack: float = 120.0) -> dict:
    """Split the players that left the list into sold (seen in the league's transfers between the two reads,
    give or take ``slack`` seconds) and taken off; keeps the time of each sale."""
    start, end = (record.get("antes") or 0) - slack, record["t"] + slack
    sold = {}
    for row in transfers:
        player = (row.get("player") or {}).get("id")
        if player in record["sairam"] and start <= (row.get("timestamp") or 0) <= end:
            sold[player] = row.get("timestamp")
    return {**record, "vendidos": [{"jogador": p, "quando": t} for p, t in sold.items()],
            "retirados": [p for p in record["sairam"] if p not in sold]}


def describe(record: dict, league: str, clock) -> str:
    """The log line: when the engine went round, how many managers' players were for sale, how many sold
    (and how many of them were the owner's)."""
    listed = [r for r in record["a_venda"] if r["utilizador"]]
    sold = {s["jogador"] for s in record.get("vendidos", [])}
    mine = [r for r in listed if r["dono"]]
    mine_sold = sum(1 for r in mine if r["jogador"] in sold)
    when = f"entre {clock(record['antes'])} e {clock(record['t'])}"
    seen = "passou" if record["descidas"] else "sem descida de preços"
    return (f"Motor de transferências ({league}): {seen} {when}; vendidos {len(sold)} de {len(listed)} à venda "
            f"(teus: {mine_sold} de {len(mine)})")
