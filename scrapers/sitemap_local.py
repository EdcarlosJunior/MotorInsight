import re
import os
import requests
import time
import sqlite3

def criar_banco_dados():
    """Cria a estrutura para o MotorInsight guardar os links reais."""
    conn = sqlite3.connect('motorinsight.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS links_anuncios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT UNIQUE,
            status TEXT DEFAULT 'pendente'
        )
    ''')
    conn.commit()
    return conn

def coletar_ofertas_reais():
    # 1. Preparação
    caminho_lista = 'lista_anuncios_identificados.txt'
    if not os.path.exists(caminho_lista):
        print(f"❌ Erro: O ficheiro {caminho_lista} não foi encontrado.")
        return

    conn = criar_banco_dados()
    cursor = conn.cursor()
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept-Language': 'pt-BR,pt;q=0.9'
    }

    # 2. Leitura dos modelos (as 'portas de entrada')
    with open(caminho_lista, 'r', encoding='utf-8') as f:
        modelos = [linha.strip() for linha in f.readlines() if linha.strip()]

    print(f"🚀 MotorInsight: A processar {len(modelos)} categorias de veículos...")

    for url in modelos:
        try:
            print(f"🔍 A procurar ofertas em: {url.split('/')[-1]}", end='\r')
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                # Regex para capturar o padrão de anúncio final (com ID numérico)
                # Exemplo: ...-1476382614
                anuncios = re.findall(r'https?://[a-z]+\.olx\.com\.br/[^<>\s]+-\d+', response.text)
                
                novos = 0
                for link in set(anuncios):
                    try:
                        cursor.execute('INSERT INTO links_anuncios (url) VALUES (?)', (link,))
                        novos += 1
                    except sqlite3.IntegrityError:
                        continue # Pula se o link já existir no banco
                
                conn.commit()
                if novos > 0:
                    print(f"✅ +{novos} ofertas encontradas para {url.split('/')[-1]}      ")
            
            # Pausa curta para não sobrecarregar o site e evitar bloqueios judiciais/técnicos
            time.sleep(1) 

        except Exception as e:
            print(f"\n⚠️ Falha ao aceder {url}: {e}")

    print("\n✨ Processo concluído! Os links reais estão no 'motorinsight.db'.")
    conn.close()

if __name__ == "__main__":
    coletar_ofertas_reais()