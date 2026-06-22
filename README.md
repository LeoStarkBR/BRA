# LegisData Brasil

Plataforma de inteligência de dados, accountability descentralizada e analytics governamental focada no monitoramento estrito das verbas, gastos e da rede de influência legislativa brasileira. 

## Objetivo Social
A construção e a manutenção de sistemas democráticos dependem diretamente da transparência e do controle social. O **LegisData Brasil** não possui o papel de juiz, procurador ou auditor fiscal. O instrumento visa empoderar pesquisadores, cientistas de dados, jornalistas investigativos e cidadãos comuns com métricas estritamente matemáticas sobre os dados brutais do congresso, reduzindo a assimetria informacional através de tecnologia de ponta.

---

## 1. Princípio Fundamental e Ética Analítica

Todo o pipeline de análise foi desenhado para ser determinístico, objetivo e estritamente matemático. A plataforma **jamais** infere fraudes, corrupção, empresas fantasmas ou esquemas ilegais. A presença de um parlamentar ou fornecedor em índices de "Elevada Atenção" ou no topo de centralidade da rede indica estritamente uma **anomalia estatística** perante as distribuições históricas ou topológicas de referência. O julgamento, a apuração de dolo e a correlação de contexto pertencem unicamente à sociedade civil e aos órgãos de controle.

---

## 2. Metodologia Científica: Indicadores de Atenção

Os indicadores buscam identificar desvios em relação à normalidade nos dados agregados extraídos.

### 2.1. Crescimento Atípico de Despesas (Z-Score)
Para avaliar aumentos abruptos em gastos (como uso atípico de cotas parlamentares perante a própria média), utilizamos a padronização via **Z-Score** na série temporal. 

1. Definimos a População de Controle como o histórico de gastos: $H = \{x_1, x_2, ..., x_n\}$.
2. Calculamos a Média Histórica $\mu$ e o Desvio Padrão $\sigma$:
   
   $$ \mu = \frac{1}{n}\sum_{i=1}^{n}x_i $$
   
   $$ \sigma = \sqrt{\frac{1}{n}\sum_{i=1}^{n}(x_i - \mu)^2} $$

3. O Score Padronizado $Z$ do gasto do ano/mês corrente $\bar{X}_{atual}$ é:

   $$ Z = \frac{\bar{X}_{atual} - \mu}{\sigma} $$

**Interpretação:** Se $Z > 2.0$, o gasto atual encontra-se além de dois desvios padrões da média, ocorrendo na cauda superior da distribuição (probabilidade estatística $\approx 2.2\%$). Isso aciona a flag "Atenção".

### 2.2. Concentração de Fornecedores e Monopólio
Esta métrica avalia o nível de concentração financeira em torno de uma única entidade. Seja $V_T$ o volume financeiro total gasto pelo gabinete $P$. Seja $V_{c}$ o total liquidado ao fornecedor dominante $C$. A concentração absoluta $K$ é dada por:

$$ K = \left(\frac{V_c}{V_T}\right) \times 100 $$

Classificações matemáticas estritas aplicadas na interface:
- **$K > 50\%$**: Concentração Significativa.
- **$K > 70\%$**: Concentração Elevada.

---

## 3. Topologia e Ciência de Redes (Grafos Bipartidos)

As despesas formam grafos bipartidos modelados no **Neo4j Graph Data Science (GDS)**: $G = (V_p \cup V_c, E)$, onde $V_p$ são Parlamentares, $V_c$ são Fornecedores, e $E$ representa o volume financeiro $W$.

### Centralidade (PageRank Ponderado)
Para medir a influência sistêmica na rede de verbas, executamos o **PageRank** sobre os vértices. O peso $w_{ij}$ das arestas financeiras guia a transitividade do volume do Tesouro. 

$$ PR(u) = (1 - d) + d \sum_{v \in B_u} \frac{PR(v) \cdot w_{vu}}{\sum_{w \in L_v} w_{vw}} $$

*Resultado:* Fornecedores com alto PageRank podem não ser os que recebem a maior nota fiscal isolada, mas sim os que captam capilaridade atuando sistemicamente para múltiplos gabinetes influentes em paralelo.

### Detecção de Comunidades Ocultas (Louvain Modularity)
Para revelar clusters financeiros, aplicamos o algoritmo **Louvain** que maximiza a Modularidade ($Q$) das partições da rede, expondo grupos de parlamentares e empresas que transacionam primordialmente entre si de forma isolada, superando a densidade aleatória de arestas.

---

## 4. Arquitetura e Engenharia de Dados

O ecossistema do **LegisData Brasil** foi desenhado com o padrão de microsserviços e persistência poliglota, separando a carga analítica estruturada (SQL) da descoberta de padrões e algoritmos de rede (NoSQL Graph).

### 4.1. Modelagem Relacional (PostgreSQL)
Atua como o *Single Source of Truth* (SSOT) para séries temporais e dados estruturados determinísticos. O uso de bancos relacionais garante a consistência ACID durante o processamento (ETL) massivo de notas fiscais.
- **Politicians**: Entidade central (Senadores e Deputados) contendo dados demográficos, metadados e informações biográficas.
- **Expenses**: Tabela de altíssima volumetria contendo cada reembolso registrado. Relaciona-se via `politician_id`. Útil para cálculos rápidos de agregações temporais (GROUP BY ano, mês) e Z-Score.
- **Attendance & Votes**: Controle de assiduidade e votações nominais para mapeamento de comportamento legislativo.

### 4.2. Modelagem de Grafos (Neo4j)
Bancos de dados relacionais são ineficientes em travessias multi-salto (JOINs recursivos) para encontrar relações profundas (e.g., "Quais deputados do partido X compartilham a mesma empresa Y com Senadores do partido Z?"). Para isso, o sistema espelha entidades-chave no Neo4j.
- **Nós (Nodes)**: `POLITICIAN`, `COMPANY`, `PARTY`, `STATE`, `BILL`.
- **Arestas (Edges)**:
  - `(p:POLITICIAN)-[:USA_EMPRESA {amount: float}]->(c:COMPANY)`
  - `(c1:COMPANY)-[:MESMO_GRUPO_ECONOMICO]->(c2:COMPANY)` (quando dividem os mesmos sócios/raízes de CNPJ)
  - `(p1:POLITICIAN)-[:USA_FORNECEDOR_EM_COMUM {weight: int}]-(p2:POLITICIAN)`

### 4.3. Pipeline ETL Assíncrono (Python / FastAPI)
A ingestão de dados cruza múltiplos portais governamentais (Câmara, Senado, Transparência) consumindo APIs REST oficiais. O processo de ingestão (`run_ingestion.py`) usa `asyncio` e `httpx` para não bloquear conexões, realizando requests paralelos com controle de *Semaphore* para evitar bans das APIs do governo. Após o *upsert* atômico no PostgreSQL usando SQLAlchemy (ORM), o pipeline ativa scripts de mapeamento (`populate_neo4j.py`) que gravam no Neo4j com linguagem Cypher para posterior consulta na camada GDS (Graph Data Science).

### 4.4. Frontend (Next.js & Cytoscape.js)
O lado do cliente foi montado em Next.js (React) visando Server-Side Rendering (SSR) e otimização de SEO para perfis públicos. A malha de relacionamento e visualização das comunidades é orquestrada pela biblioteca **Cytoscape.js**, comumente utilizada em biologia computacional, capaz de renderizar e aplicar algoritmos de atração gravitacional visual (Force-Directed / Concentric) em milhares de nós processados no navegador cliente via WebGL/Canvas.

---

## 5. Estrutura do Projeto e Execução

O monorepo possui a seguinte topologia de diretórios:
- `/frontend/`: Aplicação Next.js, componentes visuais React e views de comparação e grafos.
- `/backend/`: Servidor FastAPI, ORM Models, Schemas e Endpoints REST.
- `/etl/`: Módulos extratores segmentados por domínio do Governo (Camara, Senado, etc).
- `/scripts/`: Rotinas de inicialização e popularização manual dos bancos de dados.

### Executar Localmente

```bash
# Ambiente virtual
python3 -m venv .venv
source .venv/bin/activate

# Dependências
pip install -r requirements.txt

# Start do Uvicorn Server
python3 -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```
