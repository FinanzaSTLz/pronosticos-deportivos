import requests

ENDPOINTS = {
    "nba": "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard",
    "nhl": "https://site.api.espn.com/apis/site/v2/sports/hockey/nhl/scoreboard",
    "futbol_laliga": "https://site.api.espn.com/apis/site/v2/sports/soccer/esp.1/scoreboard",
    "futbol_premier": "https://site.api.espn.com/apis/site/v2/sports/soccer/eng.1/scoreboard",
    "futbol_seriea": "https://site.api.espn.com/apis/site/v2/sports/soccer/ita.1/scoreboard",
    "futbol_bundesliga": "https://site.api.espn.com/apis/site/v2/sports/soccer/ger.1/scoreboard",
    "futbol_ligue1": "https://site.api.espn.com/apis/site/v2/sports/soccer/fra.1/scoreboard",
    "futbol_champions": "https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.champions/scoreboard",
    "futbol_europa": "https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.europa/scoreboard",
    "futbol_conference": "https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.europa.conf/scoreboard",
    "futbol_libertadores": "https://site.api.espn.com/apis/site/v2/sports/soccer/conmebol.libertadores/scoreboard",
    "futbol_sudamericana": "https://site.api.espn.com/apis/site/v2/sports/soccer/conmebol.sudamericana/scoreboard",
    "futbol_ligamx": "https://site.api.espn.com/apis/site/v2/sports/soccer/mex.1/scoreboard",
    "futbol_brasileirao": "https://site.api.espn.com/apis/site/v2/sports/soccer/bra.1/scoreboard"
}

def obtener_cartelera_con_cuotas(liga: str):
    """Descarga los partidos programados del día desde ESPN de forma segura."""
    url = ENDPOINTS.get(liga)
    if not url:
        return []
    try:
        res = requests.get(url, timeout=12).json()
    except Exception:
        return []

    partidos = []
    for ev in res.get("events", []):
        comp = ev.get("competitions", [{}])[0]
        competitors = comp.get("competitors", [])
        if len(competitors) < 2:
            continue

        local = next((c["team"]["displayName"] for c in competitors if c.get("homeAway") == "home"), None)
        visita = next((c["team"]["displayName"] for c in competitors if c.get("homeAway") == "away"), None)
        if not local or not visita:
            continue

        partidos.append({
            "nombre": ev.get("name", f"{local} vs {visita}"),
            "local": local,
            "visita": visita
        })
    return partidos
