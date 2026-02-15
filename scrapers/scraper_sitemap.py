import requests
import xml.etree.ElementTree as ET
import gzip
import io
import time
import sqlite3
import re

def iniciar_banco():
    conn = sqlite3.connect('motorinsight.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS catalogo (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data_coleta TEXT,
            titulo TEXT,
            url TEXT UNIQUE,
            categoria TEXT
        )
    ''')
    conn.commit()
    return conn

def coletar_links_veiculos_olx():
    headers = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'}
    index_url = "https://www.olx.com.br/sitemap.xml"
    
    try:
        print(f"📡 Acessando índice central...")
        response = requests.get(index_url, headers=headers, timeout=15)
        
        # CORREÇÃO AQUI: Limpamos caracteres especiais que causam o erro 'undefined entity'
        # Removemos entidades XML mal formadas antes de processar
        xml_clean = re.sub(r'&(?!(amp|apos|quot|lt|gt);)', '&amp;', response.text)
        
        ns = {'ns': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
        root = ET.fromstring(xml_clean.encode('utf-8'))
        
        sitemaps_autos = [
            loc.text for loc in root.findall('.//ns:loc', ns) 
            if 'autos' in loc.text and loc.text.endswith('.gz')
        ]
        
        if not sitemaps_autos:
            return []

        # Pegamos o pacote de links de autos
        target_gz = sitemaps_autos[0]
        print(f"📦 Descompactando: {target_gz.split('/')[-1]}")
        
        gz_response = requests.get(target_gz, headers=headers)
        with gzip.GzipFile(fileobj=io.BytesIO(gz_response.content)) as f:
            gz_content = f.read().decode('utf-8', errors='ignore')
            
        # Limpeza extra no conteúdo do arquivo GZ
        gz_clean = re.sub(r'&(?!(amp|apos|quot|lt|gt);)', '&amp;', gz_content)
        urls_root = ET.fromstring(gz_clean.encode('utf-8'))
            
        links_veiculos = [
            loc.text for loc in urls_root.findall('.//ns:loc', ns) 
            if '/autos-e-pecas/carros-vans-e-utilitarios/' in loc.text
        ]
        
        return links_veiculos

    except Exception as e:
        print(f"❌ Erro na descoberta: {e}")
        return []

def processar_e_salvar(lista_urls, limite=25):
    conn = iniciar_banco()
    cursor = conn.cursor()
    headers = {'User-Agent': 'Mozilla/5.0'}
    
    print(f"🚀 Extraindo {limite} veículos reais para o catálogo...")
    sucessos = 0

    for url in lista_urls[:limite]:
        try:
            cursor.execute("SELECT id FROM catalogo WHERE url = ?", (url,))
            if cursor.fetchone(): continue

            res = requests.get(url, headers=headers, timeout=10)
            
            # Captura de título robusta com Regex (caso o HTML venha quebrado)
            titulo_match = re.search(r'<title>(.*?)</title>', res.text, re.IGNORECASE)
            titulo = titulo_match.group(1) if titulo_match else "Veículo"
            titulo = titulo.replace(" | OLX", "").strip()
            
            agora = time.strftime("%Y-%m-%d %H:%M:%S")
            
            cursor.execute(
                "INSERT INTO catalogo (data_coleta, titulo, url, categoria) VALUES (?, ?, ?, ?)",
                (agora, titulo, url, 'Carros/Vans')
            )
            
            print(f"   🚗 [SALVO NO DB]: {titulo[:50]}...")
            sucessos += 1
            conn.commit()
            time.sleep(1.2)
            
        except Exception as e:
            continue
    
    conn.close()
    return sucessos

if __name__ == "__main__":
    links = coletar_links_veiculos_olx()
    
    if links:
        print(f"📊 Encontrados {len(links)} links de veículos legítimos.")
        total = processar_e_salvar(links, limite=30)
        print(f"\n🏁 Catálogo MotorInsight atualizado com {total} novos veículos.")
    else:
        print("❌ Nenhum dado de veículo disponível no momento. Verifique a conexão.")