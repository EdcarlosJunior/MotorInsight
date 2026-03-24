import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
import os
import time
import random
import sys

# Caminhos dinâmicos
PASTA_DO_SCRIPT = os.path.dirname(os.path.abspath(__file__))
OUTPUT_PATH = os.path.join(PASTA_DO_SCRIPT, 'lista_anuncios.txt')

def gerar_lista_por_quantidade():
    # 1. CAPTURA DO FRONT-END: Agora o slider representa a Qtd de Anúncios
    meta_anuncios = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    
    print(f"🎯 Meta de coleta: {meta_anuncios} novos anúncios.")
    
    options = uc.ChromeOptions()
    driver = uc.Chrome(options=options)
    
    url_base = "https://www.olx.com.br/autos-e-pecas/carros-vans-e-utilitarios"
    
    try:
        links_coletados_total = 0
        pagina_atual = 1
        
        # Loop de acumulação: continua enquanto não atingir a meta
        while links_coletados_total < meta_anuncios:
            url_alvo = f"{url_base}?o={pagina_atual}" if pagina_atual > 1 else url_base
            print(f"🔎 Vasculhando página {pagina_atual}... (Progresso: {links_coletados_total}/{meta_anuncios})")
            
            driver.get(url_alvo)
            time.sleep(random.uniform(5, 8)) 
            
            elementos = driver.find_elements(By.CSS_SELECTOR, 'a[data-testid="adcard-link"]')
            links_na_pagina = [e.get_attribute('href') for e in elementos if e.get_attribute('href')]
            
            # Carrega existentes para evitar duplicatas
            links_existentes = set()
            if os.path.exists(OUTPUT_PATH):
                with open(OUTPUT_PATH, 'r') as f:
                    for linha in f:
                        url_existente = linha.split(",")[0].strip() if "," in linha else linha.strip()
                        links_existentes.add(url_existente)

            # Filtra apenas os novos
            links_novos = [l for l in links_na_pagina if l not in links_existentes]
            
            if links_novos:
                data_agora = time.strftime("%d/%m/%Y %H:%M")
                with open(OUTPUT_PATH, 'a') as f:
                    for link in links_novos:
                        # Verifica se ainda precisamos de mais links antes de escrever
                        if links_coletados_total < meta_anuncios:
                            f.write(f"{link},{data_agora}\n")
                            links_coletados_total += 1
                        else:
                            break
            
            print(f"✨ Página {pagina_atual} processada. Novos links: {links_coletados_total}/{meta_anuncios}")
            
            # Se já batemos a meta, encerra o loop
            if links_coletados_total >= meta_anuncios:
                break
                
            # Se não bateu a meta, vai para a próxima página
            pagina_atual += 1
            if pagina_atual > 50: # Trava de segurança para não rodar infinito
                print("⚠️ Limite de 50 páginas atingido. Parando busca.")
                break
                
            time.sleep(random.uniform(3, 6))

        print(f"✅ Sucesso! {links_coletados_total} anúncios adicionados à fila.")

    except Exception as e:
        print(f"❌ Erro na varredura: {e}")
    finally:
        driver.quit()

if __name__ == "__main__":
    gerar_lista_por_quantidade()