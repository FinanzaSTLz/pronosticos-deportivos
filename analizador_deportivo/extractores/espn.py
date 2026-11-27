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

def americana_a_decimal(cuota_us):
    """Convierte cuota americana (-150, +130) a decimal europea (1.67, 2.30)."""
    try:
        val = float(cuota_us)
        if val > 0:
            return round((val / 100.0) + 1.0, 2)
        elif val < 0:
            return round((100.0 / abs(val)) + 1.0, 2)
    except (ValueError, TypeError):
        pass
    return None

def obtener_cartelera_con_cuotas(liga: str):
    """Descarga partidos del día junto con las cuotas Moneyline y Over/Under oficiales."""
    url = ENDPOINTS.get(liga)
    if not url:
        return []
    res = requests.get(url, timeout=12).json()
    eventos = res.get("events", [])
    partidos = []

    for ev in eventos:
        comp = ev["competitions"][0]
        competitors = comp["competitors"]
        local = next(c["team"]["displayName"] for c in competitors if c["homeAway"] == "home")
        visita = next(c["team"]["displayName"] for c in competitors if c["homeAway"] == "away")

        cuota_loc = None
        cuota_vis = None
        linea_ou = None

        odds_list = comp.get("odds", [])
        if odds_list:
            odds = odds_list[0]
            linea_ou = odds.get("overUnder")
            ml_home = odds.get("homeTeamOdds", {}).get("moneyLine")
            ml_away = odds.get("awayTeamOdds", {}).get("moneyLine")
            cuota_loc = americana_a_decimal(ml_home)
            cuota_vis = americana_a_decimal(ml_away)

        partidos.append({
            "nombre": ev["name"],
            "local": local,
            "visita": visita,
            "cuota_local": cuota_loc,
            "cuota_visita": cuota_vis,
            "linea_ou": linea_ou
        })
    return partidos

if __name__ == "__main__":
    juegos = obtener_cartelera_con_cuotas("nba")
    print(f"Partidos encontrados: {len(juegos)}")
    if juegos:
        print("Muestra con cuotas:", juegos[0])
