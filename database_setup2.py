import sqlite3
import os

# --- CONFIGURAÇÃO DE CAMINHOS ---
# Pega o caminho da pasta onde o script está e sobe um nível se necessário
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')
DB_PATH = os.path.join(DATA_DIR, 'motorinsight_v2.db')

def preparar_banco_v2():
    # GARANTE QUE A PASTA 'data' EXISTA (isso evita o erro 'unable to open')
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
        print(f"📁 Pasta criada: {DATA_DIR}")

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Limpa para começar a V2 do zero
        cursor.execute("DROP TABLE IF EXISTS veiculos")
        
        # Criação com as colunas técnicas que você observou nas divs internas
        cursor.execute('''
            CREATE TABLE veiculos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                marca TEXT, 
                modelo TEXT, 
                titulo TEXT, 
                preco REAL, 
                ano INTEGER, 
                km TEXT, 
                cor TEXT, 
                cambio TEXT, 
                combustivel TEXT, 
                portas TEXT, 
                potencia TEXT, 
                direcao TEXT, 
                tipo_veiculo TEXT, 
                url TEXT UNIQUE, 
                data_coleta DATETIME
            )
        ''')
        
        conn.commit()
        conn.close()
        print(f"✅ Banco V2 criado com sucesso em: {DB_PATH}")
        
    except sqlite3.Error as e:
        print(f"❌ Erro ao criar o banco: {e}")

if __name__ == "__main__":
    preparar_banco_v2()