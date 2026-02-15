import sqlite3
import os

def padronizar_banco():
    # Caminho para o banco oficial na pasta data
    caminho_db = os.path.join('data', 'motorinsight.db')
    
    if not os.path.exists('data'):
        os.makedirs('data')
        
    conn = sqlite3.connect(caminho_db)
    cursor = conn.cursor()

    print("🛠️  Iniciando padronização do MotorInsight...")

    # 1. Criar a tabela 'veiculos' (Generalizada)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS veiculos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT,
            preco REAL,
            ano INTEGER,
            km INTEGER,
            url TEXT UNIQUE,
            data_coleta TEXT
        )
    ''')

    # 2. Criar a tabela 'origem' (Para fins de prova/auditoria)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS origem (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url_fonte TEXT,
            data_acesso TEXT,
            status_coleta TEXT
        )
    ''')

    # 3. Se a tabela antiga 'anuncios_veiculos' existir, migrar os dados
    try:
        cursor.execute("INSERT OR IGNORE INTO veiculos (url) SELECT url FROM anuncios_veiculos")
        print("✅ Dados migrados de 'anuncios_veiculos' para 'veiculos'.")
    except sqlite3.OperationalError:
        print("ℹ️  Tabela antiga 'anuncios_veiculos' não encontrada. Pulando migração.")

    conn.commit()
    conn.close()
    print("✨ Banco de dados pronto e generalizado!")

if __name__ == "__main__":
    padronizar_banco()