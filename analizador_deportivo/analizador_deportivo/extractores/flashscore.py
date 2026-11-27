from playwright.sync_api import sync_playwright

URLS_FLASHSCORE = {
    "nba": "https://www.flashscore.com/basketball/usa/nba/",
    "nhl": "https://www.flashscore.com/hockey/usa/nhl/",
    "futbol_laliga": "https://www.flashscore.com/football/spain/laliga/",
    "futbol_premier": "https://www.flashscore.com/football/england/premier-league/",
    "futbol_champions": "https://www.flashscore.com/football/europe/champions-league/"
}

def obtener_partidos_flashscore(liga: str):
    url = URLS_FLASHSCORE.get(liga.lower())
    if not url:
        return {"error": f"Liga '{liga}' no soportada en Flashscore."}

    partidos = []
    with sync_playwright() as p:
        navegador = p.chromium.launch(headless=True)
        pagina = navegador.new_page(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        pagina.goto(url, timeout=30000)
        pagina.wait_for_selector(".event__match", timeout=15000)

        elementos = pagina.query_selector_all(".event__match")[:10]
        for el in elementos:
            texto = el.inner_text().replace("\n", " | ")
            partidos.append(texto)

        navegador.close()
    return partidos

if __name__ == "__main__":
    print("Conectando con Flashscore NBA (usando Chromium en segundo plano)...")
    lista = obtener_partidos_flashscore("nba")
    print(f"Extracción exitosa. Primeros {len(lista)} registros leídos:")
    for item in lista[:5]:
        print(" -", item)
