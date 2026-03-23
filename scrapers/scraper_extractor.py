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
CAMINHO_LISTA_LINKS = os.path.join(PASTA_DO_SCRIPT, 'lista_anuncios.txt')

def gerenciar_lista(url_alvo, acao="remover"):
    """
    Remove links inválidos ou processados para manter a lista limpa.
    Funciona como um filtro de segurança para o seu arquivo organizado.
    """
    # 1. Verificação de Segurança: 
    # Se o arquivo de links não existir (foi deletado ou movido), a função para aqui para não dar erro.
    if not os.path.exists(CAMINHO_LISTA_LINKS): return
    
    # 2. Leitura (Carregando para a memória):
    # O 'with' garante que o arquivo seja aberto e fechado corretamente.
    # 'readlines()' lê todas as linhas do arquivo e as coloca em uma lista de Python (na memória RAM).
    with open(CAMINHO_LISTA_LINKS, 'r') as f:
        linhas = f.readlines()
    
    # 3. Escrita e Filtragem (O momento da "limpeza"):
    # Abrimos o arquivo em modo 'w' (write). Isso ESVAZIA o arquivo atual imediatamente.
    with open(CAMINHO_LISTA_LINKS, 'w') as f:
        for linha in linhas:
            # strip() remove espaços e quebras de linha (\n) para comparar apenas a URL.
            # Se a linha atual for DIFERENTE da URL que queremos remover, nós a escrevemos de volta.
            # Se for IGUAL (a url_alvo), o loop pula ela e ela "desaparece" do arquivo.
            if linha.strip() != url_alvo:
                f.write(linha)
    
    # 4. Feedback no Console:
    # Apenas para você saber visualmente que a limpeza aconteceu durante a execução.
    if acao == "remover":
        # Exibe apenas os primeiros 40 caracteres da URL para não poluir o terminal.
        print(f"🗑️ Link removido da lista (Expirado ou Inválido): {url_alvo[:40]}...")

def limpar_obstaculos_da_tela(driver):
    """Lógica da V2 + Fechamento do Banner de Financiamento"""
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
    
    amostra = random.sample(links_totais, min(len(links_totais), 2)) # número de amostra de links para teste

    opcoes = uc.ChromeOptions()
    opcoes.add_experimental_option("prefs", {"profile.default_content_setting_values.notifications": 2})
    driver = uc.Chrome(options=opcoes)
    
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

        # --- INÍCIO DO LOOP DE EXTRAÇÃO AJUSTADO ---
        for url in amostra:
            try: # NOVO: try interno para isolar cada link
                print(f"📡 Processando: {url}")
                driver.get(url)
                
                # Espera o carregamento e limpa a tela
                time.sleep(random.uniform(5, 8))
                limpar_obstaculos_da_tela(driver)

                # --- NOVA VERIFICAÇÃO DE RESILIÊNCIA ---
                # Se o anúncio foi removido, a OLX exibe "Ops!" ou redireciona
                if "Ops!" in driver.page_source or "anuncio-removido" in driver.current_url:
                    print(f"⏭️  PULANDO: Anúncio removido ou expirado.")
                    continue # Pula para o próximo link sem dar erro

                # --- EXTRAÇÃO DE DADOS ---
                # Pegamos o título da aba se o H1 falhar
                try:
                    titulo = driver.title.split('|')[0].strip()
                except:
                    titulo = "Veículo sem Título"

                # Captura de Preço Seguro
                try:
                    p_element = driver.find_element(By.XPATH, "//span[contains(text(), 'R$')]")
                    preco = float(re.search(r'R\$\s?([\d.]+)', p_element.text).group(1).replace('.', ''))
                except:
                    preco = 0.0

                detalhes = extrair_detalhes_tecnicos(driver)
                
                # Se não capturou o básico, pula para não poluir o banco
                if detalhes.get('Marca') == 'N/A':
                    print(f"⚠️  PULANDO: Tabela técnica não encontrada.")
                    continue

                marca_extraida = detalhes.get('Marca', 'N/A')
                modelo_extraido = detalhes.get('Modelo', 'N/A')
                
                # Sua função de limpeza de modelo (mantenha como está)
                modelo_limpo, versao_limpa = limpar_modelo(modelo_extraido, marca_extraida, titulo, detalhes)
                
                # Captura de Preço Segura
                try:
                    p_element = driver.find_element(By.XPATH, "//span[contains(text(), 'R$')]")
                    preco = float(re.search(r'R\$\s?([\d.]+)', p_element.text).group(1).replace('.', ''))
                except:
                    preco = 0.0

                # Preparação dos dados para o SQL
                dados_veiculo = {
                    'titulo': titulo, 'preco': preco, 'marca': marca_extraida,
                    'modelo': modelo_limpo, 'versao': versao_limpa, 'ano': detalhes['Ano'],
                    'km': detalhes['Quilometragem'], 'cor': detalhes['Cor'],
                    'cambio': detalhes['Câmbio'], 'combustivel': detalhes['Combustível'],
                    'portas': detalhes['Portas'], 'potencia': detalhes['Potência do motor'],
                    'direcao': detalhes['Direção'], 'tipo_veiculo': detalhes['Tipo de veículo'],
                    'url': url, 'data_coleta': time.strftime("%Y-%m-%d %H:%M:%S")
                }

                # Execução do SQL
                colunas = ', '.join(dados_veiculo.keys())
                placeholders = ', '.join(['?' for _ in dados_veiculo])
                sql = f"INSERT OR REPLACE INTO veiculos ({colunas}) VALUES ({placeholders})"

                cursor.execute(sql, list(dados_veiculo.values()))
                conexao.commit()
                
                print(f"✅ Salvo: {titulo[:20]} | Ano: {detalhes['Ano']} | Câmbio: {detalhes['Câmbio']}")

            except Exception as e:
                # Se qualquer coisa der errado (timeout, erro de seletor), 
                # apenas avisamos e continuamos para o próximo.
                print(f"🩹 CONTORNO: Erro ao processar link. Pulando para o próximo... ({e})")
                continue 

        # --- FIM DO LOOP ---

    except Exception as erro:
        print(f"❌ Erro crítico: {erro}")
    finally:
        driver.quit()
        conexao.close()

if __name__ == "__main__":
    iniciar_extracao_v2()