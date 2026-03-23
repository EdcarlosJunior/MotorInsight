# 🚀 MotorInsight - Engenharia de Dados Automotivos

Este projeto é um protótipo de estudo focado na coleta, estruturação e análise de dados do mercado automobilístico brasileiro. A versão atual (V2) evoluiu para uma extração técnica de precisão com inteligência para normalização de dados e gerenciamento dinâmico de filas.

## 📂 Arquitetura de Descoberta e Alimentação

O sistema de coleta é dividido em etapas modulares para garantir escalabilidade e organização:

### 1. discovery_provider.py (O Provedor de Fontes)
Atua como o "mapa" do projeto. Em vez de URLs fixas, este provedor centraliza as regras de busca.
* **Função**: Construir URLs de listagem da OLX com base em filtros como Estado, categoria e termos de busca (ex: "Nissan Sentra").
* **Versatilidade**: Permite alterar o alvo da pesquisa (mudar de região ou modelo) em um único ponto central sem afetar a lógica dos robôs.

### 2. gerar_lista.py (O Alimentador de Fila)
Este é o script de reconhecimento que prepara o terreno para a extração profunda.
* **Função**: Visitar as páginas de listagem fornecidas pelo discovery_provider, identificar anúncios relevantes e extrair seus links diretos.
* **Persistência**: Salva os links encontrados no arquivo lista_anuncios.txt, criando uma fila de trabalho (job queue).

### 3. scraper_extractor.py (O Extrator de Precisão)
O coração técnico do projeto, responsável por acessar cada anúncio individualmente.
* **Extração por Âncoras**: Utiliza uma lógica de "Pai" (parent::div) baseada em rótulos de texto (Câmbio, Km, Ano, etc.) para garantir a captura correta, mesmo com mudanças visuais no site.
* **Zeladoria de Fila**: Possui uma função interna que remove links da lista .txt caso sejam detectados como expirados ("Ops!") ou após o processamento bem-sucedido, mantendo a base de dados limpa e sem redundâncias.

## 🛠️ Evolução Tecnológica e Resiliência

* **Navegação Profunda**: Extração de 16 metadados técnicos, incluindo preço, potência, direção e tipo de veículo.
* **Resiliência de Interface**: Rotinas para fechar banners de financiamento, aceitar cookies e contornar bloqueios de notificações.
* **Verificação de Status**: Identifica automaticamente anúncios removidos ou expirados através do conteúdo da página ou redirecionamentos de URL.

## 🧠 Inteligência de Dados: Normalização por Subtração

O maior avanço da V2 é o tratamento da inconsistência de dados inseridos manualmente. Implementamos uma lógica de Triangulação e Subtração para limpar os campos:

1. **Identificação**: Localiza o modelo real através do Título do Anúncio (fonte mais confiável).
2. **Filtragem**: Cruza informações com o dicionário de detalhes técnicos capturados.
3. **Subtração Dinâmica**: Remove termos redundantes (Ano, Motor, Câmbio, Combustível) da string original para isolar a Versão exata do veículo.

## 🎲 Resumo do Ciclo de Vida do Dado:

1. **discovery_provider**: Cria o "Onde buscar".
2. **gerar_lista**: Transforma o "Onde" em uma lista de "Quais anúncios" (salva no .txt).
3. **scraper_extractor**: Transforma os links do .txt em dados estruturados no Banco de Dados e limpa o txt conforme avança.



## 🛠️ Tecnologias Utilizadas

* **Linguagem**: Python 3.12.
* **Automação**: Selenium & Undetected-Chromedriver.
* **Dados**: SQLite3 & Expressões Regulares (Regex).

## ⚖️ Nota Ética e Jurídica
Este protótipo respeita boas práticas de automação, utilizando delays aleatórios que simulam a navegação humana e foca exclusivamente em dados públicos para fins de estudo técnico.