from thefuzz import process

SIGLAS_NHL = {
    "ANA": "Anaheim Ducks", "ARI": "Arizona Coyotes", "UTA": "Utah Hockey Club",
    "BOS": "Boston Bruins", "BUF": "Buffalo Sabres", "CGY": "Calgary Flames",
    "CAR": "Carolina Hurricanes", "CHI": "Chicago Blackhawks", "COL": "Colorado Avalanche",
    "CBJ": "Columbus Blue Jackets", "DAL": "Dallas Stars", "DET": "Detroit Red Wings",
    "EDM": "Edmonton Oilers", "FLA": "Florida Panthers", "LAK": "Los Angeles Kings",
    "MIN": "Minnesota Wild", "MTL": "Montreal Canadiens", "NSH": "Nashville Predators",
    "NJD": "New Jersey Devils", "NYI": "New York Islanders", "NYR": "New York Rangers",
    "OTT": "Ottawa Senators", "PHI": "Philadelphia Flyers", "PIT": "Pittsburgh Penguins",
    "SJS": "San Jose Sharks", "SEA": "Seattle Kraken", "STL": "St. Louis Blues",
    "TBL": "Tampa Bay Lightning", "TOR": "Toronto Maple Leafs", "VAN": "Vancouver Canucks",
    "VGK": "Vegas Golden Knights", "WSH": "Washington Capitals", "WPG": "Winnipeg Jets"
}

def buscar_equipo_en_diccionario(nombre_buscado: str, diccionario_stats: dict, umbral: int = 75):
    """
    Busca las métricas de un equipo dentro de un diccionario aunque el nombre
    varíe ligeramente (ej. 'LA Clippers' vs 'Los Angeles Clippers' o siglas NHL).
    """
    if not diccionario_stats or "error" in diccionario_stats:
        return None

    # 1. Coincidencia exacta directa
    if nombre_buscado in diccionario_stats:
        return diccionario_stats[nombre_buscado]

    # 2. Mapeo inverso si el diccionario usa siglas NHL (ej. 'NYR' -> 'New York Rangers')
    for sigla, nombre_completo in SIGLAS_NHL.items():
        if sigla in diccionario_stats and nombre_buscado.lower() in nombre_completo.lower():
            return diccionario_stats[sigla]

    # 3. Coincidencia difusa (Fuzzy Matching)
    claves = list(diccionario_stats.keys())
    mejor_coincidencia, puntaje = process.extractOne(nombre_buscado, claves)
    if puntaje >= umbral:
        return diccionario_stats[mejor_coincidencia]

    return None

if __name__ == "__main__":
    prueba_nba = {"Boston Celtics": {"ORtg": 122.5}, "Los Angeles Lakers": {"ORtg": 115.2}}
    prueba_nhl = {"NYR": {"xGoalsPercentage": 54.1}, "TOR": {"xGoalsPercentage": 52.8}}

    print("Prueba NBA ('LA Lakers'):", buscar_equipo_en_diccionario("LA Lakers", prueba_nba))
    print("Prueba NHL ('New York Rangers'):", buscar_equipo_en_diccionario("New York Rangers", prueba_nhl))
