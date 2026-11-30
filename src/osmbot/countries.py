"""The country of a league, for the small flag on the club's card (owner, 2026-11-29). Pure: no network, no I/O.

``GET leagues/{L}`` has no country code, but a country's league is named after it in English ("Bulgaria", "Belarus",
"Bosnia-Herzegovina": seen 2026-11-29). The game's own site draws flags with the flag-icon-css package by ISO code
(``osm.cloud/node_modules/flag-icon-css/flags/4x3/<code>.svg``, in ``osm-style.css``). A league not in the table (the
Winners Cup, a name we have not met) gets no flag.
"""
from __future__ import annotations

import re

FLAG_URL = "https://osm.cloud/node_modules/flag-icon-css/flags/4x3/{code}.svg"

# English league name -> (ISO code as flag-icon-css names it, name in Portuguese)
_COUNTRIES = {
    "Albania": ("al", "Albânia"), "Algeria": ("dz", "Argélia"), "Andorra": ("ad", "Andorra"),
    "Argentina": ("ar", "Argentina"), "Armenia": ("am", "Arménia"), "Australia": ("au", "Austrália"),
    "Austria": ("at", "Áustria"), "Azerbaijan": ("az", "Azerbaijão"), "Belarus": ("by", "Bielorrússia"),
    "Belgium": ("be", "Bélgica"), "Bolivia": ("bo", "Bolívia"), "Bosnia-Herzegovina": ("ba", "Bósnia e Herzegovina"),
    "Bosnia and Herzegovina": ("ba", "Bósnia e Herzegovina"), "Brazil": ("br", "Brasil"), "Bulgaria": ("bg", "Bulgária"),
    "Cameroon": ("cm", "Camarões"), "Canada": ("ca", "Canadá"), "Chile": ("cl", "Chile"), "China": ("cn", "China"),
    "Colombia": ("co", "Colômbia"), "Costa Rica": ("cr", "Costa Rica"), "Croatia": ("hr", "Croácia"),
    "Cyprus": ("cy", "Chipre"), "Czech Republic": ("cz", "Chéquia"), "Czechia": ("cz", "Chéquia"),
    "Denmark": ("dk", "Dinamarca"), "Ecuador": ("ec", "Equador"), "Egypt": ("eg", "Egito"),
    "England": ("gb-eng", "Inglaterra"), "Estonia": ("ee", "Estónia"), "Faroe Islands": ("fo", "Ilhas Faroé"),
    "Finland": ("fi", "Finlândia"), "France": ("fr", "França"), "Georgia": ("ge", "Geórgia"),
    "Germany": ("de", "Alemanha"), "Ghana": ("gh", "Gana"), "Gibraltar": ("gi", "Gibraltar"), "Greece": ("gr", "Grécia"),
    "Hungary": ("hu", "Hungria"), "Iceland": ("is", "Islândia"), "India": ("in", "Índia"), "Indonesia": ("id", "Indonésia"),
    "Iran": ("ir", "Irão"), "Ireland": ("ie", "Irlanda"), "Republic of Ireland": ("ie", "Irlanda"),
    "Israel": ("il", "Israel"), "Italy": ("it", "Itália"), "Ivory Coast": ("ci", "Costa do Marfim"),
    "Japan": ("jp", "Japão"), "Kazakhstan": ("kz", "Cazaquistão"), "Kosovo": ("xk", "Kosovo"),
    "Latvia": ("lv", "Letónia"), "Liechtenstein": ("li", "Liechtenstein"), "Lithuania": ("lt", "Lituânia"),
    "Luxembourg": ("lu", "Luxemburgo"), "Malaysia": ("my", "Malásia"), "Malta": ("mt", "Malta"),
    "Mexico": ("mx", "México"), "Moldova": ("md", "Moldávia"), "Montenegro": ("me", "Montenegro"),
    "Morocco": ("ma", "Marrocos"), "Netherlands": ("nl", "Países Baixos"), "Holland": ("nl", "Países Baixos"),
    "New Zealand": ("nz", "Nova Zelândia"), "Nigeria": ("ng", "Nigéria"), "North Macedonia": ("mk", "Macedónia do Norte"),
    "Macedonia": ("mk", "Macedónia do Norte"), "Northern Ireland": ("gb-nir", "Irlanda do Norte"),
    "Norway": ("no", "Noruega"), "Paraguay": ("py", "Paraguai"), "Peru": ("pe", "Peru"), "Poland": ("pl", "Polónia"),
    "Portugal": ("pt", "Portugal"), "Qatar": ("qa", "Catar"), "Romania": ("ro", "Roménia"), "Russia": ("ru", "Rússia"),
    "San Marino": ("sm", "São Marinho"), "Saudi Arabia": ("sa", "Arábia Saudita"), "Scotland": ("gb-sct", "Escócia"),
    "Senegal": ("sn", "Senegal"), "Serbia": ("rs", "Sérvia"), "Slovakia": ("sk", "Eslováquia"),
    "Slovenia": ("si", "Eslovénia"), "South Africa": ("za", "África do Sul"), "South Korea": ("kr", "Coreia do Sul"),
    "Korea Republic": ("kr", "Coreia do Sul"), "Spain": ("es", "Espanha"), "Sweden": ("se", "Suécia"),
    "Switzerland": ("ch", "Suíça"), "Thailand": ("th", "Tailândia"), "Tunisia": ("tn", "Tunísia"),
    "Turkey": ("tr", "Turquia"), "Türkiye": ("tr", "Turquia"), "Ukraine": ("ua", "Ucrânia"),
    "United Arab Emirates": ("ae", "Emirados Árabes Unidos"), "United States": ("us", "Estados Unidos"),
    "USA": ("us", "Estados Unidos"), "Uruguay": ("uy", "Uruguai"), "Venezuela": ("ve", "Venezuela"),
    "Vietnam": ("vn", "Vietname"), "Wales": ("gb-wls", "País de Gales"),
}


def _plain(name: str) -> str:
    return re.sub(r"[^a-z]", "", name.lower().replace("&", "and"))


_BY_PLAIN = {_plain(name): (code, pt, name) for name, (code, pt) in _COUNTRIES.items()}


def country(league_name: str | None) -> dict | None:
    """``{"code", "pt", "en"}`` for a league named after a country (spaces, dashes and case do not matter), else None."""
    found = _BY_PLAIN.get(_plain(league_name or ""))
    if not found:
        return None
    code, pt, en = found
    return {"code": code, "pt": pt, "en": en}
