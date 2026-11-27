# 🏭 Indústria 4.0: Manutenção Preditiva de Motores Elétricos

> Projeto final acadêmico consolidando **Internet das Coisas (IoT)**, **Big Data** e **Inteligência Artificial (IA)** em uma solução prática de monitoramento preditivo de motores industriais.

![Arquitetura da Solução](docs/graficos/arquitetura.png)

---

## 📌 Problema e Oportunidade

Paradas inesperadas em linhas de produção geram **alto prejuízo financeiro por hora parada**, enquanto a manutenção preventiva tradicional por calendário provoca a **troca prematura e desnecessária de peças ainda em bom estado**.

## 💡 Nossa Solução

Uma plataforma ponta a ponta que coleta telemetria contínua de **vibração (mm/s)**, **temperatura (°C)** e **corrente elétrica (A)** via protocolo **MQTT**, processa séries temporais com janelas deslizantes e aplica **Isolation Forest** (detecção não supervisionada de anomalias) + **regressão de tendência para Vida Útil Restante (RUL)**, disparando alertas acionáveis em um **Dashboard Streamlit em tempo real** antes que a falha ocorra.

---

## 🛠️ Tecnologias Utilizadas

| Camada | Tecnologia | Papel na Solução |
|---|---|---|
| **Sensores IoT** | Python 3 + curva sigmoide | Simulação físico-estatística realista de desgaste mecânico e térmico |
| **Mensageria IoT** | MQTT (`paho-mqtt` + Mosquitto) | Comunicação *publish/subscribe* leve (`QoS 1`) para chão de fábrica |
| **Big Data / Séries** | Pandas + NumPy + CSV | Armazenamento histórico contínuo, média móvel e engenharia de atributos |
| **Inteligência Artificial** | `scikit-learn` (Isolation Forest) | Detecção multivariada não supervisionada + estimativa de RUL |
| **Visualização** | Streamlit + Plotly + Matplotlib | Dashboard interativo em tempo real e geração automatizada de gráficos |
| **Infraestrutura** | Docker & Docker Compose | Subida rápida do broker MQTT Mosquitto e do dashboard containerizado |

---

## 📁 Estrutura do Repositório

```text
manutencao-preditiva-motores/
├── README.md                      # Documentação principal e guia de execução
├── requirements.txt               # Dependências Python
├── Dockerfile                     # Imagem do dashboard
├── docker-compose.yml             # Orquestração Mosquitto + Streamlit
├── mosquitto.conf                 # Configuração do broker MQTT
├── src/
│   ├── simulador_mqtt.py          # Simulador IoT de sensores + publicação MQTT
│   ├── pipeline_ia.py             # Pré-processamento, Isolation Forest, RUL e gráficos
│   ├── dashboard.py               # Dashboard interativo em tempo real (Streamlit)
│   └── gerar_relatorio_pdf.py     # Gerador automatizado do Relatório Técnico (PDF)
├── data/
│   ├── historico.csv              # Telemetria bruta coletada (Big Data)
│   ├── historico_processado.csv   # Série com médias móveis e features derivadas
│   └── resultados.csv             # Predições da IA, RUL e status operacional
└── docs/
    ├── relatorio_tecnico.pdf      # Entregável 1: Relatório Técnico completo
    └── graficos/                  # Figuras geradas pelos experimentos
```

---

## 🚀 Instalação e Execução Passo a Passo

### Pré-requisitos
- **Python 3.10+** e `pip`
- *(Opcional)* Docker / Mosquitto caso deseje testar com broker MQTT dedicado

### 1. Clonar e instalar dependências

```bash
git clone https://github.com/SEU_USUARIO/manutencao-preditiva-motores.git
cd manutencao-preditiva-motores
pip install -r requirements.txt
```

### 2. Execução Rápida (Offline / Sem necessidade de Broker MQTT)
Ideal para avaliação rápida ou gravação de demonstração local:

```bash
# 1) Gera 300 ciclos de operação (saudável -> degradação -> falha) instantaneamente
python src/simulador_mqtt.py --rapido --duracao 299 --intervalo 1.0

# (Ou sem --rapido para assistir as leituras sendo geradas ao vivo segundo a segundo):
# python src/simulador_mqtt.py --sem-mqtt --duracao 120 --intervalo 1.0

# 2) Executa o pipeline de pré-processamento, Isolation Forest, RUL e gera gráficos
python src/pipeline_ia.py --offline

# 3) Inicia o Dashboard em tempo real
streamlit run src/dashboard.py
```

Acesse no navegador: **http://localhost:8501**

### 3. Execução Completa em Streaming via MQTT

```bash
# Terminal 1 — Subir Broker MQTT (via Docker ou Mosquitto local)
docker compose up mosquitto

# Terminal 2 — Iniciar consumidor/pipeline de IA em streaming MQTT
python src/pipeline_ia.py

# Terminal 3 — Iniciar publicador IoT de sensores via MQTT
python src/simulador_mqtt.py --duracao 300 --intervalo 1.0

# Terminal 4 — Abrir o Dashboard em tempo real (ative "Atualização automática" na barra lateral)
streamlit run src/dashboard.py
```

---

## 📊 Principais Resultados Obtidos

Nos ensaios de validação com **300 ciclos operacionais** (motor evoluindo do estado novo até falha severa):

| Métrica | Resultado | Impacto Prático |
|---|---|---|
| **Precisão (Precision)** | **100,0%** | Zero alarmes falsos durante a operação normal |
| **Sensibilidade (Recall)** | **92,5%** | Detecção consistente de toda a trajetória de desgaste |
| **F1-Score** | **96,1%** | Alta confiabilidade para tomada de decisão |
| **Antecedência vs. ISO 10816 (7,1 mm/s)** | **83 ciclos (27,7% da vida)** | Alerta emitido quando a vibração ainda estava em 3,46 mm/s |
| **Antecedência vs. Colapso Final** | **193 ciclos (64,3% da vida)** | Tempo amplo para agendar manutenção sem parar a linha |

![Série Temporal e Anomalias](docs/graficos/serie_temporal.png)

![Score Isolation Forest e RUL](docs/graficos/score_e_rul.png)

---

## 📄 Entregáveis do Projeto

1. **Relatório Técnico Completo (PDF):** [`docs/relatorio_tecnico.pdf`](docs/relatorio_tecnico.pdf) *(pode ser regerado a qualquer momento com `python src/gerar_relatorio_pdf.py`)*
2. **Código-Fonte e Datasets:** disponíveis nas pastas [`src/`](src/) e [`data/`](data/)
3. **Vídeo Pitch & Demo (até 5 min):** *(inserir link do YouTube / Drive aqui antes do envio)*

---

## 👥 Equipe (4 a 6 Integrantes)

- **Integrante 1** — Simulador IoT e Mensageria MQTT
- **Integrante 2** — Engenharia de Dados e Pré-processamento
- **Integrante 3** — Modelagem de IA (Isolation Forest & RUL)
- **Integrante 4** — Dashboard em Tempo Real (Streamlit)
- **Integrante 5** — Relatório Técnico e Validação Experimental
- **Integrante 6** — Pitch, Demonstração e Documentação

---

## 📚 Referências

- **ISO 10816-3** — *Mechanical vibration: Evaluation of machine vibration by measurements on non-rotating parts*.
- Liu, F. T., Ting, K. M., & Zhou, Z.-H. (2008). *Isolation Forest*. IEEE ICDM.
- Chandola, V., Banerjee, A., & Kumar, V. (2009). *Anomaly Detection: A Survey*. ACM Computing Surveys.
