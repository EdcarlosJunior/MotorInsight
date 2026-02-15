import sqlite3
import os
import time
import re
import random
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# --- CONFIGURAÇÃO DE PASTAS E CAMINHOS ---
PASTA_DO_SCRIPT = os.path.dirname(os.path.abspath(__file__))
RAIZ_DO_PROJETO = os.path.dirname(PASTA_DO_SCRIPT)

# Define onde o banco e a lista de links estão
CAMINHO_BANCO = os.path.join(RAIZ_DO_PROJETO, 'data', 'motorinsight_v2.db')
CAMINHO_LISTA_LINKS = os.path.join(PASTA_DO_SCRIPT, 'lista_anuncios_identificados.txt')

def limpar_obstaculos_da_tela(driver):
    """Remove banners de financiamento e aceita termos de privacidade"""
    try:
        # 1. Aceitar Cookies/Privacidade
        cookies = driver.find_elements(By.XPATH, "//button[contains(text(), 'Aceitar') or contains(text(), 'Concordo')]")
        if cookies:
            cookies[0].click()
            time.sleep(1)

        # 2. Fechar Banners de Financiamento (procurando pelo 'X' de fechar)
        botoes_fechar = driver.find_elements(By.XPATH, "//button[contains(@class, 'close') or @aria-label='Fechar']")
        for botao in botoes_fechar:
            if botao.is_displayed():
                botao.click()
                time.sleep(1)

        # 3. Limpeza via JavaScript: remove camadas escuras e restaura a rolagem
        driver.execute_script("""
            var sobreposicoes = document.querySelectorAll('[class*="modal"], [class*="Overlay"], [class*="portal"], [class*="Dialog"]');
            sobreposicoes.forEach(function(elemento) { elemento.remove(); });
            document.body.style.overflow = 'auto'; 
        """)
    except:
        pass

def extrair_detalhes_tecnicos(driver):
    """Mapeia os dados de Câmbio, Motor, Cor, etc. na página"""
    resultado = {
        'Câmbio': 'N/A', 'Combustível': 'N/A', 'Portas': 'N/A', 
        'Potência do motor': 'N/A', 'Quilometragem': '0', 'Cor': 'N/A'
    }
    try:
        # Busca elementos que costumam conter as etiquetas técnicas
        elementos = driver.find_elements(By.XPATH, "//span | //div | //dt | //dd")
        lista_de_textos = [el.text for el in elementos if el.text]
        
        for i, texto in enumerate(lista_de_textos):
            chave = texto.replace(":", "").strip()
            if chave in resultado and i + 1 < len(lista_de_textos):
                resultado[chave] = lista_de_textos[i+1].strip()
    except:
        pass
    return resultado

def iniciar_extracao_v2():
    print("🚀 MotorInsight V2 - Iniciando Processamento...")

    # Garante que a pasta 'data' existe para o banco não dar erro
    pasta_data = os.path.dirname(CAMINHO_BANCO)
    if not os.path.exists(pasta_data):
        os.makedirs(pasta_data)

    if not os.path.exists(CAMINHO_LISTA_LINKS):
        print(f"❌ Erro: Arquivo de links não encontrado em {CAMINHO_LISTA_LINKS}")
        return

    # 1. Carregar links do arquivo
    with open(CAMINHO_LISTA_LINKS, 'r') as f:
        todos_os_links = [linha.strip() for linha in f.readlines() if linha.strip()]
    
    # 2. Selecionar Amostra Aleatória para o estudo
    quantidade_teste = min(len(todos_os_links), 5)
    amostra_aleatoria = random.sample(todos_os_links, quantidade_teste)
    print(f"🎲 Processando {quantidade_teste} anúncios aleatórios.")

    # 3. Configurar Navegador (Bloqueio de Notificações e Pop-ups)
    opcoes = uc.ChromeOptions()
    preferencias = {
        "profile.managed_default_content_settings.images": 2, # Sem imagens para ser mais rápido
        "profile.default_content_setting_values.notifications": 2, # Bloqueia notificações
        "profile.default_content_setting_values.geolocation": 2    # Bloqueia pedido de localização
    }
    opcoes.add_experimental_option("prefs", preferencias)
    opcoes.add_argument("--disable-notifications")
    
    driver = uc.Chrome(options=opcoes, version_main=144)
    
    try:
        conexao = sqlite3.connect(CAMINHO_BANCO)
        cursor = conexao.cursor()
        print(f"🗄️ Conectado ao banco: {CAMINHO_BANCO}")

        for contador, url in enumerate(amostra_aleatoria):
            print(f"\n📡 [{contador+1}/{quantidade_teste}] Acessando: {url}")
            
            driver.get(url)
            time.sleep(random.uniform(7, 10)) # Espera carregar os detalhes técnicos
            
            # Limpa banners que impedem a visão do robô
            limpar_obstaculos_da_tela(driver)
            
            # Coleta as informações
            titulo = driver.title.split('|')[0].strip()
            detalhes = extrair_detalhes_tecnicos(driver)
            
            try:
                preco_texto = driver.find_element(By.XPATH, "//span[contains(text(), 'R$')]").text
                preco = float(re.search(r'R\$\s?([\d.]+)', preco_texto).group(1).replace('.', ''))
            except:
                preco = 0.0

            # Grava no banco de dados
            cursor.execute('''
                INSERT OR REPLACE INTO veiculos 
                (titulo, preco, km, cor, cambio, combustivel, url, data_coleta) 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                titulo, preco, detalhes['Quilometragem'], detalhes['Cor'],
                detalhes['Câmbio'], detalhes['Combustível'], url, time.strftime("%Y-%m-%d %H:%M:%S")
            ))
            
            conexao.commit()
            print(f"✅ Salvo: {titulo[:30]}... | Câmbio: {detalhes['Câmbio']}")

    except Exception as erro:
        print(f"❌ Erro crítico: {erro}")
    
    finally:
        print("\n🏁 Processo finalizado.")
        driver.quit()
        conexao.close()

if __name__ == "__main__":
    iniciar_extracao_v2()