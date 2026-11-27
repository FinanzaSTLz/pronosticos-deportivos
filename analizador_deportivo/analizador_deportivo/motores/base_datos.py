import sqlite3
from datetime import datetime

DB_PATH = "historial_analisis.db"

def inicializar_bd():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS predicciones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha_registro TEXT,
            deporte TEXT,
            partido TEXT,
            seleccion TEXT,
            prob_modelo REAL,
            cuota_ofrecida REAL,
            cuota_justa REAL,
            ev_pct REAL,
            stake_kelly_pct REAL,
            estado TEXT DEFAULT 'PENDIENTE'
        )
    """)
    # Migrar tabla existente si aún no tiene la columna 'estado'
    cursor.execute("PRAGMA table_info(predicciones)")
    columnas = [col[1] for col in cursor.fetchall()]
    if "estado" not in columnas:
        cursor.execute("ALTER TABLE predicciones ADD COLUMN estado TEXT DEFAULT 'PENDIENTE'")
    conn.commit()
    conn.close()

def guardar_prediccion(deporte: str, partido: str, seleccion: str, resultado_ev: dict):
    inicializar_bd()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO predicciones (
            fecha_registro, deporte, partido, seleccion,
            prob_modelo, cuota_ofrecida, cuota_justa, ev_pct, stake_kelly_pct, estado
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'PENDIENTE')
    """, (
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        deporte,
        partido,
        seleccion,
        float(resultado_ev["prob_modelo"]),
        float(resultado_ev["cuota_ofrecida"]),
        float(resultado_ev["cuota_justa"]),
        float(resultado_ev["ev_pct"]),
        float(resultado_ev["stake_kelly_pct"])
    ))
    conn.commit()
    conn.close()

def obtener_historial():
    inicializar_bd()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, fecha_registro, deporte, partido, seleccion, cuota_ofrecida, ev_pct, stake_kelly_pct, estado FROM predicciones ORDER BY id DESC")
    filas = cursor.fetchall()
    conn.close()
    return filas

def actualizar_resultado(id_apuesta: int, nuevo_estado: str):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("UPDATE predicciones SET estado = ? WHERE id = ?", (nuevo_estado.upper(), id_apuesta))
    conn.commit()
    conn.close()

def calcular_estadisticas_roi():
    filas = obtener_historial()
    total_apostado_unidades = 0.0
    beneficio_neto_unidades = 0.0
    ganadas = perdidas = pendientes = 0

    for f in filas:
        cuota, stake, estado = f[5], f[7], f[8]
        if estado == "GANADA":
            ganadas += 1
            total_apostado_unidades += stake
            beneficio_neto_unidades += stake * (cuota - 1.0)
        elif estado == "PERDIDA":
            perdidas += 1
            total_apostado_unidades += stake
            beneficio_neto_unidades -= stake
        else:
            pendientes += 1

    resueltas = ganadas + perdidas
    win_rate = (ganadas / resueltas * 100.0) if resueltas > 0 else 0.0
    yield_pct = (beneficio_neto_unidades / total_apostado_unidades * 100.0) if total_apostado_unidades > 0 else 0.0

    return {
        "total_registros": len(filas),
        "ganadas": ganadas,
        "perdidas": perdidas,
        "pendientes": pendientes,
        "win_rate_pct": round(win_rate, 2),
        "unidades_arriesgadas": round(total_apostado_unidades, 2),
        "beneficio_neto_unidades": round(beneficio_neto_unidades, 2),
        "yield_pct": round(yield_pct, 2)
    }
