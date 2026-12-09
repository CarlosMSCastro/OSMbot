import json

from osmbot.analysis import xp
from osmbot.game import xplog
from osmbot.gui.view import GREEN, RED, xp_view

TIERS = [{"level": 8, "startRange": 310000, "endRange": 379999}, {"level": 9, "startRange": 380000, "endRange": 449999},
         {"level": 10, "startRange": 450000, "endRange": 500000}]
NOW = 1_800_000_000


def line(t, result="V", human=False, bonus=(("jogo", 25),), league=None, rating=406537, club="A"):
    return {"t": t, "jogo": f"{club}{t}", "clube": club, "adversario": "B", "golos": "2-1", "resultado": result,
            "tipo": "liga", "semana": 3, "adversario_humano": human, "rating_adversario": 410000 if human else None,
            "bonus": [{"tipo": k, "valor": v} for k, v in bonus], "liga_variacao": league, "rating": rating}


def test_the_level_its_share_and_what_is_left():
    level = xp.tier(406537, TIERS)
    assert level["level"] == 9 and level["left"] == 43463 and not level["top"]
    assert 0.37 < level["fraction"] < 0.38
    assert xp.tier(460000, TIERS)["top"] and xp.tier(None, TIERS) is None


def test_a_match_moves_the_sum_of_its_bonuses_or_else_the_league_change():
    assert xp.change(line(0, bonus=(("jogo", 223), ("adversário", 7)))) == 230
    assert xp.change(line(0, bonus=(), league=-720)) == -720


def test_the_last_7_days_newest_first_with_the_sum():
    lines = [line(NOW - 8 * xp.DAY), line(NOW - 2 * xp.DAY, "D", True, (("jogo", -720),)), line(NOW - xp.DAY)]
    kept, total = xp.recent(lines, NOW)
    assert [k["t"] for k in kept] == [NOW - xp.DAY, NOW - 2 * xp.DAY] and total == -695


def test_the_top_bar_view():
    view = xp_view({"rating": 406537, "tiers": TIERS}, [line(NOW - 3600, "D", True, (("jogo", -720),))], NOW)
    assert view["level"] == 9 and view["rating"] == "406 537" and "faltam 43 463 para o nível 10" in view["title"]
    assert view["rows"][0]["value"] == "-720" and view["rows"][0]["colour"] == RED and view["foot_colour"] == RED
    assert xp_view(None, [], NOW) is None and xp_view({"rating": None, "tiers": TIERS}, [], NOW) is None


def test_averages_by_result_and_rival():
    lines = [line(1), line(2, bonus=(("jogo", 23),)), line(3, "D", True, (("jogo", -716),)), line(4, "V", True, (("jogo", 240),))]
    rows = xp.averages(lines)
    assert [(r["resultado"], r["rival"], r["media"], r["jogos"]) for r in rows] == [
        ("Vitória", "CPU", 24, 2), ("Vitória", "humano", 240, 1), ("Derrota", "humano", -716, 1)]
    assert rows[-1]["positivo"] is False


def test_one_chart_point_per_read():
    assert xp.points([line(5, rating=2), line(5, rating=2, club="C"), line(1, rating=1)]) == [(1, 1), (5, 2)]


def test_seasons_kept_and_summed():
    body = {"history": [{"timestamp": 20, "teamName": "X", "leagueTypeName": "Spain", "ranking": 1, "goal": 3,
                         "cupResult": "Winner", "hasCupWon": True, "skillRating": 6943, "userId": 5},
                        {"timestamp": 10, "teamName": "Y", "leagueName": "Armenia", "ranking": 5, "goal": 2,
                         "cupResult": "", "hasCupWon": False, "skillRating": -449}]}
    seasons = xplog.season_list(body)
    assert [s["clube"] for s in seasons] == ["Y", "X"] and "userId" not in json.dumps(seasons)
    rows = xp.season_rows(seasons, [line(15, rating=100), line(25, rating=200)])
    assert [(r["clube"], r["pontos"], r["conta"], r["cumpriu"]) for r in rows] == [("X", 6943, 200, True), ("Y", -449, 100, False)]
    assert xp.season_rows(seasons, [line(10 + 2 * xp.DAY, rating=1)])[1]["conta"] is None  # the log began after it


def test_seasons_are_saved_under_the_pc_and_read_back(tmp_path, monkeypatch):
    monkeypatch.setattr(xplog.logs, "machine", lambda: "PC1")

    class Game:
        def get(self, path):
            assert path.endswith("/api/v1.1/user/history")
            return 200, {"history": [{"timestamp": 1, "teamName": "X", "skillRating": 10}]}

    assert xplog.save_seasons(Game(), tmp_path) == 1
    assert (tmp_path / "logs" / "PC1" / "xp" / "epocas.json").exists()
    assert xplog.read_seasons(tmp_path)[0]["pontos"] == 10


def test_the_averages_leave_out_the_end_of_season_bonuses():
    last = line(9, bonus=(("jogo", 24), ("fim de época (liga)", 4041)))
    assert xp.change(last) == 4065 and xp.match_change(last) == 24
    assert xp.averages([last, line(1)])[0]["media"] == 24


def test_the_total_closes_on_the_account_with_running_leagues_and_what_is_missing():
    seasons = [{"t": 10, "clube": "A", "pontos": 1000}, {"t": 100, "clube": "B", "pontos": 500}]
    rows = xp.season_rows(seasons, [line(50, rating=700)], rating=900, running=[{"clube": "C", "saldo": -100}])
    assert [(r["clube"], r["pontos"], r["total"]) for r in rows] == [
        ("Ligas a decorrer", -100, 900), ("B", 500, 1000), ("Fora do histórico", -500, 500), ("A", 1000, 1000)]
    assert xp.season_rows(seasons)[0]["total"] is None  # without the account, no total
