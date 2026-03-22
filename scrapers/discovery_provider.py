import os
import time
import random
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By

# --- CONFIGURAÇÃO DE CAMINHOS ---
PASTA_DO_SCRIPT = os.path.dirname(os.path.abspath(__file__))
CAMINHO_LISTA_LINKS = os.path.join(PASTA_DO_SCRIPT, 'lista_anuncios_identificados.txt')

def limpar_obstaculos_da_tela(driver):
    """Remove banners de cookies para liberar a visão do robô"""
    try:
        cookies = driver.find_elements(By.XPATH, "//button[contains(text(), 'Aceitar') or contains(text(), 'Concordo')]")
        if cookies: 
            cookies[0].click()
            time.sleep(1)
    except: pass

def capturar_novos_links():
    """Acessa a busca da OLX e atualiza a lista de links no TXT"""
    print("🚀 MotorInsight V1 - Atualizador de Lista de Anúncios")
    
    # URL de busca (ajuste os filtros conforme sua necessidade no site da OLX)
    URL_BUSCA = "https://www.olx.com.br/autos-e-pecas/carros-vans-e-utilitarios/estado-sp"

    opcoes = uc.ChromeOptions()
    # Removemos a trava de versão para evitar o erro SessionNotCreatedException
    driver = uc.Chrome(options=opcoes)

    try:
        print(f"🔎 Acessando página de busca: {URL_BUSCA}")
        driver.get(URL_BUSCA)
        time.sleep(random.uniform(5, 10))
        limpar_obstaculos_da_tela(driver)

        # Simula uma rolagem de tela para carregar anúncios preguiçosos (lazy load)
        driver.execute_script("window.scrollTo(0, 800);")
        time.sleep(2)

        # Captura todos os links de anúncios na página
        elementos = driver.find_elements(By.XPATH, "//a[contains(@href, 'olx.com.br/autos-e-pecas/carros-vans-e-utilitarios')]")
        
        # Filtra para pegar apenas links que pareçam anúncios reais e remove duplicatas da página atual
        links_capturados = []
        for el in elementos:
            link = el.get_attribute('href')
            if link and "anuncio" not in link: # Evita links institucionais ou de ajuda
                links_capturados.append(link)
        
        links_unicos_da_pagina = list(set(links_capturados))
        print(f"📦 Encontrados {len(links_unicos_da_pagina)} links na página atual.")

        # --- LÓGICA DE ATUALIZAÇÃO DO ARQUIVO TXT ---
        
        # 1. Lê os links que já existem para não repetir
        links_existentes = set()
        if os.path.exists(CAMINHO_LISTA_LINKS):
            with open(CAMINHO_LISTA_LINKS, 'r') as f:
                links_existentes = set(linha.strip() for linha in f.readlines())

        # 2. Identifica apenas o que é novo
        links_novos = [l for l in links_unicos_da_pagina if l not in links_existentes]

        # 3. Adiciona ao arquivo (modo 'a' de append)
        if links_novos:
            with open(CAMINHO_LISTA_LINKS, 'a') as f:
                for link in links_novos:
                    f.write(f"{link}\n")
            print(f"✅ SUCESSO: {len(links_novos)} novos links adicionados à sua lista!")
        else:
            print("🧊 Nenhuma novidade encontrada. Sua lista já está atualizada.")

    except Exception as e:
        print(f"❌ Erro durante a atualização da lista: {e}")
    finally:
        driver.quit()
        print("🏁 Processo de atualização finalizado.")

if __name__ == "__main__":
    capturar_novos_links()