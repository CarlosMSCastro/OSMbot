import tomllib
from pathlib import Path

import osmbot
from osmbot.gui.view import RED, care_ring, sponsor_view, squad_view, stadium_rings
from osmbot.gui.view import BLUE, GREEN, GREY, YELLOW, account_view, board_view, club_view, daily_view, mission_ready, next_check

NOW = 1_000_000.0


def test_mission_ready_only_with_a_daily_mission_waiting():
    assert mission_ready({"daily": {"missions": {"ready": True, "day_pending": False}}})
    assert not mission_ready({"daily": {"missions": {"ready": False, "day_pending": True}}})  # a full inventory keeps it open
    assert not mission_ready({"daily": {"missions": None}}) and not mission_ready(None)


def club(**changes):
    base = {
        "name": "Clube A", "ranking": 3, "league": "Liga A", "match": NOW + 3600 * 2, "slots": (3, 4),
        "money": (9_300_000, 1_000_000), "sponsors": {"slots": 4, "revenue": 1_200_000},
        "stadium": {"parts": [("Treinos", 2, 3, NOW + 9 * 3600), ("Campo", 3, 3, None), ("Capacidade", 2, 3, None)],
                    "until": NOW + 9 * 3600},
        "trainings": [{"id": 1, "name": "Jogador 1", "pos": "ATA", "finish": NOW + 4 * 3600, "claimed": False},
                      {"id": 2, "name": "Jogador 24", "pos": "GR", "finish": NOW - 60, "claimed": False}],
        "tired": [{"id": 9, "name": "Jogador 5", "pos": "DEF", "fitness": 68}],
        "next": {"opponent": "Clube B", "rank": 4, "side": "H", "danger": True, "cup": False},
        "cup": ("quartos-de-final", "in"), "value": (2, 588_700_000, 29_435_000.0, 20, 18),
        "free_slots": 1, "sales": [{"name": "Jogador 7", "price": 166_664_480}],
        "prep": {"pct": 35, "steps": [("Amigável", True, None), ("Análise", False, NOW + 600), ("Onze", False, None)]},
        "injured": [{"name": "Jogador 3", "games": 6, "until": NOW + 3600, "ready": False}],
        "suspended": [],
    }
    base.update(changes)
    return base


def test_the_version_in_the_window_is_the_version_of_the_project():
    project = tomllib.loads((Path(__file__).parents[1] / "pyproject.toml").read_text(encoding="utf-8"))
    assert osmbot.__version__ == project["project"]["version"]


def test_the_card_header_says_the_opponent_home_or_away_and_warns_of_a_direct_rival():
    view = club_view(club(), NOW)
    assert view["subtitle"] == [("⚠ confronto direto · ", YELLOW), ("vs Clube B (4.º) (H) · em 2h00", YELLOW)]
    calm = club_view(club(next={"opponent": "Clube C", "rank": 12, "side": "A", "danger": False, "cup": True}), NOW)
    assert calm["subtitle"] == [("vs Clube C (12.º) (A) · taça · em 2h00", None)]


def test_league_cup_and_squad_value_and_one_money_line_with_the_sales():
    view = club_view(club(), NOW)
    assert view["facts"] == [("Liga", "3.º", None), ("Taça", "quartos-de-final", None)]
    assert view["squad"] == {"place": "2.º", "colour": GREEN, "total": "588,7 M", "tip": "20 jogadores · média 29,43 M",
                             "table_tip": None}
    assert view["money"] == "10,3 M"  # funds and savings together (owner, 2026-10-08)
    assert view["sales"] == ["✓ Jogador 7 vendido · +166,66 M"]
    assert view["alert"] == "1 vaga livre na lista de transferências"
    assert club_view(club(free_slots=0), NOW)["alert"] == ""
    rest = club_view(club(rest=[{"name": "Kane", "fitness": 83, "then": 79, "first": "Elche", "second": "Real Madrid"}]), NOW)
    assert rest["rest"] == ["Kane 83%: se jogar contra o Elche, chega a ~79% contra o Real Madrid"]
    assert view["alerts"] == ["1 vaga livre na lista de transferências"]  # no "à venda há" (owner, 2026-11-05)
    out = club_view(club(cup=("eliminado nos oitavos-de-final", "out"), value=None), NOW)
    assert out["facts"][1][2] == GREY and out["squad"]["total"] == "—"


def test_squad_value_place_is_green_at_the_top_red_at_the_bottom_yellow_between():
    assert [squad_view((place, 1, 1.0, 20, 18))["colour"] for place in (1, 2, 3, 15, 16, 18)] ==         [GREEN, GREEN, YELLOW, YELLOW, RED, RED]
    assert squad_view((17, 1, 1.0))["colour"] == YELLOW  # an older reading without the league size: never red


def test_sponsors_say_only_the_money_and_warn_of_an_empty_slot_on_hover():
    assert sponsor_view({"slots": 4, "revenue": 1_120_000}) == {"text": "1,12 M/ronda", "colour": None, "tip": ""}
    assert sponsor_view({"slots": 3, "revenue": 900_000}) == {"text": "⚠ 900 k/ronda", "colour": YELLOW,
                                                              "tip": "1 vaga vazia nos patrocinadores"}


def test_stadium_has_the_parts_standing_still_and_the_one_going_up_with_its_time():
    view = club_view(club(), NOW)  # the length is unknown here: only the time
    assert view["stadium"] == {"still": [("Campo 3/3", GREEN), ("Capacidade 2/3", None)],
                               "moving": [{"text": "Treinos 2/3", "left": "9h00", "done": None}]}


def test_the_part_going_up_has_a_bar_when_its_length_is_known():
    data = club()
    data["stadium"]["lengths"] = {"Treinos": 18 * 3600}
    assert club_view(data, NOW)["stadium"]["moving"] == [{"text": "Treinos 2/3", "left": "9h00", "done": 0.5}]


def test_pre_match_checklist_shows_done_waiting_and_open_points():
    prep = club_view(club(), NOW)["prep"]
    assert set(prep) == {"steps", "boosts", "late"}  # no percentage, only the marks (owner, 2026-10-09)
    assert prep["late"] is None  # no offer read: no lamp (D-103)
    assert prep["steps"] == [("done", "Amigável", "", []), ("waiting", "Análise", "0h10", []), ("open", "Onze", "", [])]
    later = club_view(club(), NOW + 700)["prep"]
    assert later["steps"][1] == ("collect", "Análise", "por levantar", [])


def test_analysis_the_game_does_not_allow_is_not_waiting_nor_to_collect():
    data = club()
    data["prep"]["steps"][1] = ("Análise", False, "treino secreto")
    data["prep"]["why"] = {"Análise": ["O adversário está em treino secreto: o jogo não deixa analisar"]}
    assert club_view(data, NOW)["prep"]["steps"][1] == (
        "blocked", "Análise", "não dá", ["O adversário está em treino secreto: o jogo não deixa analisar"])


def test_secret_training_and_training_camp_come_after_the_steps_green_when_booked():
    boosts = [{"kind": "secret", "name": "Treino secreto", "on": True, "blocked": ""},
              {"kind": "camp", "name": "Estágio", "on": False, "blocked": ""}]
    prep = club_view(club(prep={"steps": [], "boosts": boosts}), NOW)["prep"]
    assert prep["boosts"] == [{"icon": "secret", "name": "Treino secreto", "on": True, "tip": "Marcado para o próximo jogo"},
                              {"icon": "camp", "name": "Estágio", "on": False, "tip": "Não marcado"}]
    blocked = [{**boosts[1], "blocked": "You don't have a match scheduled this matchday."}]
    assert club_view(club(prep={"steps": [], "boosts": blocked}), NOW)["prep"]["boosts"][0]["tip"] == "Sem jogo nesta jornada"


def test_a_step_out_of_the_owner_s_rule_is_yellow_and_says_why():
    data = club()
    data["prep"] = {"steps": [("Banco", False, "fora da regra")], "why": {"Banco": ["Akanni 51 entra antes de Ndicka 107"]}}
    assert club_view(data, NOW)["prep"]["steps"] == [("progress", "Banco", "", ["Akanni 51 entra antes de Ndicka 107"])]


def test_injured_and_suspended_players_with_the_doctor_timer():
    view = club_view(club(), NOW)
    assert view["injured"] == [("Jogador 3 (6 jogos)", YELLOW), (" → no médico · acaba em 1h00", BLUE)]
    assert view["suspended"] == [("0", GREY)]
    assert view["tired"] == "Jogador 5 68%"
    first, ready = view["trainings"]
    assert first[2:4] == ("4h00", BLUE) and ready[2:5] == ("pronto", GREEN, 1.0)


def test_daily_rewards_and_the_accumulated_videos():
    daily = {"login": {"claimable": False, "day": 5, "renews": NOW + 3600},
             "missions": {"total": 3, "claimed": 2, "day_pending": False},
             "videos": {"count": 3, "threshold": 10, "claimable": False, "reopen": None}}
    parts, videos = daily_view(daily, NOW)
    assert parts == [("done", "Início de sessão (dia 5)", GREEN), ("progress", "Missões 2/3", YELLOW),
                     ("open", "Prémio diário", GREY), ("waiting", "Novo dia em 1h00", BLUE)]
    assert videos == {"text": "3/10", "colour": None, "done": 0.3}
    assert daily_view(None, NOW) == ([], None)


def test_the_bottom_panel_has_the_coins_gain_and_the_timers():
    snap = {"coins": 2586, "clubs": [club()], "ads": {"shop": {"open": False, "reopen": NOW + 1800},
                                                      "training": {"open": True}, "money": {"open": False}},
            "daily": {"videos": {"count": 0, "threshold": 10, "claimable": False, "reopen": NOW + 600}}}
    account = account_view(snap, {"start": NOW - 600, "shop_coins": 12}, NOW)
    assert account["coins"] == "2 586" and account["jump"] == "+12"
    assert account["since"] == "desde que o bot foi ligado (0h10)"
    assert account["timers"] == [("Vídeos da loja", "◷ em 0h30", BLUE), ("Acelerar treinos", "● disponível", GREEN),
                                 ("Vídeos de dinheiro", "—", GREY), ("Reward cumulativo", "0/10 · reabre em 0h10", None)]
    stopped = account_view(snap, None, NOW)
    assert stopped["jump"] == "" and stopped["since"] == ""


def test_the_status_bar_says_only_the_next_thing_and_nothing_before_the_first_read():
    snap = {"coins": 1, "clubs": [club()], "ads": {"shop": {"open": False, "reopen": NOW + 1800}}}
    assert next_check(snap, NOW) == "próximo: treino por recolher em 0h00"
    assert board_view(None, None, NOW) is None
    assert [c["name"] for c in board_view(snap, None, NOW)["clubs"]] == ["Clube A"]


def test_a_club_read_without_the_extras_still_shows():
    bare = {k: v for k, v in club().items() if k not in ("next", "cup", "value", "free_slots", "sales", "prep",
                                                         "injured", "suspended")}
    view = club_view(bare, NOW)
    assert view["subtitle"] == [("Liga A · em 2h00", GREY)] and view["facts"][1][1] == "—"
    assert view["injured"] == [("0", GREY)] and view["prep"]["steps"] == []


def test_the_coins_gain_counts_only_the_shop_videos_never_what_the_owner_spends():
    from osmbot.gui.view import account_view

    snap = {"coins": 2400, "ads": {}, "daily": {}}  # the owner spent 200 since the start
    assert account_view(snap, {"start": NOW - 600, "coins0": 2600, "shop_coins": 9}, NOW)["jump"] == "+9"
    assert account_view(snap, {"start": NOW - 600}, NOW)["jump"] == "+0"


def _game(shop=False, training=False, money=False, trainings=None):
    from datetime import datetime  # noqa: F401 (used by the callers' expected times)

    a = club(name="Clube A", money=(0, 5_000_000), trainings=trainings if trainings is not None else [
        {"id": 1, "name": "Jogador 1", "pos": "ATA", "finish": NOW + 5 * 3600, "claimed": False},
        {"id": 2, "name": "Jogador 2", "pos": "GR", "finish": NOW + 4 * 3600, "claimed": False}])
    b = club(name="Clube B", money=(0, 9_000_000), trainings=[])
    return {"clubs": [a, b], "ads": {"shop": {"open": shop}, "training": {"open": training}, "money": {"open": money}}}


def test_now_and_next_during_a_burst_of_shop_videos():
    from osmbot.gui.view import doing_view

    game = _game(shop=True, training=True)
    assert doing_view(game, {"text": "vídeo da loja 8/9", "kind": "shop", "count": 8}, NOW) == \
        "agora: vídeo da loja 8/9 · a seguir: vídeo da loja 9/9"
    assert doing_view(game, {"text": "vídeo da loja 9/9", "kind": "shop", "count": 9}, NOW) == \
        "agora: vídeo da loja 9/9 · a seguir: vídeo de treino Jogador 1 (Clube A)"


def test_the_next_training_video_goes_to_the_one_with_most_time_left_after_this_one():
    from osmbot.gui.view import doing_view

    game = _game(training=True)
    now = {"text": "vídeo de treino Jogador 1 (Clube A)", "kind": "training", "count": 1, "session": 1}
    assert doing_view(game, now, NOW) == "agora: vídeo de treino Jogador 1 (Clube A) · a seguir: vídeo de treino Jogador 2 (Clube A)"


def test_after_the_videos_it_names_what_it_waits_for():
    from datetime import datetime

    from osmbot.gui.view import doing_view

    game = _game()
    at = f"{datetime.fromtimestamp(NOW + 4 * 3600):%H:%M}"
    assert doing_view(game, {"text": "à espera"}, NOW) == f"agora: à espera · a seguir: recolher treino Jogador 2 (Clube A) às {at}"
    money = _game(money=True)
    assert doing_view(money, {"text": "estádio"}, NOW) == "agora: estádio · a seguir: vídeo de dinheiro (Clube B)"
    assert doing_view(money, {"text": "à espera"}, NOW).startswith("agora: à espera · a seguir: recolher treino")
    assert doing_view(game, None, NOW) == ""


def test_stadium_rings_say_which_part_goes_up_and_the_level_of_the_others():
    rings = stadium_rings({"parts": [("Treinos", 3, 3, None), ("Capacidade", 0, 3, None), ("Campo", 1, 3, NOW + 9 * 3600)],
                           "lengths": {"Campo": 18 * 3600}}, NOW)
    assert [(r["name"], r["level"], r["state"], r["left"]) for r in rings] == [
        ("Treinos", "3/3", "top", "no máximo"), ("Capacidade", "0/3", "still", "parado"), ("Campo", "1/3", "moving", "9h00")]
    assert rings[2]["done"] == 0.5


def test_doctor_and_lawyer_rings():
    assert care_ring("Médico", [], NOW)["state"] == "none"
    working = care_ring("Médico", [{"name": "J3", "games": 2, "until": NOW + 3600}], NOW)
    assert (working["state"], working["centre"], working["name"]) == ("working", "1h00", "J3") and working["done"] == 7 / 8
    event = care_ring("Médico", [{"name": "J3", "games": 2, "until": NOW + 3600, "length": 3 * 3600}], NOW)
    assert round(event["done"], 3) == round(2 / 3, 3)  # a 3 h case of the Super Staff: drawn against its own length, not 8 h
    assert care_ring("Médico", [{"name": "J3", "games": 2, "ready": True}], NOW)["centre"] == "pronto"
    assert care_ring("Médico", [{"name": "J3", "games": 4}, {"name": "J5", "games": 1}], NOW)["name"] == "J3 +1"
    one = care_ring("Advogado", [{"name": "J8", "games": 1}], NOW, lawyer=True)
    assert (one["state"], one["sub"]) == ("blocked", "1 jogo · não dá")  # the game refuses a 1-game suspension
    assert care_ring("Advogado", [{"name": "J8", "games": 3}], NOW, lawyer=True)["state"] == "waiting"


def test_daily_hover_texts():
    from osmbot.gui.view import daily_tips

    daily = {"login": {"claimable": False, "day": 21, "renews": NOW + 10 * 3600, "today": {"type": 1, "value": 5}},
             "missions": {"total": 3, "claimed": 1, "day_pending": False, "today": 2,
                          "dailies": [{"text": "Train any player", "progress": 2, "goal": 2, "claimed": True},
                                      {"text": "Spend Club Funds", "progress": 10, "goal": 5_000_000, "claimed": False}],
                          "week": [{"day": 2, "prize": {"type": 15, "value": 2}, "claimed": False},
                                   {"day": 3, "prize": {"type": 8, "value": 3_000_000}, "claimed": False}]}}
    tips = daily_tips(daily)
    assert tips["login"] == [("coins", "Hoje: 5 boss coins", None)]
    assert tips["missions"] == [("done", "Treinar um jogador (2/2)", None), ("progress", "Gastar fundos do clube (0 M/5 M)", None)]
    assert tips["day"] == [("missions", "Hoje: 2 de energia (depois das 3 missões)", None),
                           ("funds", "Amanhã: pacote de 3 M de fundos", GREY)]
    assert daily_tips(daily, "en")["missions"][0] == ("done", "Train any player (2/2)", None)
    daily["missions"]["today"] = 1  # the week's day 1: the game lists no prize for it
    assert daily_tips(daily)["day"] == [(None, "Sem prémio do dia", GREY), ("missions", "Amanhã: 2 de energia", GREY)]
    pieces = board_view({"clubs": [], "coins": 1, "ads": {}, "daily": daily}, None, NOW)["daily"]
    assert [p[3][0][1] for p in pieces] == ["Hoje: 5 boss coins", "Treinar um jogador (2/2)", "Sem prémio do dia"]


def test_events_calendar_for_the_top_bar():
    from datetime import datetime

    from osmbot.gui.view import ORANGE, calendar_view

    months = [{"mes": "2026-10", "eventos": [
        {"inicio": "2026-10-10", "fim": "2026-10-11", "nome": "Transfer Madness", "efeitos": ["Possible to put up to 6 players on transfer list"]},
        {"inicio": "2026-10-14", "fim": "2026-10-14", "nome": "Super Staff", "efeitos": ["Faster Analyst: 15min to bring a report"]}]}]
    now = datetime(2026, 10, 12, 20).timestamp()
    view = calendar_view(months, now)
    assert view["label"] == [("Próximo evento: ", GREY), ("Super Staff", ORANGE), (" · 14/10", None)]
    month, = view["months"]
    assert month["title"] == "Outubro 2026" and len(month["weeks"]) == 5  # 1 Oct is a Thursday, 31 a Saturday
    assert month["weeks"][0][:3] == [None, None, None] and month["weeks"][0][3]["day"] == 1
    cells = {c["day"]: c for week in month["weeks"] for c in week if c}
    assert len(cells) == 31 and cells[12]["today"] and cells[10]["past"]
    assert cells[10]["events"] == [{"name": "Transfer Madness", "when": "10–11/10", "effects": ["Até 6 jogadores na lista de transferências"]}]
    assert cells[13]["events"] == []
    during = calendar_view(months, datetime(2026, 10, 14, 9).timestamp(), "en")
    assert during["label"][0] == ("Event now: ", GREY) and during["months"][0]["title"] == "October 2026"
    early = calendar_view(months, datetime(2026, 10, 14, 2).timestamp())  # same day, before the game turns it on
    assert early["label"][:2] == [("Próximo evento: ", GREY), ("Super Staff", ORANGE)]
    assert calendar_view(None, now) is None


def test_every_effect_of_the_october_schedule_reads_in_portuguese():
    from osmbot.events.calendar import effect_text

    lines = ["Legend players will be added on Transfer List",
             "Higher Training Progression (when claiming) with every Training and Friendly",
             "Faster stadium upgrades (4H)", "More progression and faster trainings: 5H regular trainers, 4H Universal Trainer",
             "Higher sale chance and more players added by engine on each transfer round",
             "Possible to put up to 6 players on transfer list", "Faster Scout: 2H instead of 16H",
             "Faster Analyst: 15min to bring a report", "Shorter timers for Doctor and lawyer: 3H",
             "Faster trainers: Normal trainers 2H and Universal Trainer 1:30H",
             "Higher training progression, when claiming results, for old players",
             "Faster training: 2H normal trainers and 1:30H Universal Trainer", "Scouted players less expensive",
             "Extra Training Progression with every Friendly", "Shorter timers when upgrading your stadium (4H)",
             "Training timers: 4H normal trainers and 3H Universal Trainer",
             "Extreme Training Progression (when claiming) with every Training and Friendly",
             "Faster training: 3H normal trainers and 2H Universal Trainer"]
    for line in lines:
        assert effect_text(line) != line, line
    assert effect_text("Faster trainers: Normal trainers 2H and Universal Trainer 1:30H") == "Treinos de 2 h; treinador universal 1:30 h"
    assert effect_text("Extra Training Progression with every Friendly") == "Progressão extra de treino em cada amigável"


def test_the_circle_shows_the_strength_ours_blue_the_opponents_compared_with_ours():
    from osmbot.gui.view import rating_badge

    assert rating_badge(109) == {"text": "109", "colour": BLUE, "tip": ""}  # no hover (owner, 2026-10-15)
    assert [rating_badge(theirs, ours=108)["colour"] for theirs in (73, 107, 109, 110)] == [GREEN, YELLOW, YELLOW, RED]
    assert rating_badge(None, ours=108) is None  # unknown: no circle
    assert rating_badge(110, ours=108, estimate=True)["tip"].startswith("Estimativa antes da análise")  # owner, 2026-10-25


def test_the_place_says_champions_once_won_and_the_hover_has_the_top_3_and_the_goal():
    from osmbot.gui.view import table_view

    table = {"rows": [(1, "Clube 1", 46, False, 20, 31), (2, "Clube 2", 45, True, 20, -2), (3, "Clube 3", 43, False)],
             "goal": 4, "champion": False}  # the 3rd as in an older reading: no games and goal difference
    header, grid = table_view({"ranking": 2, "table": table})
    assert header == "2.º Campeonato" and [name for name, _ in grid["columns"]] == ["#", "Clube", "J", "DG", "Pts"]
    assert grid["rows"] == [(["1", "Clube 1", "20", "+31", "46"], False), (["2", "Clube 2", "20", "-2", "45"], True),
                            (["3", "Clube 3", "", "", "43"], False)]
    assert grid["foot"] == "Objetivo: 4.º ou acima" and grid["mark"] is None  # no round played yet: no mark
    assert table_view({"ranking": 2, "week": 20, "table": table})[1]["mark"] == "done"  # within the goal: the green tick
    assert table_view({"ranking": 5, "week": 20, "table": table})[1]["mark"] == "collect"  # below it: yellow (owner, 2026-10-15)
    assert table_view({"ranking": 5, "week": -2, "table": table})[1]["mark"] is None  # pre-season
    assert table_view({"ranking": 1, "table": {**table, "champion": True, "goal": 1}})[0] == "Campeões"
    assert table_view({"ranking": 1, "table": {**table, "goal": 1}})[1]["foot"] == "Objetivo: 1.º"
    assert table_view({"ranking": 3}) == ("3.º Campeonato", None)


def test_a_tired_starter_without_cover_says_so_and_the_sale_options_show_on_hover():
    from osmbot.gui.view import tired_view

    club = {"tired": [{"name": "Jogador 1", "pos": "DEF", "fitness": 68}, {"name": "Jogador 2", "pos": "MED", "fitness": 76}],
            "cover": {"DEF": [{"nome": "Jogador 9", "pos": "DEF", "especifica": 3, "rating": 88, "idade": 24, "preco": 9_000_000}]}}
    text, tip = tired_view(club)
    assert text == "Jogador 1 68% (sem suplente DEF) · Jogador 2 76%"
    assert tip == "SALE DEF que cabem no dinheiro:\nDC 88 · Jogador 9 (24 anos) · 9 M"  # the specific position (2026-10-20)
    assert tired_view({**club, "cover": {"DEF": []}})[1] == "Nenhum SALE DEF cabe no dinheiro"
    assert tired_view({"tired": []}) == ("", "")


def test_the_sale_line_shows_the_best_and_the_three_on_hover():
    from osmbot.gui.view import sale_view

    pick = {"pos": "DEF", "rating": 85, "nome": "S1", "idade": 26, "preco": 11_000_000, "razao": 1.1, "lucro": 14_000_000,
            "reforco": True, "fraco": "T1 79", "pechincha": True}
    deal = {**pick, "nome": "S2", "lucro": 9_000_000, "reforco": False, "fraco": None, "pechincha": False}
    assert sale_view({}) is None  # the board not read yet
    sale =sale_view({"sale": {"picks": [pick, deal], "certo": True}})
    assert (sale["player"], sale["price"], sale["profit"]) == ("DEF 85 · S1", "11 M", "lucro ~14 M")
    assert sale["tags"] == ["reforço", "pechincha"] and sale["more"] == 1  # the blue stripe (owner, 2026-10-15)
    assert sale["sale"] and not sale_view({"sale": {"picks": [{**deal, "razao": 1.7}], "certo": True}})["sale"]  # no ribbon
    theirs = sale_view({"sale": {"picks": [{**deal, "treinador": True}], "certo": True}})  # a manager's (owner, 2026-11-25)
    assert not theirs["sale"] and theirs["tags"] == ["treinador"]
    rows = sale["tip"]["rows"]
    assert rows[0][0][-1] == "reforço (> T1 79) · pechincha" and rows[1][0][-1] == "" and sale["tip"]["foot"] == "clica para ver o mercado: 2 que cabem no dinheiro"
    assert rows[0][0][5] == "1,1×" and sale["tip"]["columns"][5][0] == "× valor"  # price against value, with a comma
    winger = sale_view({"sale": {"picks": [{**pick, "especifica": 8}], "certo": True}})  # EE, not MED (owner, 2026-10-20)
    assert winger["player"] == "EE 85 · S1" and winger["tip"]["rows"][0][0][0] == "EE"
    unsure = sale_view({"sale": {"picks": [deal], "certo": False}})
    assert unsure["profit"] == "lucro ~9 M?"
    assert unsure["tip"]["foot"] == "? = esta liga não vendeu ao máximo nos últimos 3 dias · clica para ver o mercado: 1 que cabem no dinheiro"


def test_the_sale_hover_shows_five_and_the_click_the_market_by_position():  # owner, 2026-11-30
    from osmbot.gui.view import sale_view

    def pick(name: str, pos: str, player: int) -> dict:
        return {"pos": pos, "rating": 80, "nome": name, "idade": 25, "preco": 10_000_000, "razao": 1.3, "jogador": player,
                "lucro": 5_000_000, "reforco": False, "fraco": None, "pechincha": False}

    picks = [pick(f"P{i}", "DEF" if i % 2 else "ATA", i) for i in range(7)] + [{**pick("G", "GR", 9), "reforco": True, "fraco": "F 77"}]
    market = [{k: v for k, v in p.items() if k not in ("reforco", "fraco", "pechincha")} for p in picks]
    market += [{**market[0], "nome": "M", "pos": "MED", "jogador": 20, "razao": 1.1},
               {**market[0], "nome": "T", "pos": "MED", "jogador": 21, "treinador": True}]
    sale = sale_view({"sale": {"picks": picks, "mercado": market, "certo": True}})
    assert [row[0][2] for row in sale["tip"]["rows"]] == ["P0", "P1", "P2", "P3", "P4"]
    assert sale["tip"]["foot"] == "+3 · clica para ver o mercado: 10 que cabem no dinheiro"
    assert list(sale["by_pos"]) == ["Todos", "GR", "DEF", "MED", "ATA"]
    assert len(sale["by_pos"]["Todos"]["rows"]) == 10
    assert sale["by_pos"]["GR"]["rows"][0][0][-1] == "reforço (> F 77)"  # the rule's marks kept
    assert [(r[0][2], r[0][-1]) for r in sale["by_pos"]["MED"]["rows"]] == [("M", "pechincha"), ("T", "treinador")]


def test_the_sale_stripe_stays_with_no_pick_by_the_rule():  # owner, 2026-12-01: "tem que mostrar sempre"
    from osmbot.gui.view import sale_view

    row = {"pos": "DEF", "rating": 70, "nome": "C", "idade": 25, "preco": 2_000_000, "razao": 1.2, "jogador": 1,
           "valor": 1_700_000, "lucro": 0}
    sale = sale_view({"sale": {"picks": [], "mercado": [row, {**row, "pos": "ATA", "jogador": 2, "nome": "D"}], "certo": True}})
    assert (sale["player"], sale["price"], sale["profit"], sale["sale"]) == ("Nenhum SALE pela regra", "2 no mercado que cabem no dinheiro", "", False)
    assert [r[0][2] for r in sale["tip"]["rows"]] == ["C", "D"] and sale["tip"]["rows"][0][0][5] == "1,2×"
    assert list(sale["by_pos"]) == ["Todos", "DEF", "ATA"]
    broke = sale_view({"sale": {"picks": [], "mercado": [], "certo": True}})
    assert broke["price"] == "Nenhum cabe no dinheiro" and broke["by_pos"] == {} and broke["tip"] is None
    assert sale_view({"sale": None})["player"] == "Mercado não lido"


def test_market_rows_are_every_affordable_listing_but_the_clubs_own():
    from osmbot.transfers.engine import market_rows

    def item(listing: int, player: int, price: float, value: float, user: int | None = None) -> dict:
        return {"id": listing, "price": price, "player": {"id": player, "name": f"J{player}", "position": 3, "value": value,
                                                          "statDef": 80, "age": 25}, "team": {"userId": user}}

    market = [item(1, 1, 9e6, 3e6), item(2, 2, 5e6, 4e6, user=7), item(3, 3, 20e6, 10e6), item(4, 4, 4e6, 4e6)]
    rows = market_rows(market, [{"id": 4}], money=10e6)
    assert [r["nome"] for r in rows] == ["J2", "J1"]  # J3 too dear, J4 ours; cheapest against value first
    assert rows[0]["treinador"] and rows[0]["lucro"] > 0 > rows[1]["lucro"]  # 3× its value: a loss, still shown


def test_squad_hover_is_the_table_by_value():
    from osmbot.gui.view import squad_view

    rows = [(1, "A", 1_032_740_000, 21, 49_178_095, True), (2, "B", 940_000_000, 22, 42_727_272, False)]
    grid = squad_view((1, 1_032_740_000, 49_178_095, 21, 20), rows)["table_tip"]
    assert [name for name, _ in grid["columns"]] == ["#", "Clube", "Valor", "Jogadores", "Média"]
    assert grid["rows"][0] == (["1", "A", "1032,74 M", "21", "49,18 M"], True) and grid["rows"][1][1] is False
    assert squad_view((1, 10, 1, 10, 20))["table_tip"] is None  # no table: the players and average only
    from osmbot.gui.view import rating_badge



def test_the_top_says_the_missions_to_do_by_hand_and_late_in_the_day_any_not_done():
    from osmbot.gui.view import _daily_parts

    buy = {"text": "Buy any player rated 90+", "progress": 1, "goal": 2, "claimed": False, "manual": True}
    train = {"text": "Train any player", "progress": 0, "goal": 2, "claimed": False, "manual": False}
    done = {**buy, "progress": 2}
    daily = {"missions": {"claimed": 1, "total": 3, "day_pending": False, "dailies": [buy, train, done]},
             "login": {"claimable": False, "day": 4, "renews": NOW + 10 * 3600}}
    todo = [p[2] for p in _daily_parts(daily, NOW) if p[2].startswith("Por fazer")]
    assert todo == ["Por fazer: Comprar um jogador com rating 90+ (1/2)"]  # the bot trains: not said yet (owner, 2026-10-25)
    late = {**daily, "login": {**daily["login"], "renews": NOW + 3600}}
    assert [p[2] for p in _daily_parts(late, NOW, "en") if p[2].startswith("To do")] == [
        "To do: Buy any player rated 90+ (1/2)", "To do: Train any player (0/2)"]


def test_stadium_rings_carry_the_cycles_of_the_level_but_not_at_the_top():
    rings = stadium_rings({"parts": [("Treinos", 3, 3, None), ("Campo", 1, 3, NOW + 9 * 3600)],
                           "cycles": {"Campo": (3, 6)}}, NOW)
    assert [r["cycles"] for r in rings] == [None, (3, 6)]


def test_the_season_s_calendar_has_a_box_per_round():
    from osmbot.gui.view import fixtures_view

    view = fixtures_view([{"week": 1, "round": 1, "kind": "liga", "cup": "", "next": False, "played": True, "opponent": "B",
                           "side": "H", "neutral": False, "score": "2-1", "result": "W"},
                          {"week": 2, "round": None, "kind": "taça", "cup": "oitavos-de-final", "next": True, "played": False,
                           "opponent": "C", "side": "A", "neutral": True},
                          {"week": 3, "round": None, "kind": "folga", "cup": "", "next": False, "played": False}], "J1/2")
    assert view["title"] == "Época · J1/2"
    assert [(c["top"], c["score"], c["colour"]) for c in view["cells"]] == [
        ("J1 · CASA", "2-1", GREEN), ("Taça oitavos · NEUTRO", "", None), ("folga", "", None)]
    assert fixtures_view([], "") is None


def test_the_season_strip_has_a_block_per_league_round_only():
    from osmbot.gui.view import GREEN, fixtures_view

    won = {"week": 1, "round": 1, "kind": "liga", "cup": "", "next": False, "played": True, "opponent": "A", "side": "H",
           "score": "1-0", "result": "W"}
    next_one = {"week": 3, "round": 2, "kind": "liga", "cup": "", "next": True, "played": False, "opponent": "B", "side": "A"}
    cup = {"week": 2, "round": None, "kind": "taça", "cup": "final", "next": False, "played": True, "opponent": "C", "side": "H",
           "score": "2-0", "result": "W"}
    assert fixtures_view([won, cup, next_one], "J1/2")["strip"] == [{"colour": GREEN, "next": False}, {"colour": None, "next": True}]


def test_the_eleven_on_the_pitch_has_the_attack_on_top_with_the_rating_and_the_tired():
    from osmbot.gui.view import GREEN, RED, YELLOW, eleven_view

    def player(lineup, position, spot, rating, fitness=100):
        return {"name": f"P{lineup}", "lineup": lineup, "position": position, "specificPosition": spot, "statAtt": rating,
                "statDef": rating, "statOvr": rating, "fitness": fitness}

    assert eleven_view(None) is None
    squad = [player(1, 4, 6, 80)] + [player(n, 3, 3, 100) for n in (2, 3, 4, 5)] + [player(n, 2, 2, 100) for n in (6, 7, 8)]
    squad += [player(9, 1, 8, 110), player(10, 1, 4, 100, fitness=76), player(11, 1, 11, 90)]
    view = eleven_view(squad)
    assert view["title"] == "4-3-3 · média 98"
    assert [len(line) for line in view["lines"]] == [3, 3, 4, 1]
    attack = view["lines"][0]
    assert [(p["name"], p["place"], p["colour"], p["fitness"]) for p in attack] == [
        ("P9", "EE", GREEN, None), ("P10", "PL", GREEN, 76), ("P11", "ED", YELLOW, None)]
    assert view["lines"][-1][0]["colour"] == RED  # 18 below the average


def test_the_mco_and_the_mcd_stand_apart_from_the_midfield():  # owner, 2026-11-02
    from osmbot.gui.view import eleven_view, pitch_spots

    def midfield(*spots):
        squad = [{"name": f"P{n}", "lineup": n, "position": 2, "specificPosition": spot, "statAtt": 90, "statDef": 90,
                  "statOvr": 90, "fitness": 100} for n, spot in enumerate(spots, 6)]
        return [(across, depth, p["place"]) for across, depth, p in pitch_spots(eleven_view(squad)["lines"][0])]

    assert sorted(midfield(2, 1, 2)) == [(0.25, 0, "MC"), (0.5, 1, "MCO"), (0.75, 0, "MC")]  # 4-3-3 A
    assert sorted(midfield(2, 5, 2)) == [(0.25, 0, "MC"), (0.5, -1, "MCD"), (0.75, 0, "MC")]  # 4-3-3 B
    assert sorted(midfield(2, 5, 2, 1)) == [(0.25, 0, "MC"), (0.5, -1, "MCD"), (0.5, 1, "MCO"), (0.75, 0, "MC")]  # diamond


def test_the_opponents_eleven_says_which_match_it_is_and_what_is_missing():
    from osmbot.gui.view import rival_eleven_view

    players = [{"name": f"P{n}", "lineup": n, "position": 4 if n == 1 else 3 if n <= 5 else 2 if n <= 8 else 1,
                "statDef": 80, "statOvr": 80, "statAtt": 80, "sub": n == 9} for n in range(1, 11)]
    view = rival_eleven_view({"players": players, "estimate": True, "week": 12, "skipped": [13]})
    assert view["title"] == "Provável: J12 (J13 poupou) · 4-3-2 · média 80 · falta 1"
    assert view["lines"][0][0]["sub"] and not view["lines"][0][1].get("sub")
    assert rival_eleven_view({"players": players, "estimate": False})["title"].startswith("Onze dele · ")
    assert rival_eleven_view(None) is None


def test_two_midfielders_one_step_apart_in_the_middle_stand_side_by_side():
    from osmbot.gui.view import pitch_spots

    two = [{"place": "MC"}, {"place": "MCO"}]  # a 4-2-4 (owner, 2026-11-03: on top of each other)
    (x1, d1, _), (x2, d2, _) = sorted(pitch_spots(two), key=lambda s: s[0])
    assert x2 - x1 >= 0.3 and (d1, d2) == (0, 1)
    diamond = [{"place": "MCD"}, {"place": "MC"}, {"place": "MC"}, {"place": "MCO"}]  # untouched
    assert sorted((round(x, 2), d) for x, d, _ in pitch_spots(diamond)) == [(0.25, 0), (0.5, -1), (0.5, 1), (0.75, 0)]


def test_with_the_formation_each_player_stands_and_is_named_by_his_place():
    from osmbot.board.info import formation_slots
    from osmbot.gui.view import eleven_view, pitch_spots

    # owner, 2026-11-03: a 4-4-2 A read as "DD, DC, DE, DC" and "MC, MCD, MC, MC" (the players' own positions)
    own = {1: 6, 2: 12, 3: 3, 4: 9, 5: 3, 6: 5, 7: 2, 8: 2, 9: 2, 10: 4, 11: 4}
    squad = [{"name": f"P{n}", "lineup": n, "position": 4 if n == 1 else 3 if n <= 5 else 2 if n <= 9 else 1,
              "specificPosition": spot, "statAtt": 80, "statDef": 80, "statOvr": 80} for n, spot in own.items()]
    view = eleven_view(squad, slots=formation_slots(442, "A"), shape="4-4-2 A")
    assert view["title"] == "4-4-2 A · média 80"
    assert [[p["place"] for p in line] for line in view["lines"]] == [
        ["PL", "PL"], ["ME", "MC", "MC", "MD"], ["DE", "DC", "DC", "DD"], ["GR"]]
    assert {d for _, d, _ in pitch_spots(view["lines"][1])} == {0}  # nobody dropped behind: a flat four
    # a 4-5-1 A: the MCD in the middle, behind, the four others where they were
    mids = [{"place": p} for p in ("ME", "MC", "MCD", "MC", "MD")]
    assert sorted((round(x, 3), d) for x, d, _ in pitch_spots(mids)) == [(0.125, 0), (0.375, 0), (0.5, -1), (0.625, 0), (0.875, 0)]


def test_the_end_of_the_season_shows_the_trophies_and_the_winners_cup_ticket():
    from datetime import datetime

    from osmbot.gui.view import season_end_view

    expires = datetime(2026, 11, 13, 20, 9).timestamp()
    entry = {"week": 1, "round": None, "cup": "", "next": False, "played": True, "key": "b", "logo": None, "side": "H",
             "neutral": False, "result": "W"}
    final = {**entry, "week": 2, "kind": "taça", "cup": "Final", "score": "2-1", "opponent": "Clube B"}
    ended = club(next=None, match=None, ranking=1, round=(38, 38), cup=("vencedor", "won"), ticket={"expires": expires},
                 table={"rows": [(1, "Clube A", 111, True, 38, 90), (2, "Clube B", 109, False, 38, 70)]},
                 fixtures=[{**entry, "round": 1, "kind": "liga", "score": "3-0", "opponent": "Clube C"}, final])
    view = club_view(ended, NOW)
    assert view["season_end"] == {
        "rows": [{"icon": "league", "title": "Campeão da liga", "note": "1.º · 111 pontos"},
                 {"icon": "cup", "title": "Vencedor da taça", "note": "final 2-1 vs Clube B"}],
        "ticket": {"title": "Taça dos Vencedores", "expires": "expira a 13/11 às 20:09"}}
    assert not any("Bilhete" in line for line in view["reminders"])  # the column says it
    third = season_end_view(club(next=None, round=(38, 38), cup=("eliminado nos oitavos-de-final", "out")), NOW)
    assert third["rows"] == [{"icon": "league_empty", "title": "Liga", "note": "3.º"},
                             {"icon": "cup_empty", "title": "Taça", "note": "Eliminado nos oitavos-de-final"}]
    assert third["ticket"] is None
    assert season_end_view(club(round=(37, 38)), NOW) is None  # the season goes on
    assert season_end_view(club(next=None, round=(38, 38), cup=("final", "in")), NOW) is None  # the cup final is still to come
    assert season_end_view(club(next=None, round=(38, 38), cup=("vencedor", "won"), ticket={"expires": NOW - 1}), NOW)["ticket"] is None


def test_the_ticket_is_a_reminder_once_the_new_season_has_begun():
    from datetime import datetime

    expires = datetime(2026, 11, 13, 20, 9).timestamp()
    view = club_view(club(round=(1, 38), ticket={"expires": expires}), NOW)
    assert view["season_end"] is None
    assert view["reminders"][-1] == "Bilhete para a Taça dos Vencedores: expira a 13/11 às 20:09 (participar no jogo)"


def test_a_club_s_ticket_is_the_one_on_its_slot_not_used_and_not_expired():
    from osmbot.game.dashboard import club_ticket

    tickets = [{"rewardedOnTeamSlotIndex": 1, "team": {"name": "Outro"}, "claimedAt": None, "expiresAt": NOW + 10},
               {"rewardedOnTeamSlotIndex": 0, "team": {"name": "Clube A"}, "claimedAt": None, "expiresAt": NOW + 99}]
    assert club_ticket(tickets, "0", "Clube A", NOW) == {"expires": NOW + 99}
    assert club_ticket(tickets, "2", "Clube C", NOW) is None
    assert club_ticket([{**tickets[1], "claimedAt": NOW}], "0", "Clube A", NOW) is None
    assert club_ticket([{**tickets[1], "expiresAt": NOW - 1}], "0", "Clube A", NOW) is None
    assert club_ticket({"error": "x"}, "0", "Clube A", NOW) is None


def test_the_winners_cup_card_says_group_and_play_off_with_its_emblem():
    wc = club_view(club(winners=True, group="C", ranking=4, cup=("fase de grupos", "none"),
                        next={"opponent": "Clube B", "rank": 3, "side": "A", "danger": False, "cup": True}), NOW)
    assert wc["competition"] == "winners" and wc["header"] == "4.º Grupo C"
    assert [name for name, _, _ in wc["facts"]][:2] == ["Grupo", "Playoff"]
    assert wc["match"]["tag"] == "FORA · PLAYOFF"
    normal = club_view(club(), NOW)
    assert normal["competition"] is None and [name for name, _, _ in normal["facts"]][:2] == ["Liga", "Taça"]


def test_one_club_read_again_replaces_only_that_club():
    from osmbot.gui.view import merge_club
    board = {"read_at": 5, "coins": 10, "clubs": [{"name": "A", "slots": (2, 4)}, {"name": "B", "slots": (1, 4)}]}
    merged = merge_club(board, {"name": "A", "slots": (4, 4)})
    assert merged["clubs"] == [{"name": "A", "slots": (4, 4)}, {"name": "B", "slots": (1, 4)}]
    assert merged["read_at"] == 5 and merged["coins"] == 10 and board["clubs"][0]["slots"] == (2, 4)
    assert merge_club(None, {"name": "A"}) is None


def test_a_club_read_again_on_its_own_outlives_an_older_full_reading():
    """Owner, 2026-11-11: the hovered club turned green and at once back to yellow (the bot's older full reading won)."""
    from osmbot.gui.view import merge_club, newest
    window = {"read_at": 100, "clubs": [{"name": "A", "read_at": 100, "step": "old"}, {"name": "B", "read_at": 100}]}
    hovered = merge_club(window, {"name": "A", "read_at": 300, "step": "new"})
    bot = {"read_at": 200, "clubs": [{"name": "A", "read_at": 200, "step": "old"}, {"name": "B", "read_at": 200}]}
    shown = newest(bot, hovered)
    assert shown["read_at"] == 200 and [c["read_at"] for c in shown["clubs"]] == [300, 200]
    assert shown["clubs"][0]["step"] == "new" and bot["clubs"][0]["step"] == "old"
    later = {"read_at": 400, "clubs": [{"name": "A", "read_at": 400, "step": "newer"}, {"name": "B", "read_at": 400}]}
    assert newest(later, shown) is later  # a full reading after the hover wins whole
    assert newest(None, bot) is bot and newest(bot, None) is bot


def test_the_coins_change_is_the_net_of_the_wallet_with_a_hover_per_change():
    from osmbot.gui.view import coin_changes

    snap = {"coins": 3400, "clubs": [club()], "ads": {}, "daily": {}}
    log = [{"t": NOW - 300, "diff": -1, "parts": {"transferências": -1}, "players": ["Torres"]},
           {"t": NOW - 100, "diff": 3, "parts": {"vídeos da loja": 3}, "players": []}]
    net, rows = coin_changes(log)
    assert net == 2 and rows[0][1].endswith("+3 · +3 vídeos da loja") and rows[0][2] == GREEN
    assert rows[1][1].endswith("-1 · -1 transferências (Torres)") and rows[1][2] == "red"
    down = account_view(snap, {"start": NOW - 600}, NOW, log[:1])
    assert down["jump"] == "-1" and down["jump_colour"] == "red" and len(down["jump_tip"]) == 1
    assert account_view(snap, {"start": NOW - 600}, NOW, [])["jump"] == "+0"
    assert account_view(snap, None, NOW, [])["jump"] == ""
