import streamlit as st
from extractores.espn import obtener_cartelera_con_cuotas
from extractores.avanzadas import obtener_metricas_futbol, obtener_ratings_nba, obtener_metricas_nhl
from motores.normalizador import buscar_equipo_en_diccionario
from motores.modelos_matematicos import analizar_futbol_poisson, analizar_nba_montecarlo, analizar_nhl_poisson

st.set_page_config(page_title="Pronósticos Deportivos Pro", page_icon="🏆", layout="centered")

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

with st.spinner("Analizando partidos y estadísticas en tiempo real..."):
    partidos, stats_db = cargar_datos_cacheados(liga_codigo)

if not partidos:
    st.info("No hay partidos programados hoy en esta competición. Prueba seleccionando otra liga en el menú.")
    st.stop()

analisis_partidos = []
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
        analisis_partidos.append({
            "local": local, "visita": visita,
            "pick": f"Gana {ganador}", "prob": prob_ganador,
            "marcador": f"{r['puntos_esperados_local']} - {r['puntos_esperados_visita']}",
            "extra_titulo": "Total Puntos Proyectado",
            "extra_valor": f"{r['total_puntos_esperado']} pts (Ventaja: +{abs(r['margen_esperado_local'])} pts)",
            "detalle": f"Local {r['prob_local']}% | Visita {r['prob_visita']}%"
        })
    elif liga_codigo == "nhl":
        r = analizar_nhl_poisson(s_loc["xGoalsPercentage"], s_vis["xGoalsPercentage"])
        ganador = local if r["prob_ml_local"] >= r["prob_ml_visita"] else visita
        prob_ganador = max(r["prob_ml_local"], r["prob_ml_visita"])
        linea_goles = f"OVER 5.5 goles ({r['prob_over_55']}%)" if r["prob_over_55"] >= 54 else f"UNDER 5.5 goles ({r['prob_under_55']}%)"
        analisis_partidos.append({
            "local": local, "visita": visita,
            "pick": f"Gana {ganador}", "prob": prob_ganador,
            "marcador": f"{r['goles_esperados_local']} - {r['goles_esperados_visita']}",
            "extra_titulo": "Línea de Goles",
            "extra_valor": linea_goles,
            "detalle": f"Local {r['prob_ml_local']}% | Visita {r['prob_ml_visita']}%"
        })
    else:
        r = analizar_futbol_poisson(s_loc["gf_por_partido"], s_loc["gc_por_partido"], s_vis["gf_por_partido"], s_vis["gc_por_partido"])
        opciones = [(f"Gana {local}", r["prob_local"]), ("Empate", r["prob_empate"]), (f"Gana {visita}", r["prob_visita"])]
        mejor_pick, prob_ganador = max(opciones, key=lambda x: x[1])
        linea_goles = f"OVER 2.5 goles ({r['prob_over_25']}%)" if r["prob_over_25"] >= 54 else f"UNDER 2.5 goles ({r['prob_under_25']}%)"
        analisis_partidos.append({
            "local": local, "visita": visita,
            "pick": mejor_pick, "prob": prob_ganador,
            "marcador": f"{r['goles_esperados_local']} - {r['goles_esperados_visita']}",
            "extra_titulo": "Línea de Goles",
            "extra_valor": linea_goles,
            "detalle": f"Local {r['prob_local']}% | Empate {r['prob_empate']}% | Visita {r['prob_visita']}%"
        })

# --- PARLAY AUTOMÁTICO DEL DÍA (TOP 3) ---
if len(analisis_partidos) >= 2:
    top_picks = sorted(analisis_partidos, key=lambda x: x["prob"], reverse=True)[:3]
    prob_combinada = 1.0
    for tp in top_picks:
        prob_combinada *= (tp["prob"] / 100.0)
    prob_combinada_pct = round(prob_combinada * 100.0, 1)

    with st.container(border=True):
        st.subheader("🔥 Parlay Recomendado de la Jornada (Top Picks)")
        st.caption(f"Combinación de las {len(top_picks)} selecciones más sólidas del día | Probabilidad conjunta: **{prob_combinada_pct}%**")
        for idx, tp in enumerate(top_picks, 1):
            st.markdown(f"**{idx}. {tp['pick']}** *({tp['local']} vs {tp['visita']})* — **{tp['prob']}%** {badge_confianza(tp['prob'])}")

st.divider()

# --- TARJETAS DE PARTIDOS ---
mostrados = 0
for item in analisis_partidos:
    if solo_alta_confianza and item["prob"] < 55:
        continue
    mostrados += 1
    with st.container(border=True):
        st.subheader(f"{item['local']} vs {item['visita']}")
        st.markdown(f"### 🎯 {item['pick']}  |  {badge_confianza(item['prob'])}")
        st.progress(int(item["prob"]) / 100, text=f"Probabilidad estimada: {item['prob']}% ({item['detalle']})")

        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f"**Marcador Estimado:**\n\n#### `{item['marcador']}`")
        with c2:
            st.markdown(f"**{item['extra_titulo']}:**\n\n#### `{item['extra_valor']}`")

if mostrados == 0:
    st.warning("Ningún partido de hoy supera el filtro de confianza seleccionado. Desmarca la casilla en la barra lateral para ver todos.")
