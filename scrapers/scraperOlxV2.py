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
        'Direção': 'N/A', 'Ano': 'N/A', 'Tipo de veículo': 'N/A', 'Marca': 'N/A', 'Modelo': 'N/A'
    }
    
    # Adicione 'Tipo de veículo' e 'Direção' nesta lista de busca:
    mapeamento = [
        'Câmbio', 'Combustível', 'Portas', 'Potência do motor', 
        'Quilometragem', 'Cor', 'Ano', 'Direção', 'Tipo de veículo', 'Marca', 'Modelo'
    ]

    for rotulo in mapeamento:
        try:
            # Esta é a lógica de "Pai" que discutimos para limpar o lixo invisível
            xpath = f"//span[contains(text(), '{rotulo}')]/parent::div"
            elemento_pai = driver.find_element(By.XPATH, xpath)
            texto_total = elemento_pai.text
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

def limpar_modelo(modelo_bruto, marca, titulo, detalhes):
    """
    Extrai o modelo real a partir do título e limpa a versão removendo 
    dados que já existem em outras colunas.
    """
    # 1. Normalização
    titulo_upper = titulo.upper()
    marca_upper = marca.upper()
    
    # 2. Identificar o Modelo: Buscamos a primeira palavra após a marca no título
    modelo_identificado = "N/A"
    # Procura a Marca + Espaço + Próxima Palavra
    match = re.search(rf"{re.escape(marca_upper)}\s+([\w-]+)", titulo_upper)
    if match:
        modelo_identificado = match.group(1)
    else:
        # Fallback caso não ache no título: pega a primeira palavra do campo modelo
        modelo_identificado = modelo_bruto.upper().replace(marca_upper, "").strip().split()[0] if modelo_bruto else "N/A"

    # 3. Criar a Versão por Subtração
    # Começamos com o texto do campo 'Modelo' da OLX que costuma ser mais completo que o título
    texto_versao = modelo_bruto.upper().replace(marca_upper, "").replace(modelo_identificado, "").strip()
    
    # Lista de termos que JÁ TEMOS em outros campos para remover da versão
    filtros = [
        detalhes.get('Ano', ''),
        detalhes.get('Combustível', ''),
        detalhes.get('Câmbio', ''),
        detalhes.get('Potência do motor', ''),
        'FLEX', 'GASOLINA', 'DIESEL', 'AUT.', 'AUTOMÁTICO', 'MANUAL', 
        '16V', '8V', '1.0', '1.4', '1.5', '1.6', '2.0', '4P', '2P', 'SEDAN', 'HATCH'
    ]

    for f in filtros:
        if f and f != 'N/A':
            # O regex \b garante que remova a palavra exata (evita erro em nomes compostos)
            texto_versao = re.sub(rf'\b{re.escape(str(f).upper())}\b', '', texto_versao).strip()

    # 4. Retorno final: Modelo limpo e Versão sem redundâncias
    return modelo_identificado.upper(), texto_versao.title()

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
            titulo TEXT, 
            preco REAL, 
            marca TEXT,
            modelo TEXT,
            versao TEXT,
            ano TEXT, 
            km TEXT, 
            cor TEXT, 
            cambio TEXT, 
            combustivel TEXT, 
            portas TEXT, 
            potencia TEXT, 
            direcao TEXT,
            tipo_veiculo TEXT,
            url TEXT PRIMARY KEY, 
            data_coleta TEXT
        )
    ''')

        for url in amostra:
            print(f"📡 Processando: {url}")
            driver.get(url)
            time.sleep(random.uniform(7, 10))
            limpar_obstaculos_da_tela(driver)
            
            titulo = driver.title.split('|')[0].strip()
            detalhes = extrair_detalhes_tecnicos(driver)

            marca_extraida = detalhes.get('Marca', 'N/A')
            modelo_extraido = detalhes.get('Modelo', 'N/A')
            
            modelo_limpo, versao_limpa = limpar_modelo(modelo_extraido, marca_extraida, titulo, detalhes)
            
            try:
                p_text = driver.find_element(By.XPATH, "//span[contains(text(), 'R$')]").text
                preco = float(re.search(r'R\$\s?([\d.]+)', p_text).group(1).replace('.', ''))
            except: preco = 0.0
            
            # --- BLOCO DE GRAVAÇÃO REFATORADO ---
            dados_veiculo = {
                'titulo': titulo,
                'preco': preco,
                'marca': marca_extraida,
                'modelo': modelo_limpo,        
                'versao': versao_limpa,
                'ano': detalhes['Ano'],
                'km': detalhes['Quilometragem'],
                'cor': detalhes['Cor'],
                'cambio': detalhes['Câmbio'],
                'combustivel': detalhes['Combustível'],
                'portas': detalhes['Portas'],
                'potencia': detalhes['Potência do motor'],
                'direcao': detalhes['Direção'],           
                'tipo_veiculo': detalhes['Tipo de veículo'],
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