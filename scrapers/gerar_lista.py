import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
import os
import time
import random

# Caminhos dinâmicos
PASTA_DO_SCRIPT = os.path.dirname(os.path.abspath(__file__))
OUTPUT_PATH = os.path.join(PASTA_DO_SCRIPT, 'lista_anuncios.txt')

# CONFIGURAÇÃO
LIMITE_DE_ANUNCIOS = 10 

def gerar_lista_ampla_aleatoria():
    print(f"🎲 Iniciando gerador de amostra (Limite: {LIMITE_DE_ANUNCIOS})")
    
    options = uc.ChromeOptions()
    # REMOVIDO version_main=144 para evitar o erro de SessionNotCreated
    driver = uc.Chrome(options=options)
    
    url_base = "https://www.olx.com.br/autos-e-pecas/carros-vans-e-utilitarios"
    
    try:
        driver.get(url_base)
        time.sleep(random.uniform(5, 8))
        
        # Coleta links de anúncios
        elementos = driver.find_elements(By.CSS_SELECTOR, 'a[data-testid="adcard-link"]')
        links_detectados = [e.get_attribute('href') for e in elementos if e.get_attribute('href')]
        
        # Evita duplicados comparando com o que já existe no TXT
        links_existentes = set()
        if os.path.exists(OUTPUT_PATH):
            with open(OUTPUT_PATH, 'r') as f:
                links_existentes = set(l.strip() for l in f.readlines())

        links_novos = [l for l in links_detectados if l not in links_existentes]
        
        if links_novos:
            amostra = random.sample(links_novos, min(len(links_novos), LIMITE_DE_ANUNCIOS))
            with open(OUTPUT_PATH, 'a') as f: # 'a' para adicionar ao final
                for link in amostra:
                    f.write(f"{link}\n")
            print(f"✅ {len(amostra)} novos links adicionados!")
        else:
            print("🧊 Nenhum link novo encontrado.")

    except Exception as e:
        print(f"❌ Erro: {e}")
    finally:
        driver.quit()

if __name__ == "__main__":
    gerar_lista_ampla_aleatoria()