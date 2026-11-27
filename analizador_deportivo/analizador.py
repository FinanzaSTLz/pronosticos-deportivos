from extractores.espn import obtener_cartelera_con_cuotas
from extractores.avanzadas import obtener_metricas_futbol, obtener_ratings_nba, obtener_metricas_nhl
from motores.normalizador import buscar_equipo_en_diccionario
from motores.modelos_matematicos import analizar_futbol_poisson, analizar_nba_montecarlo, analizar_nhl_poisson

MAPA_LIGAS = {
    "1": ("nba", "NBA (Baloncesto)"), "2": ("nhl", "NHL (Hockey sobre hielo)"),
    "3": ("futbol_laliga", "Fútbol - La Liga"), "4": ("futbol_premier", "Fútbol - Premier League"),
    "5": ("futbol_seriea", "Fútbol - Serie A"), "6": ("futbol_bundesliga", "Fútbol - Bundesliga"),
    "7": ("futbol_ligue1", "Fútbol - Ligue 1"), "8": ("futbol_champions", "Fútbol - Champions League"),
    "9": ("futbol_europa", "Fútbol - Europa League"), "10": ("futbol_conference", "Fútbol - Conference League"),
    "11": ("futbol_libertadores", "Fútbol - Copa Libertadores"), "12": ("futbol_sudamericana", "Fútbol - Copa Sudamericana"),
    "13": ("futbol_ligamx", "Fútbol - Liga MX"), "14": ("futbol_brasileirao", "Fútbol - Brasileirão")
}

def cargar_stats_liga(liga):
    if liga == "nba": return obtener_ratings_nba("2027")
    if liga == "nhl": return obtener_metricas_nhl()
    return obtener_metricas_futbol(liga)

def nivel_confianza(prob):
    if prob >= 65: return "ALTA"
    if prob >= 55: return "MEDIA"
    return "PAREJO / RIESGO"

def generar_veredicto(liga, local, visita, stats_db):
    s_loc = buscar_equipo_en_diccionario(local, stats_db)
    s_vis = buscar_equipo_en_diccionario(visita, stats_db)
    if not s_loc or not s_vis:
        return f"  [!] Faltan estadísticas actualizadas para {local} vs {visita}"

    if liga == "nba":
        r = analizar_nba_montecarlo(s_loc["ORtg"], s_loc["DRtg"], s_vis["ORtg"], s_vis["DRtg"])
        ganador = local if r["prob_local"] >= r["prob_visita"] else visita
        prob = max(r["prob_local"], r["prob_visita"])
        diferencia = abs(r["margen_esperado_local"])
        return (
            f"\n  PARTIDO: {local} (Local) vs {visita} (Visita)\n"
            f"  -> GANADOR PROYECTADO: {ganador} (Probabilidad: {prob}% | Confianza: {nivel_confianza(prob)})\n"
            f"  -> MARCADOR ESTIMADO:  {local} {r['puntos_esperados_local']} - {r['puntos_esperados_visita']} {visita}\n"
            f"  -> TOTAL PUNTOS:       {r['total_puntos_esperado']} pts (Ventaja estimada: +{diferencia} pts)"
        )

    if liga == "nhl":
        r = analizar_nhl_poisson(s_loc["xGoalsPercentage"], s_vis["xGoalsPercentage"])
        ganador = local if r["prob_ml_local"] >= r["prob_ml_visita"] else visita
        prob = max(r["prob_ml_local"], r["prob_ml_visita"])
        totales = f"OVER 5.5 goles ({r['prob_over_55']}%)" if r["prob_over_55"] >= 54 else f"UNDER 5.5 goles ({r['prob_under_55']}%)"
        return (
            f"\n  PARTIDO: {local} (Local) vs {visita} (Visita)\n"
            f"  -> GANADOR PROYECTADO: {ganador} (Probabilidad: {prob}% | Confianza: {nivel_confianza(prob)})\n"
            f"  -> GOLES ESPERADOS:    {local} {r['goles_esperados_local']} - {r['goles_esperados_visita']} {visita}\n"
            f"  -> LÍNEA DE GOLES:     {totales}"
        )

    r = analizar_futbol_poisson(s_loc["gf_por_partido"], s_loc["gc_por_partido"], s_vis["gf_por_partido"], s_vis["gc_por_partido"])
    opciones = [(f"Gana {local}", r["prob_local"]), ("Empate", r["prob_empate"]), (f"Gana {visita}", r["prob_visita"])]
    mejor_pick, prob = max(opciones, key=lambda x: x[1])
    totales = f"OVER 2.5 goles ({r['prob_over_25']}%)" if r["prob_over_25"] >= 54 else f"UNDER 2.5 goles ({r['prob_under_25']}%)"
    return (
        f"\n  PARTIDO: {local} (Local) vs {visita} (Visita)\n"
        f"  -> RESULTADO PROBABLE: {mejor_pick} (Probabilidad: {prob}% | Confianza: {nivel_confianza(prob)})\n"
        f"  -> PROBABILIDADES:     Local {r['prob_local']}% | Empate {r['prob_empate']}% | Visita {r['prob_visita']}%\n"
        f"  -> GOLES ESPERADOS:    {local} {r['goles_esperados_local']} - {r['goles_esperados_visita']} {visita}\n"
        f"  -> LÍNEA DE GOLES:     {totales}"
    )

while True:
    print("\n" + "="*55)
    print("   PRONÓSTICOS DEPORTIVOS AUTOMÁTICOS")
    print("="*55)
    for k, (_, nombre) in MAPA_LIGAS.items():
        print(f"  {k.ljust(2)}. {nombre}")
    print("  0.  Salir")

    op = input("\nElige una competición (0-14): ").strip()
    if op == "0": break
    liga, nombre = MAPA_LIGAS.get(op, (None, None))
    if not liga: continue

    print(f"\nAnalizando partidos de {nombre}...")
    partidos = obtener_cartelera_con_cuotas(liga)
    if not partidos:
        print("No hay partidos programados hoy en esta competición.")
        continue

    stats_db = cargar_stats_liga(liga)
    print("\n" + "-"*55)
    for p in partidos:
        print(generar_veredicto(liga, p["local"], p["visita"], stats_db))
    print("-"*55)
