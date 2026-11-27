import streamlit as st
from extractores.espn import obtener_cartelera_con_cuotas
from extractores.avanzadas import obtener_metricas_futbol, obtener_ratings_nba, obtener_metricas_nhl
from motores.normalizador import buscar_equipo_en_diccionario
from motores.modelos_matematicos import analizar_futbol_poisson, analizar_nba_montecarlo, analizar_nhl_poisson

st.set_page_config(page_title="Pronósticos Deportivos Pro", page_icon="🏆", layout="wide")

MAPA_LIGAS = {
    "🏀 NBA (Baloncesto)": "nba",
    "🏒 NHL (Hockey sobre hielo)": "nhl",
    "🇪🇸 Fútbol - La Liga": "futbol_laliga",
    "🏴󠁧󠁢󠁥󠁮󠁧󠁿 Fútbol - Premier League": "futbol_premier",
    "🇮🇹 Fútbol - Serie A": "futbol_seriea",
    "🇩🇪 Fútbol - Bundesliga": "futbol_bundesliga",
    "🇫🇷 Fútbol - Ligue 1": "futbol_ligue1",
    "🏆 UEFA Champions League": "futbol_champions",
    "🥈 UEFA Europa League": "futbol_europa",
    "🥉 UEFA Conference League": "futbol_conference",
    "🌎 Copa Libertadores": "futbol_libertadores",
    "🌎 Copa Sudamericana": "futbol_sudamericana",
    "🇲🇽 Fútbol - Liga MX": "futbol_ligamx",
    "🇧🇷 Fútbol - Brasileirão": "futbol_brasileirao"
}

@st.cache_data(ttl=600)
def cargar_datos_cacheados(liga):
    partidos = obtener_cartelera_con_cuotas(liga)
    if liga == "nba":
        stats = obtener_ratings_nba("2027")
    elif liga == "nhl":
        stats = obtener_metricas_nhl()
    else:
        stats = obtener_metricas_futbol(liga)
    return partidos, stats

def badge_confianza(prob):
    if prob >= 65:
        return "🟢 CONFIANZA ALTA"
    if prob >= 55:
        return "🟡 CONFIANZA MEDIA"
    return "⚪ PARTIDO PAREJO"

# --- BARRA LATERAL ---
st.sidebar.title("🏆 Analizador Deportivo")
st.sidebar.markdown("Selecciona una competición para ver los pronósticos del día en tiempo real.")
seleccion_nombre = st.sidebar.selectbox("Competición:", list(MAPA_LIGAS.keys()))
liga_codigo = MAPA_LIGAS[seleccion_nombre]

solo_alta_confianza = st.sidebar.checkbox("Mostrar solo confianza Media / Alta (≥55%)", value=False)
if st.sidebar.button("🔄 Actualizar datos en vivo"):
    st.cache_data.clear()
    st.rerun()

# --- CUERPO PRINCIPAL ---
st.title(f"{seleccion_nombre}")
st.caption("Proyecciones calculadas automáticamente con modelos estadísticos (Monte Carlo y Poisson).")

with st.spinner("Descargando partidos y estadísticas en tiempo real..."):
    partidos, stats_db = cargar_datos_cacheados(liga_codigo)

if not partidos:
    st.info("No hay partidos programados hoy en esta competición. Prueba seleccionando otra liga en el menú izquierdo.")
    st.stop()

mostrados = 0
for p in partidos:
    local, visita = p["local"], p["visita"]
    s_loc = buscar_equipo_en_diccionario(local, stats_db)
    s_vis = buscar_equipo_en_diccionario(visita, stats_db)

    if not s_loc or not s_vis:
        continue

    if liga_codigo == "nba":
        r = analizar_nba_montecarlo(s_loc["ORtg"], s_loc["DRtg"], s_vis["ORtg"], s_vis["DRtg"])
        ganador = local if r["prob_local"] >= r["prob_visita"] else visita
        prob_ganador = max(r["prob_local"], r["prob_visita"])
        if solo_alta_confianza and prob_ganador < 55:
            continue

        mostrados += 1
        with st.container(border=True):
            col1, col2, col3 = st.columns([2.5, 2, 1.5])
            with col1:
                st.subheader(f"{local} vs {visita}")
                st.markdown(f"**Ganador Proyectado:** `{ganador}` — **{badge_confianza(prob_ganador)}**")
                st.progress(int(prob_ganador) / 100, text=f"Probabilidad de victoria: {prob_ganador}%")
            with col2:
                st.metric("Marcador Estimado", f"{r['puntos_esperados_local']} - {r['puntos_esperados_visita']}", f"Ventaja: {abs(r['margen_esperado_local'])} pts")
            with col3:
                st.metric("Total Puntos Proyectado", f"{r['total_puntos_esperado']} pts")

    elif liga_codigo == "nhl":
        r = analizar_nhl_poisson(s_loc["xGoalsPercentage"], s_vis["xGoalsPercentage"])
        ganador = local if r["prob_ml_local"] >= r["prob_ml_visita"] else visita
        prob_ganador = max(r["prob_ml_local"], r["prob_ml_visita"])
        if solo_alta_confianza and prob_ganador < 55:
            continue

        mostrados += 1
        linea_goles = f"OVER 5.5 ({r['prob_over_55']}%)" if r["prob_over_55"] >= 54 else f"UNDER 5.5 ({r['prob_under_55']}%)"
        with st.container(border=True):
            col1, col2, col3 = st.columns([2.5, 2, 1.5])
            with col1:
                st.subheader(f"{local} vs {visita}")
                st.markdown(f"**Ganador Proyectado:** `{ganador}` — **{badge_confianza(prob_ganador)}**")
                st.progress(int(prob_ganador) / 100, text=f"Probabilidad de victoria: {prob_ganador}%")
            with col2:
                st.metric("Goles Esperados", f"{r['goles_esperados_local']} - {r['goles_esperados_visita']}")
            with col3:
                st.metric("Sugerencia Goles", linea_goles)

    else:
        r = analizar_futbol_poisson(s_loc["gf_por_partido"], s_loc["gc_por_partido"], s_vis["gf_por_partido"], s_vis["gc_por_partido"])
        opciones = [(f"Gana {local}", r["prob_local"]), ("Empate", r["prob_empate"]), (f"Gana {visita}", r["prob_visita"])]
        mejor_pick, prob_ganador = max(opciones, key=lambda x: x[1])
        if solo_alta_confianza and prob_ganador < 55:
            continue

        mostrados += 1
        linea_goles = f"OVER 2.5 ({r['prob_over_25']}%)" if r["prob_over_25"] >= 54 else f"UNDER 2.5 ({r['prob_under_25']}%)"
        with st.container(border=True):
            col1, col2, col3 = st.columns([2.5, 2, 1.5])
            with col1:
                st.subheader(f"{local} vs {visita}")
                st.markdown(f"**Pronóstico Principal:** `{mejor_pick}` — **{badge_confianza(prob_ganador)}**")
                st.caption(f"Local: {r['prob_local']}%  |  Empate: {r['prob_empate']}%  |  Visita: {r['prob_visita']}%")
                st.progress(int(prob_ganador) / 100)
            with col2:
                st.metric("Goles Esperados", f"{r['goles_esperados_local']} - {r['goles_esperados_visita']}")
            with col3:
                st.metric("Línea de Goles", linea_goles)

if mostrados == 0:
    st.warning("Ningún partido de hoy supera el filtro de confianza seleccionado. Desmarca la casilla en la barra lateral para ver todos.")
