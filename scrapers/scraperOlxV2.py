import sqlite3
import os
import time
import re
import random
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By

# --- CONFIGURAÇÃO DE PASTAS E CAMINHOS ---
PASTA_DO_SCRIPT = os.path.dirname(os.path.abspath(__file__))
RAIZ_DO_PROJETO = os.path.dirname(PASTA_DO_SCRIPT)
CAMINHO_BANCO = os.path.join(RAIZ_DO_PROJETO, 'data', 'motorinsight_v2.db')
CAMINHO_LISTA_LINKS = os.path.join(PASTA_DO_SCRIPT, 'lista_anuncios_identificados.txt')

def limpar_obstaculos_da_tela(driver):
    """Remove banners e aceita termos de privacidade"""
    try:
        cookies = driver.find_elements(By.XPATH, "//button[contains(text(), 'Aceitar') or contains(text(), 'Concordo')]")
        if cookies: cookies[0].click()
        driver.execute_script("document.body.style.overflow = 'auto';")
    except: pass

def extrair_detalhes_tecnicos(driver):
    resultado = {
        'Câmbio': 'N/A', 'Combustível': 'N/A', 'Portas': 'N/A', 
        'Potência do motor': 'N/A', 'Quilometragem': '0', 'Cor': 'N/A',
        'Direção': 'N/A', 'Ano': 'N/A'
    }
    
    # Lista de rótulos que aparecem no seu HTML
    mapeamento = ['Câmbio', 'Combustível', 'Portas', 'Potência do motor', 
                  'Quilometragem', 'Cor', 'Direção', 'Ano']

    for rotulo in mapeamento:
        try:
            # 1. Localiza o span que contém o nome do campo (ex: "Potência do motor")
            # 2. Sobe para o elemento pai (a div que engloba o rótulo e o valor)
            elemento_pai = driver.find_element(By.XPATH, f"//span[contains(text(), '{rotulo}')]/parent::div")
            
            # 3. Pega todo o texto visível dentro dessa div
            texto_total = elemento_pai.text # Ex: "Potência do motor\n1.0"
            
            # 4. Remove o rótulo e limpa espaços e quebras de linha
            valor_limpo = texto_total.replace(rotulo, "").strip().split('\n')[0]
            
            if valor_limpo:
                resultado[rotulo] = valor_limpo
        except:
            continue
                
    return resultado

def extrair_direcao(driver):
    # Lista de possíveis rótulos para o mesmo dado
    labels_direcao = ["Direção", "Tipo de direção"]
    
    for rotulo in labels_direcao:
        try:
            # Busca flexível pelo texto do rótulo
            xpath = f"//span[contains(text(), '{rotulo}')]/parent::div"
            elemento = driver.find_element(By.XPATH, xpath)
            
            texto_bruto = elemento.text
            # Limpeza: remove o rótulo e pega apenas o valor (ex: Hidráulica)
            valor = texto_bruto.replace(rotulo, "").strip().split('\n')[0]
            
            if valor and valor.lower() != 'n/a':
                return valor # Retorna o primeiro que encontrar com sucesso
        except:
            continue
            
    return "N/A" # Se nenhum dos dois funcionar

def iniciar_extracao_v2():
    print("🚀 MotorInsight V2 - Extração de Precisão (Âncora de Rótulos)")

    if not os.path.exists(os.path.dirname(CAMINHO_BANCO)):
        os.makedirs(os.path.dirname(CAMINHO_BANCO))

    with open(CAMINHO_LISTA_LINKS, 'r') as f:
        links_totais = [l.strip() for l in f.readlines() if l.strip()]
    
    amostra = random.sample(links_totais, min(len(links_totais), 1))

    opcoes = uc.ChromeOptions()
    opcoes.add_experimental_option("prefs", {"profile.default_content_setting_values.notifications": 2})
    driver = uc.Chrome(options=opcoes, version_main=144)
    
    try:
        conexao = sqlite3.connect(CAMINHO_BANCO)
        cursor = conexao.cursor()
        
        # Criação da tabela com todas as colunas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS veiculos (
                titulo TEXT, preco REAL, ano TEXT, km TEXT, cor TEXT, 
                cambio TEXT, combustivel TEXT, portas TEXT, 
                potencia TEXT, url TEXT PRIMARY KEY, data_coleta TEXT
            )
        ''')

        for url in amostra:
            print(f"📡 Processando: {url}")
            driver.get(url)
            time.sleep(random.uniform(7, 10))
            limpar_obstaculos_da_tela(driver)
            
            titulo = driver.title.split('|')[0].strip()
            detalhes = extrair_detalhes_tecnicos(driver)
            
            try:
                p_text = driver.find_element(By.XPATH, "//span[contains(text(), 'R$')]").text
                preco = float(re.search(r'R\$\s?([\d.]+)', p_text).group(1).replace('.', ''))
            except: preco = 0.0

            # --- BLOCO DE GRAVAÇÃO REFATORADO ---
            dados_veiculo = {
                'titulo': titulo,
                'preco': preco,
                'ano': detalhes['Ano'],
                'km': detalhes['Quilometragem'],
                'cor': detalhes['Cor'],
                'cambio': detalhes['Câmbio'],
                'combustivel': detalhes['Combustível'],
                'portas': detalhes['Portas'],
                'potencia': detalhes['Potência do motor'],
                'url': url,
                'data_coleta': time.strftime("%Y-%m-%d %H:%M:%S")
            }

            colunas = ', '.join(dados_veiculo.keys())
            placeholders = ', '.join(['?' for _ in dados_veiculo])
            sql = f"INSERT OR REPLACE INTO veiculos ({colunas}) VALUES ({placeholders})"

            cursor.execute(sql, list(dados_veiculo.values()))
            conexao.commit()
            print(f"✅ Salvo: {titulo[:20]} | Ano: {detalhes['Ano']} | Câmbio: {detalhes['Câmbio']}")

    except Exception as erro:
        print(f"❌ Erro crítico: {erro}")
    finally:
        driver.quit()
        conexao.close()

if __name__ == "__main__":
    iniciar_extracao_v2()