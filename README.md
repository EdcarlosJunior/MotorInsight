MotorInsight - Mineração de Dados Automotivos
Este projeto é um protótipo de estudo focado na coleta, estruturação e análise de dados do mercado automobilístico brasileiro. O projeto evoluiu de uma coleta simples de links para uma extração técnica detalhada com persistência em banco de dados.

📌 Evolução do Projeto
Versão 1.0: Identificação e Mapeamento
A primeira fase do projeto teve como objetivo principal o "discovery" (descoberta).

Foco: Coleta massiva de URLs de anúncios.

Saída: Geração do arquivo lista_anuncios_identificados.txt.

Lógica: O script navegava pelas páginas de resultados para identificar quais veículos estavam disponíveis, servindo como base de dados primária para a próxima fase.

Versão 2.0: Extração Técnica e Inteligência (Atual)
A segunda versão transformou o projeto em uma ferramenta de análise de dados estruturados.

Navegação Profunda: O robô acessa cada URL individualmente para extrair o conteúdo técnico interno.

Dados Coletados: Além de título e preço, agora são extraídos: Câmbio, Tipo de Combustível, Quilometragem e Cor.

Banco de Dados: Implementação de persistência com SQLite3, permitindo consultas complexas e histórico de preços.

Tratamento de Interface: Introdução de rotinas inteligentes para:

Fechar banners de financiamento automaticamente.

Aceitar políticas de cookies/privacidade.

Bloquear notificações nativas do navegador.

Amostragem Aleatória: Implementação de lógica estatística para processar amostras randômicas da lista total, garantindo diversidade nos dados.

🛠️ Tecnologias
Linguagem: Python 3.12+

Automação: Selenium & Undetected-Chromedriver (para simulação de comportamento humano).

Dados: SQLite3 & Expressões Regulares (Regex).

📂 Estrutura de Pastas
/scrapers: Scripts de automação (V1 e V2).

/data: Armazenamento do banco de dados motorinsight_v2.db.

lista_anuncios_identificados.txt: Base de dados de links gerada pela V1.

⚖️ Nota Ética e Jurídica
Este protótipo foi construído respeitando as boas práticas de automação, utilizando intervalos de tempo (delays) que simulam a navegação humana e focando exclusivamente em dados de acesso público. O projeto visa o estudo técnico de engenharia de dados e análise de mercado.