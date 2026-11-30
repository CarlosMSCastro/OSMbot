from osmbot.countries import FLAG_URL, country


def test_a_countrys_league_gets_its_flag_and_name():
    assert country("Bulgaria") == {"code": "bg", "pt": "Bulgária", "en": "Bulgaria"}
    assert country("Bosnia-Herzegovina")["code"] == "ba"  # as the game writes it (2026-11-29)
    assert country("bosnia and herzegovina")["code"] == "ba"  # spaces, dashes and case do not matter
    assert country("England")["code"] == "gb-eng" and country("Belarus")["pt"] == "Bielorrússia"
    assert FLAG_URL.format(code="bg").endswith("/flags/4x3/bg.svg")


def test_no_flag_for_a_league_that_is_not_a_country():
    assert country("Winners Cup") is None and country(None) is None and country("") is None
