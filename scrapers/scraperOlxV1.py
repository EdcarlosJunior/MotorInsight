import sqlite3
import os
import time
import re
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, 'data', 'motorinsight.db')

def parsear_titulo(texto):
    padrao = r'^(\w+)\s+(.*)\s+(\d{4})$'
    match = re.search(padrao, texto.strip())
    if match:
        return match.group(1), match.group(2), match.group(3)
    return "Indefinida", texto, "N/A"

def limpar_obstaculos(driver):
    """Remove banners de privacidade e rola a página para carregar elementos"""
    try:
        # Clica no botão de aceitar cookies
        botoes = driver.find_elements(By.XPATH, "//button[contains(text(), 'Aceitar') or contains(text(), 'Concordo') or @id='onetrust-accept-btn-handler']")
        if botoes:
            driver.execute_script("arguments[0].click();", botoes[0])
            print("🛡️ Banner de privacidade removido via JS.")
            time.sleep(3) # Tempo para o overlay sumir
        
        # Rola a página um pouco para baixo (isso ajuda a 'acordar' o carregamento dinâmico)
        driver.execute_script("window.scrollBy(0, 400);")
        time.sleep(2)
    except:
        pass

def scraper_detalhes_validado():
    options = uc.ChromeOptions()
    prefs = {"profile.managed_default_content_settings.images": 2}
    options.add_experimental_option("prefs", prefs)
    
    driver = uc.Chrome(options=options, version_main=144)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    try:
        with open(os.path.join(BASE_DIR, 'lista_anuncios_identificados.txt'), 'r') as f:
            links = [l.strip() for l in f.readlines() if l.strip()]
    except: return

    amostra = links[4:5] 

    for url_parcial in amostra:
        url = url_parcial if url_parcial.startswith('http') else f"https://www.olx.com.br/{url_parcial.lstrip('/')}"
        
        try:
            print(f"\n📡 Acessando: {url}")
            driver.get(url)
            time.sleep(6)
            
            limpar_obstaculos(driver)

            # --- BUSCA DO CARD MAIS RESILIENTE ---
            # Tentamos encontrar os cards usando a classe comum de itens da lista
            wait = WebDriverWait(driver, 15)
            cards = wait.until(EC.presence_of_all_elements_located((By.XPATH, "//div[contains(@class, 'olx-adcard')] | //div[@data-qa='ad-item']")))
            
            if not cards:
                print("⚠️ Nenhum card encontrado na página.")
                continue

            card = cards[0] # Focamos no primeiro para o teste
            
            # Extração via tag <a> que você identificou como a fonte correta
            link_tag = card.find_element(By.TAG_NAME, "a")
            titulo_bruto = link_tag.get_attribute("title")
            
            if not titulo_bruto: # Fallback caso o title esteja vazio
                titulo_bruto = card.find_element(By.TAG_NAME, "h2").text

            marca, modelo, ano = parsear_titulo(titulo_bruto)
            
            # Captura de Preço e Atributos
            texto_card = card.text
            preco_m = re.search(r'R\$\s?([\d.]+)', texto_card)
            preco = float(preco_m.group(1).replace('.', '')) if preco_m else 0.0
            
            km_m = re.search(r'([\d.]+)\s*km', texto_card, re.IGNORECASE)
            km = km_m.group(1) if km_m else "0"

            cor_m = re.search(r'(Branco|Preto|Prata|Cinza|Vermelho|Azul|Amarelo|Verde|Bege)', texto_card, re.IGNORECASE)
            cor = cor_m.group(1) if cor_m else "Não informada"

            # Validação Final
            if ano != "N/A" and int(ano) <= 2026:
                agora = time.strftime("%Y-%m-%d %H:%M:%S")
                cursor.execute('''
                    INSERT OR REPLACE INTO veiculos 
                    (marca, modelo, titulo, preco, cor, ano, km, url, data_coleta) 
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (marca, modelo, titulo_bruto, preco, cor, int(ano), km, url, agora))
                conn.commit()
                print(f"✅ DADO REAL CAPTURADO: {marca} {modelo} {ano} - R$ {preco}")
            else:
                print(f"⚠️ Dado descartado por inconsistência (Ano: {ano})")

        except Exception as e:
            print(f"⚠️ Erro ao processar: {str(e)[:50]}...")

    driver.quit()
    conn.close()

if __name__ == "__main__":
    scraper_detalhes_validado()