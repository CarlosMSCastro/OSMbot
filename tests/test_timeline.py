import pytest

from osmbot.board import timeline
from osmbot.board.timeline import action, add, future_view, past_view


@pytest.fixture(autouse=True)
def _four_friendlies(monkeypatch):
    """Written with 4 friendlies a round (the old default); the default itself (1, D-124) is in test_settings.py."""
    from osmbot import settings

    monkeypatch.setattr(settings, "FRIENDLIES_DEFAULT", 4)
    monkeypatch.setattr(timeline, "FRIENDLIES_DEFAULT", 4)

NOW = 1_000_000.0


def test_only_the_bots_actions_go_to_the_past():
    assert action("Loja: vídeo 3")["kind"] == "shop"
    assert action("Haaland: recolhido (1, +1)")["names"] == ["Haaland"]
    assert action("Haaland (ATA, 25 anos, rating 99): a treinar (1)")["kind"] == "train"
    assert action("Médico: Clube A pôs Jogador 3 no médico (8 h)") == {"kind": "match", "title": "Médico",
                                                                       "sub": "Clube A pôs Jogador 3 no médico (8 h)"}
    assert action("Clube A: campo: melhoria iniciada")["title"] == "Estádio: campo a subir"
    for noise in ("Clube A: 0 para recolher", "Próxima verificação: loja reabre em 0h20", "! Clube A: 1 slot(s) de venda livre(s)",
                  "Amigável: Clube A contra Clube B falhou (500)", "Vídeos: erro (x); volto a tentar", "Bot ligado"):
        assert action(noise) is None
    assert action("Patrocinador: Ferro & Cia (10 rondas)")  # a name with "erro" inside is not a failure
    assert action("Poupança: Clube A depositou 1,2 M antes do jogo (poupança 6,2 M)") == {
        "kind": "savings", "title": "Depósito na poupança", "sub": "Clube A · 1,2 M"}
    assert action("Poupança: Clube A depósito falhou (500)") is None
    assert action("Haaland (ATA, 25 anos, rating 99): a treinar (200) · previsão 12 · 2.º treino na jornada")["names"] == ["Haaland"]


def test_runs_of_the_same_thing_are_one_entry_and_newest_comes_first():
    history: list[dict] = []
    for second, line in ((0, "Loja: vídeo 1"), (30, "Loja: vídeo 2"), (60, "Loja: vídeo 3"),
                         (100, "Haaland: recolhido (1, +1)"), (110, "de Jong: recolhido (1, +1)"),
                         (5000, "Loja: vídeo 1")):
        add(history, NOW + second, line)
    rows = past_view(history)
    assert [r["title"] for r in rows] == ["Vídeos da loja", "Treinos recolhidos", "Vídeos da loja ×3"]
    assert rows[1]["sub"] == "Haaland, de Jong"


def test_the_future_soonest_first_with_the_club_and_what_is_due_now():
    snapshot = {
        "ads": {"shop": {"open": True}, "training": {"reopen": NOW + 3600}},
        "daily": {"login": {"renews": NOW + 8 * 3600}},
        "clubs": [{"name": "Clube A", "match": NOW + 6 * 3600,
                   "next": {"opponent": "Clube B", "side": "A", "cup": False},
                   "prep": {"steps": [("Amigáveis (3)", True, None), ("Análise", True, None)]},
                   "trainings": [{"name": "J1", "finish": NOW + 1800, "claimed": False},
                                 {"name": "J2", "finish": NOW + 1830, "claimed": False},
                                 {"name": "J3", "finish": NOW - 10, "claimed": False}],
                   "stadium": {"parts": [("Campo", 1, 3, NOW + 9 * 3600)]},
                   "injured": [{"name": "J4", "until": NOW + 7200}]}],
    }
    rows = future_view(snapshot, NOW)
    titles = [(r["left"], r["title"], r["club"]) for r in rows]
    assert titles[:2] == [("já", "Recolher treino J3", 0), ("já", "Vídeos da loja", None)]
    assert ("0h30", "Treino J1, J2", 0) in titles  # same minute: one line
    assert ("2h00", "Amigáveis", 0) in titles  # the 4th friendly 4 h before the match; the analysis is done
    assert ("6h00", "Clube A vs Clube B", 0) in titles and rows[[t[1] for t in titles].index("Clube A vs Clube B")]["sub"] == "jogo · fora"
    assert rows[[t[1] for t in titles].index("Clube A vs Clube B")]["icon"] == "ball"  # a club's match: the football
    assert ("2h00", "Médico: J4", 0) in titles and ("9h00", "Campo Clube A", 0) in titles
    assert [r["ts"] for r in rows] == sorted(r["ts"] for r in rows)


def test_each_kind_of_event_has_its_icon_in_the_timeline():
    from osmbot.board.timeline import icon_of

    assert [icon_of({"kind": k, "title": t}) for k, t in (("shop", ""), ("money", ""), ("collect", ""), ("stadium", ""),
                                                          ("reward", ""), ("match", "Médico"), ("match", "Advogado"),
                                                          ("match", "Amigável"))] == \
        ["coins", "funds", "training", "stadium", "missions", "cross", "card", ""]


def test_the_next_friendly_and_the_analysis_in_the_timeline():
    def rows(played, analysed, match_in):
        snapshot = {"clubs": [{"name": "A", "match": NOW + match_in,
                               "prep": {"steps": [(f"Amigáveis ({played})", played >= 1, None), ("Análise", analysed, None)]}}]}
        return [(r["left"], r["title"]) for r in future_view(snapshot, NOW) if r["title"] != "A vs ?" and r.get("club") == 0]

    assert ("4h00", "Amigáveis") in rows(0, True, 20 * 3600) and ("18h00", "Análise") in rows(0, False, 20 * 3600)
    assert ("já", "Amigáveis") in rows(1, True, 10 * 3600)  # the 2nd was due 2 h ago
    assert ("2h00", "Amigáveis") in rows(3, False, 6 * 3600) and ("4h00", "Análise") in rows(3, False, 6 * 3600)
    assert not [t for _, t in rows(4, True, 6 * 3600) if "Amig" in t]


def test_what_a_switch_turned_off_leaves_the_timeline():
    """D-104 (owner, 2026-11-19): friendlies, analysis, doctor and videos turned off are not shown; the game's own
    things (the match, a training ending) stay."""
    snapshot = {"ads": {"shop": {"open": True}},
                "clubs": [{"name": "A", "key": "1_2", "match": NOW + 20 * 3600,
                           "prep": {"steps": [("Amigáveis (0)", False, None), ("Análise", False, None)]},
                           "trainings": [{"name": "J1", "finish": NOW + 1800, "claimed": False}],
                           "injured": [{"name": "J4", "until": NOW + 7200}]}]}

    def titles(switches=None, account=None):
        return {r["title"] for r in future_view(snapshot, NOW, switches, account)}

    everything = titles()
    assert {"Amigáveis", "Análise", "Médico: J4", "Vídeos da loja"} <= everything
    off = titles({"1_2": {"automacoes": {"amigavel": False, "analise": False, "medico": False}}}, {"videos": False})
    assert not off & {"Amigáveis", "Análise", "Médico: J4", "Vídeos da loja"}
    assert {"Treino J1", "Jogo A"} <= off
    assert "Amigáveis" not in titles({"1_2": {"ativo": False}})  # a club turned off: the bot does nothing in it


def test_videos_can_leave_the_timeline_while_the_bot_still_tries_them():
    """Ver → Vídeos na timeline off (owner, 2026-11-19): the videos are not shown, the rest is."""
    snapshot = {"ads": {"shop": {"open": True}, "training": {"reopen": NOW + 600}},
                "clubs": [{"name": "A", "trainings": [{"name": "J1", "finish": NOW + 1800, "claimed": False}]}]}
    assert {"Vídeos da loja", "Acelerar treinos"} <= {r["title"] for r in future_view(snapshot, NOW)}
    assert {r["title"] for r in future_view(snapshot, NOW, videos=False)} == {"Treino J1"}
