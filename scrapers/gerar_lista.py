import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
import os
import time
import random

# Caminhos
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_PATH = os.path.join(BASE_DIR, 'lista_anuncios_identificados.txt')

# CONFIGURAÇÃO DA AMOSTRAGEM
LIMITE_DE_ANUNCIOS = 20  # O número máximo de links que você quer salvar

def gerar_lista_ampla_aleatoria():
    print(f"🎲 Iniciando gerador de amostra aleatória (Limite: {LIMITE_DE_ANUNCIOS})")
    
    options = uc.ChromeOptions()
    options.add_argument("--headless") # Roda sem abrir a janela
    driver = uc.Chrome(options=options, version_main=144)
    
    # Categoria Geral de Carros (Abordagem Ampla)
    url_base = "https://www.olx.com.br/autos-e-pecas/carros-vans-e-utilitarios"
    
    try:
        driver.get(url_base)
        time.sleep(5)
        
        # 1. Coletar todos os links visíveis na primeira página
        elementos = driver.find_elements(By.CSS_SELECTOR, 'a[data-testid="adcard-link"]')
        links_totais = [e.get_attribute('href') for e in elementos if e.get_attribute('href')]
        
        print(f"📦 Total de anúncios detectados na página: {len(links_totais)}")
        
        # 2. Aplicar a Amostragem Aleatória
        if len(links_totais) > LIMITE_DE_ANUNCIOS:
            amostra_final = random.sample(links_totais, LIMITE_DE_ANUNCIOS)
        else:
            amostra_final = links_totais
            random.shuffle(amostra_final) # Apenas embaralha se for menor que o limite

        # 3. Salvar o arquivo estático
        with open(OUTPUT_PATH, 'w') as f:
            for link in amostra_final:
                f.write(f"{link}\n")
        
        print(f"✅ Arquivo criado com {len(amostra_final)} links aleatórios!")
        print(f"📍 Local: {OUTPUT_PATH}")

    except Exception as e:
        print(f"❌ Erro ao gerar lista: {e}")
    finally:
        driver.quit()

if __name__ == "__main__":
    gerar_lista_ampla_aleatoria()