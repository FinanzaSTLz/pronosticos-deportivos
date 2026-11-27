import numpy as np
from scipy.stats import poisson

def analizar_futbol_poisson(gf_local: float, gc_local: float, gf_visita: float, gc_visita: float, media_liga: float = 1.35):
    ataque_local = gf_local / media_liga
    defensa_local = gc_local / media_liga
    ataque_visita = gf_visita / media_liga
    defensa_visita = gc_visita / media_liga

    lambda_local = ataque_local * defensa_visita * media_liga * 1.12
    lambda_visita = ataque_visita * defensa_local * media_liga * 0.92

    prob_local = prob_empate = prob_visita = prob_over_25 = 0.0

    for g_loc in range(8):
        for g_vis in range(8):
            p = poisson.pmf(g_loc, lambda_local) * poisson.pmf(g_vis, lambda_visita)
            if g_loc > g_vis:
                prob_local += p
            elif g_loc == g_vis:
                prob_empate += p
            else:
                prob_visita += p
            if (g_loc + g_vis) > 2.5:
                prob_over_25 += p

    return {
        "goles_esperados_local": round(lambda_local, 2),
        "goles_esperados_visita": round(lambda_visita, 2),
        "prob_local": round(prob_local * 100, 2),
        "prob_empate": round(prob_empate * 100, 2),
        "prob_visita": round(prob_visita * 100, 2),
        "prob_over_25": round(prob_over_25 * 100, 2),
        "prob_under_25": round((1 - prob_over_25) * 100, 2)
    }

def analizar_nba_montecarlo(ortg_loc: float, drtg_loc: float, ortg_vis: float, drtg_vis: float, simulaciones: int = 10000):
    pace_estimado = 99.0
    pts_esperados_loc = ((ortg_loc + drtg_vis) / 2.0) * (pace_estimado / 100.0) + 1.4
    pts_esperados_vis = ((ortg_vis + drtg_loc) / 2.0) * (pace_estimado / 100.0) - 1.4

    rng = np.random.default_rng(42)
    sim_loc = rng.normal(pts_esperados_loc, 8.2, simulaciones)
    sim_vis = rng.normal(pts_esperados_vis, 8.2, simulaciones)

    prob_local = (np.sum(sim_loc > sim_vis) / simulaciones) * 100.0
    margen_esperado = float(np.mean(sim_loc - sim_vis))
    total_esperado = float(np.mean(sim_loc + sim_vis))

    return {
        "puntos_esperados_local": round(pts_esperados_loc, 1),
        "puntos_esperados_visita": round(pts_esperados_vis, 1),
        "margen_esperado_local": round(margen_esperado, 1),
        "total_puntos_esperado": round(total_esperado, 1),
        "prob_local": round(prob_local, 2),
        "prob_visita": round(100.0 - prob_local, 2)
    }

def analizar_nhl_poisson(xgf_pct_loc: float, xgf_pct_vis: float):
    media_goles_nhl = 3.05
    lambda_loc = media_goles_nhl * (xgf_pct_loc / 50.0) * 1.06
    lambda_vis = media_goles_nhl * (xgf_pct_vis / 50.0) * 0.96

    prob_reg_loc = prob_empate = prob_reg_vis = prob_over_55 = 0.0

    for g_loc in range(12):
        for g_vis in range(12):
            p = poisson.pmf(g_loc, lambda_loc) * poisson.pmf(g_vis, lambda_vis)
            if g_loc > g_vis:
                prob_reg_loc += p
            elif g_loc == g_vis:
                prob_empate += p
            else:
                prob_reg_vis += p
            if (g_loc + g_vis) > 5.5:
                prob_over_55 += p

    prob_ml_loc = prob_reg_loc + (prob_empate * 0.52)
    prob_ml_vis = prob_reg_vis + (prob_empate * 0.48)

    return {
        "goles_esperados_local": round(lambda_loc, 2),
        "goles_esperados_visita": round(lambda_vis, 2),
        "prob_ml_local": round(prob_ml_loc * 100, 2),
        "prob_ml_visita": round(prob_ml_vis * 100, 2),
        "prob_over_55": round(prob_over_55 * 100, 2),
        "prob_under_55": round((1 - prob_over_55) * 100, 2)
    }

def evaluar_valor_apuesta(probabilidad_modelo_pct: float, cuota_decimal: float, fraccion_kelly: float = 0.25):
    p = probabilidad_modelo_pct / 100.0
    q = 1.0 - p
    b = cuota_decimal - 1.0

    prob_implicita_casa = (1.0 / cuota_decimal) * 100.0
    cuota_justa = round(1.0 / p, 2) if p > 0 else 999.0
    ev_pct = ((p * cuota_decimal) - 1.0) * 100.0
    kelly_completo = ((b * p) - q) / b if b > 0 else 0.0
    stake_sugerido_pct = max(0.0, kelly_completo * fraccion_kelly * 100.0)

    return {
        "prob_modelo": round(probabilidad_modelo_pct, 2),
        "prob_casa": round(prob_implicita_casa, 2),
        "ventaja_edge": round(probabilidad_modelo_pct - prob_implicita_casa, 2),
        "cuota_ofrecida": cuota_decimal,
        "cuota_justa": cuota_justa,
        "ev_pct": round(ev_pct, 2),
        "tiene_valor": ev_pct > 2.0,
        "stake_kelly_pct": round(stake_sugerido_pct, 2)
    }

if __name__ == "__main__":
    print("Prueba Motor Fútbol:", analizar_futbol_poisson(2.1, 0.9, 1.3, 1.4))
    print("Prueba Motor NBA:", analizar_nba_montecarlo(120.5, 110.2, 113.0, 115.8))
    print("Prueba Motor NHL:", analizar_nhl_poisson(54.5, 48.2))
    print("Prueba +EV (60% modelo vs cuota 1.90):", evaluar_valor_apuesta(60.0, 1.90))
