import io
import requests
import pandas as pd

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

URLS_FUTBOL_API = {
    "futbol_laliga": "https://site.api.espn.com/apis/v2/sports/soccer/esp.1/standings",
    "futbol_premier": "https://site.api.espn.com/apis/v2/sports/soccer/eng.1/standings",
    "futbol_seriea": "https://site.api.espn.com/apis/v2/sports/soccer/ita.1/standings",
    "futbol_bundesliga": "https://site.api.espn.com/apis/v2/sports/soccer/ger.1/standings",
    "futbol_ligue1": "https://site.api.espn.com/apis/v2/sports/soccer/fra.1/standings",
    "futbol_champions": "https://site.api.espn.com/apis/v2/sports/soccer/uefa.champions/standings",
    "futbol_europa": "https://site.api.espn.com/apis/v2/sports/soccer/uefa.europa/standings",
    "futbol_conference": "https://site.api.espn.com/apis/v2/sports/soccer/uefa.europa.conf/standings",
    "futbol_libertadores": "https://site.api.espn.com/apis/v2/sports/soccer/conmebol.libertadores/standings",
    "futbol_sudamericana": "https://site.api.espn.com/apis/v2/sports/soccer/conmebol.sudamericana/standings",
    "futbol_ligamx": "https://site.api.espn.com/apis/v2/sports/soccer/mex.1/standings",
    "futbol_brasileirao": "https://site.api.espn.com/apis/v2/sports/soccer/bra.1/standings"
}

def obtener_metricas_futbol(liga: str = "futbol_laliga"):
    url = URLS_FUTBOL_API.get(liga.lower())
    if not url:
        return {"error": f"Liga '{liga}' no soportada."}
    try:
        res = requests.get(url, headers=HEADERS, timeout=15)
        if res.status_code != 200:
            return {"error": f"HTTP {res.status_code}"}
        
        datos = res.json()
        entradas = []
        for grupo in datos.get("children", []):
            entradas.extend(grupo.get("standings", {}).get("entries", []))
            
        resumen = {}
        for item in entradas:
            equipo = item["team"]["displayName"]
            stats = {s["name"]: float(s["value"]) for s in item.get("stats", []) if "value" in s}
            pj = int(stats.get("gamesPlayed", 0))
            if pj > 0:
                gf = stats.get("pointsFor", 0.0)
                gc = stats.get("pointsAgainst", 0.0)
                resumen[equipo] = {
                    "partidos": pj,
                    "gf_por_partido": round(gf / pj, 2),
                    "gc_por_partido": round(gc / pj, 2),
                    "puntos": int(stats.get("points", 0))
                }
        return resumen
    except Exception as e:
        return {"error": str(e)}

def obtener_ratings_nba(temporada: str = "2027"):
    url = f"https://www.basketball-reference.com/leagues/NBA_{temporada}_ratings.html"
    try:
        res = requests.get(url, headers=HEADERS, timeout=15)
        if res.status_code != 200:
            return {"error": f"HTTP {res.status_code}"}
        tablas = pd.read_html(io.StringIO(res.text))
        df = tablas[0]
        df.columns = [col[1] if isinstance(col, tuple) else col for col in df.columns]
        df = df[df["Team"] != "Team"].dropna(subset=["Team"])
        ratings = {}
        for _, fila in df.iterrows():
            ratings[fila["Team"]] = {
                "ORtg": float(fila["ORtg"]),
                "DRtg": float(fila["DRtg"]),
                "NetRtg": float(fila["NRtg"])
            }
        return ratings
    except Exception as e:
        return {"error": str(e)}

def obtener_metricas_nhl():
    url = "https://moneypuck.com/moneypuck/playerData/seasonSummary/2026/regular/teams.csv"
    try:
        res = requests.get(url, headers=HEADERS, timeout=15)
        if res.status_code != 200:
            return {"error": f"HTTP {res.status_code}"}
        df = pd.read_csv(io.StringIO(res.text))
        df_5v5 = df[df["situation"] == "5on5"]
        nhl_stats = {}
        for _, fila in df_5v5.iterrows():
            equipo = fila["team"]
            nhl_stats[equipo] = {
                "xGoalsPercentage": round(float(fila["xGoalsPercentage"]) * 100, 2),
                "corsiPercentage": round(float(fila["corsiPercentage"]) * 100, 2),
                "partidos": int(fila["games_played"])
            }
        return nhl_stats
    except Exception as e:
        return {"error": str(e)}
