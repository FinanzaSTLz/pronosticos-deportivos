import streamlit as st
from extractores.espn import obtener_cartelera_con_cuotas
from extractores.avanzadas import obtener_metricas_futbol, obtener_ratings_nba, obtener_metricas_nhl
from motores.normalizador import buscar_equipo_en_diccionario
from motores.modelos_matematicos import analizar_futbol_poisson, analizar_nba_montecarlo, analizar_nhl_poisson

st.set_page_config(page_title="SportsAI Pro", page_icon="⚡", layout="centered", initial_sidebar_state="collapsed")

# --- ESTILOS CSS MODERNOS (DARK GLASSMORPHISM & SPORTS UI) ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: radial-gradient(circle at top right, #111827, #090d16 70%);
        color: #f8fafc;
    }

    /* Cabecera Principal */
    .hero-header {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.15) 0%, rgba(59, 130, 246, 0.15) 100%);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 18px;
        padding: 20px 24px;
        margin-bottom: 20px;
        backdrop-filter: blur(10px);
    }
    .hero-title {
        font-size: 1.75rem;
        font-weight: 800;
        background: linear-gradient(90deg, #34d399, #60a5fa);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
    }
    .hero-sub {
        color: #94a3b8;
        font-size: 0.9rem;
        margin-top: 4px;
    }

    /* Tarjeta Parlay */
    .parlay-box {
        background: linear-gradient(145deg, rgba(245, 158, 11, 0.12), rgba(234, 88, 12, 0.08));
        border: 1px solid rgba(245, 158, 11, 0.35);
        border-radius: 16px;
        padding: 18px 20px;
        margin-bottom: 22px;
    }
    .parlay-title {
        color: #fbbf24;
        font-weight: 800;
        font-size: 1.05rem;
        margin-bottom: 6px;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    .parlay-item {
        background: rgba(15, 23, 42, 0.65);
        border-radius: 10px;
        padding: 10px 14px;
        margin-top: 8px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-left: 3px solid #f59e0b;
    }

    /* Tarjeta de Partido */
    .match-card {
        background: rgba(30, 41, 59, 0.45);
        border: 1px solid rgba(255, 255, 255, 0.07);
        border-radius: 18px;
        padding: 20px;
        margin-bottom: 16px;
        backdrop-filter: blur(12px);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .match-card:hover {
        border-color: rgba(52, 211, 153, 0.4);
    }

    .match-teams {
        display: flex;
        justify-content: space-between;
        align-items: center;
        text-align: center;
        margin-bottom: 16px;
    }
    .team-name {
        font-size: 1.05rem;
        font-weight: 700;
        color: #f1f5f9;
        width: 38%;
    }
    .score-pill {
        background: rgba(15, 23, 42, 0.9);
        border: 1px solid rgba(255, 255, 255, 0.12);
        padding: 8px 14px;
        border-radius: 12px;
        font-size: 1.15rem;
        font-weight: 800;
        color: #38bdf8;
        letter-spacing: 0.5px;
    }
    .score-label {
        font-size: 0.65rem;
        color: #64748b;
        text-transform: uppercase;
        display: block;
        margin-bottom: 2px;
    }

    /* Badges de Confianza */
    .badge-alta {
        background: rgba(16, 185, 129, 0.18);
        color: #34d399;
        border: 1px solid rgba(16, 185, 129, 0.4);
        padding: 4px 10px;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 700;
    }
    .badge-media {
        background: rgba(245, 158, 11, 0.18);
        color: #fbbf24;
        border: 1px solid rgba(245, 158, 11, 0.4);
        padding: 4px 10px;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 700;
    }
    .badge-parejo {
        background: rgba(148, 163, 184, 0.15);
        color: #cbd5e1;
        border: 1px solid rgba(148, 163, 184, 0.3);
        padding: 4px 10px;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 700;
    }

    /* Caja de Veredicto Inferior */
    .verdict-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        background: rgba(15, 23, 42, 0.6);
        padding: 12px 16px;
        border-radius: 12px;
        margin-top: 12px;
        flex-wrap: wrap;
        gap: 8px;
    }
    .pick-highlight {
        font-size: 1rem;
        font-weight: 800;
        color: #ffffff;
    }
    .ou-tag {
        font-size: 0.82rem;
        color: #94a3b8;
        background: rgba(255, 255, 255, 0.05);
        padding: 4px 10px;
        border-radius: 8px;
    }
    .prob-bar-bg {
        width: 100%;
        height: 6px;
        background: rgba(255, 255, 255, 0.08);
        border-radius: 999px;
        overflow: hidden;
        margin-top: 10px;
    }
    .prob-bar-fill {
        height: 100%;
        background: linear-gradient(90deg, #10b981, #3b82f6);
        border-radius: 999px;
    }
</style>
""", unsafe_allow_html=True)

MAPA_LIGAS = {
    "🏀 NBA (Baloncesto)": "nba",
    "🏒 NHL (Hockey sobre hielo)": "nhl",
    "🇪🇸 La Liga (España)": "futbol_laliga",
    "🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League": "futbol_premier",
    "🇮🇹 Serie A (Italia)": "futbol_seriea",
    "🇩🇪 Bundesliga": "futbol_bundesliga",
    "🇫🇷 Ligue 1": "futbol_ligue1",
    "🏆 Champions League": "futbol_champions",
    "🥈 Europa League": "futbol_europa",
    "🥉 Conference League": "futbol_conference",
    "🌎 Copa Libertadores": "futbol_libertadores",
    "🌎 Copa Sudamericana": "futbol_sudamericana",
    "🇲🇽 Liga MX": "futbol_ligamx",
    "🇧🇷 Brasileirão": "futbol_brasileirao"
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

def obtener_badge_html(prob):
    if prob >= 65:
        return '<span class="badge-alta">● CONFIANZA ALTA</span>'
    if prob >= 55:
        return '<span class="badge-media">● CONFIANZA MEDIA</span>'
    return '<span class="badge-parejo">● PARTIDO PAREJO</span>'

# --- CABECERA PRINCIPAL ---
st.markdown("""
<div class="hero-header">
    <div class="hero-title">⚡ SPORTS AI · PROYECCIONES</div>
    <div class="hero-sub">Modelos estadísticos en tiempo real · Monte Carlo & Distribución de Poisson</div>
</div>
""", unsafe_allow_html=True)

# --- CONTROLES SUPERIORES (ACCESIBLES EN MÓVIL Y PC) ---
col_sel, col_btn = st.columns([3.5, 1])
with col_sel:
    seleccion_nombre = st.selectbox("Competición", list(MAPA_LIGAS.keys()), label_visibility="collapsed")
with col_btn:
    if st.button("🔄 Actualizar", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

solo_alta_confianza = st.toggle("Filtrar solo jugadas sólidas (Probabilidad ≥ 55%)", value=False)
liga_codigo = MAPA_LIGAS[seleccion_nombre]

with st.spinner("Sincronizando partidos y métricas avanzadas..."):
    partidos, stats_db = cargar_datos_cacheados(liga_codigo)

if not partidos:
    st.info("No hay partidos programados hoy en esta competición. Selecciona otra liga arriba.")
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
            "extra": f"Total: {r['total_puntos_esperado']} pts · Ventaja +{abs(r['margen_esperado_local'])}",
            "detalle": f"Local {r['prob_local']}% vs Visita {r['prob_visita']}%"
        })
    elif liga_codigo == "nhl":
        r = analizar_nhl_poisson(s_loc["xGoalsPercentage"], s_vis["xGoalsPercentage"])
        ganador = local if r["prob_ml_local"] >= r["prob_ml_visita"] else visita
        prob_ganador = max(r["prob_ml_local"], r["prob_ml_visita"])
        linea_goles = f"OVER 5.5 ({r['prob_over_55']}%)" if r["prob_over_55"] >= 54 else f"UNDER 5.5 ({r['prob_under_55']}%)"
        analisis_partidos.append({
            "local": local, "visita": visita,
            "pick": f"Gana {ganador}", "prob": prob_ganador,
            "marcador": f"{r['goles_esperados_local']} - {r['goles_esperados_visita']}",
            "extra": f"Goles: {linea_goles}",
            "detalle": f"Local {r['prob_ml_local']}% vs Visita {r['prob_ml_visita']}%"
        })
    else:
        r = analizar_futbol_poisson(s_loc["gf_por_partido"], s_loc["gc_por_partido"], s_vis["gf_por_partido"], s_vis["gc_por_partido"])
        opciones = [(f"Gana {local}", r["prob_local"]), ("Empate", r["prob_empate"]), (f"Gana {visita}", r["prob_visita"])]
        mejor_pick, prob_ganador = max(opciones, key=lambda x: x[1])
        linea_goles = f"OVER 2.5 ({r['prob_over_25']}%)" if r["prob_over_25"] >= 54 else f"UNDER 2.5 ({r['prob_under_25']}%)"
        analisis_partidos.append({
            "local": local, "visita": visita,
            "pick": mejor_pick, "prob": prob_ganador,
            "marcador": f"{r['goles_esperados_local']} - {r['goles_esperados_visita']}",
            "extra": f"Goles: {linea_goles}",
            "detalle": f"L {r['prob_local']}% · E {r['prob_empate']}% · V {r['prob_visita']}%"
        })

# --- PARLAY RECOMENDADO DEL DÍA ---
if len(analisis_partidos) >= 2:
    top_picks = sorted(analisis_partidos, key=lambda x: x["prob"], reverse=True)[:3]
    prob_comb = 1.0
    for tp in top_picks:
        prob_comb *= (tp["prob"] / 100.0)

    items_html = ""
    for idx, tp in enumerate(top_picks, 1):
        items_html += f"""
        <div class="parlay-item">
            <div>
                <div style="font-weight:700; color:#f8fafc; font-size:0.92rem;">{idx}. {tp['pick']}</div>
                <div style="font-size:0.78rem; color:#94a3b8;">{tp['local']} vs {tp['visita']}</div>
            </div>
            <div style="font-weight:800; color:#fbbf24; font-size:0.95rem;">{tp['prob']}%</div>
        </div>
        """

    st.markdown(f"""
    <div class="parlay-box">
        <div class="parlay-title">
            <span>🔥 PARLAY DEL DÍA (TOP PICKS)</span>
            <span style="font-size:0.82rem; background:rgba(245,158,11,0.2); padding:3px 10px; border-radius:999px;">Acierto comb: {round(prob_comb*100, 1)}%</span>
        </div>
        {items_html}
    </div>
    """, unsafe_allow_html=True)

# --- LISTADO DE TARJETAS MODERNAS ---
mostrados = 0
for item in analisis_partidos:
    if solo_alta_confianza and item["prob"] < 55:
        continue
    mostrados += 1
    badge = obtener_badge_html(item["prob"])

    st.markdown(f"""
    <div class="match-card">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:14px;">
            <span style="font-size:0.75rem; color:#64748b; font-weight:600;">{item['detalle']}</span>
            {badge}
        </div>
        <div class="match-teams">
            <div class="team-name">{item['local']}</div>
            <div class="score-pill">
                <span class="score-label">Proyección</span>
                {item['marcador']}
            </div>
            <div class="team-name">{item['visita']}</div>
        </div>
        <div class="prob-bar-bg">
            <div class="prob-bar-fill" style="width: {min(int(item['prob']), 100)}%;"></div>
        </div>
        <div class="verdict-row">
            <div class="pick-highlight">🎯 {item['pick']}</div>
            <div class="ou-tag">{item['extra']}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

if mostrados == 0:
    st.warning("Ningún partido de hoy supera el filtro del 55%. Desactiva el interruptor superior para ver todos los juegos.")
