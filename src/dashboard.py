"""
Dashboard em Tempo Real — Manutenção Preditiva de Motores
Indústria 4.0 | Streamlit

Exibe em tempo real:
  - Sensores (vibração, temperatura, corrente)
  - Status do motor (NORMAL / ATENÇÃO / CRÍTICO)
  - Score de anomalia (Isolation Forest)
  - Previsão de vida útil restante (RUL)
  - Histórico de alertas

Uso:
  streamlit run src/dashboard.py
  # Acesse: http://localhost:8501

O dashboard lê data/resultados.csv (gerado pelo pipeline_ia.py).
Se o pipeline ainda não rodou, ele gera uma visualização a partir
de data/historico.csv para a demo nunca ficar vazia.
"""

import os
import time

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ------------------------------------------------------------------
# Configuração da página
# ------------------------------------------------------------------
st.set_page_config(
    page_title="Manutenção Preditiva — Motor M1",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARQ_RESULTADOS = os.path.join(BASE_DIR, "data", "resultados.csv")
ARQ_HISTORICO = os.path.join(BASE_DIR, "data", "historico.csv")

CORES_STATUS = {"NORMAL": "#27ae60", "ATENÇÃO": "#f39c12", "CRÍTICO": "#c0392b"}


# ------------------------------------------------------------------
# Carregamento de dados
# ------------------------------------------------------------------
@st.cache_data(ttl=2)
def carregar_dados():
    """Carrega os resultados do pipeline (ou histórico bruto como fallback)."""
    if os.path.exists(ARQ_RESULTADOS):
        df = pd.read_csv(ARQ_RESULTADOS)
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        return df, "resultados do pipeline de IA"
    if os.path.exists(ARQ_HISTORICO):
        df = pd.read_csv(ARQ_HISTORICO)
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        # Fallback: status simples por limiar de vibração
        df["status"] = df["vibracao_mm_s"].apply(
            lambda v: "CRÍTICO" if v > 7.1 else ("ATENÇÃO" if v > 5.5 else "NORMAL")
        )
        df["rul_minutos"] = 999.0
        df["score_anomalia"] = 0.0
        df["eh_anomalia"] = 0
        return df, "histórico bruto (rode o pipeline_ia.py para ativar a IA)"
    return None, None


# ------------------------------------------------------------------
# Interface
# ------------------------------------------------------------------
st.title("🏭 Indústria 4.0 — Manutenção Preditiva de Motores")
st.markdown(
    "Monitoramento em tempo real de sensores IoT (vibração, temperatura e corrente) "
    "com detecção de anomalias por **Isolation Forest** e previsão de vida útil (**RUL**)."
)

with st.sidebar:
    st.header("⚙️ Controles")
    auto_refresh = st.checkbox("Atualização automática (modo streaming)", value=False)
    intervalo = st.slider("Intervalo de atualização (s)", 1, 10, 2)
    st.divider()
    st.markdown(
        "**Legenda de status**\n\n"
        "🟢 **NORMAL** — motor saudável\n\n"
        "🟡 **ATENÇÃO** — anomalia ou degradação detectada\n\n"
        "🔴 **CRÍTICO** — falha iminente, agendar manutenção"
    )
    st.divider()
    st.markdown(
        "**Arquitetura**\n\n"
        "Sensores simulados → MQTT → Pipeline IA → Dashboard"
    )

df, fonte = carregar_dados()

if df is None or len(df) == 0:
    st.warning(
        "Nenhum dado encontrado. Execute primeiro:\n\n"
        "```bash\n"
        "python src/simulador_mqtt.py --sem-mqtt\n"
        "python src/pipeline_ia.py --offline\n"
        "```"
    )
    st.stop()

st.caption(f"Fonte dos dados: {fonte} | {len(df)} leituras | Última atualização: {df['timestamp'].max()}")

ultimo = df.iloc[-1]
status_atual = ultimo.get("status", "NORMAL")
cor_status = CORES_STATUS.get(status_atual, "#95a5a6")

# --- Cartões de métricas ---
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Status do Motor", status_atual)
col2.metric("Vibração", f"{ultimo['vibracao_mm_s']:.2f} mm/s")
col3.metric("Temperatura", f"{ultimo['temperatura_c']:.1f} °C")
col4.metric("Corrente", f"{ultimo['corrente_a']:.2f} A")
rul = ultimo.get("rul_minutos", 999)
col5.metric("Vida Útil Restante (RUL)", f"{rul:.0f} min" if rul < 900 else "—")

# Faixa colorida de alerta
st.markdown(
    f'<div style="background:{cor_status};color:white;padding:12px;border-radius:8px;'
    f'text-align:center;font-size:20px;font-weight:bold;">'
    f'STATUS: {status_atual}'
    + (" — ⚠️ Falha iminente! Agendar manutenção preventiva." if status_atual == "CRÍTICO"
       else " — Monitorar degradação." if status_atual == "ATENÇÃO"
       else " — Operação normal.")
    + "</div>",
    unsafe_allow_html=True,
)
st.write("")

# --- Gráficos de sensores ---
st.subheader("📈 Sensores em Tempo Real")
aba1, aba2, aba3 = st.tabs(["Vibração", "Temperatura", "Corrente"])

with aba1:
    fig = px.line(df, x="timestamp", y="vibracao_mm_s", title="Vibração (mm/s)",
                  color_discrete_sequence=["#e74c3c"])
    fig.add_hline(y=7.1, line_dash="dash", line_color="red",
                  annotation_text="Limite ISO 10816 (7.1 mm/s)")
    fig.add_hline(y=5.5, line_dash="dot", line_color="orange",
                  annotation_text="Alerta (5.5 mm/s)")
    st.plotly_chart(fig, use_container_width=True)

with aba2:
    fig = px.line(df, x="timestamp", y="temperatura_c", title="Temperatura (°C)",
                  color_discrete_sequence=["#e67e22"])
    fig.add_hline(y=90, line_dash="dash", line_color="red", annotation_text="Limite (90°C)")
    st.plotly_chart(fig, use_container_width=True)

with aba3:
    fig = px.line(df, x="timestamp", y="corrente_a", title="Corrente Elétrica (A)",
                  color_discrete_sequence=["#3498db"])
    fig.add_hline(y=14, line_dash="dash", line_color="red", annotation_text="Limite (14 A)")
    st.plotly_chart(fig, use_container_width=True)

# --- IA: anomalia + RUL ---
st.subheader("🤖 Inteligência Artificial — Anomalias e Vida Útil")
col_a, col_b = st.columns(2)

with col_a:
    if "score_anomalia" in df.columns:
        fig = px.line(df, x="timestamp", y="score_anomalia",
                      title="Score de Anomalia (Isolation Forest)",
                      color_discrete_sequence=["#8e44ad"])
        fig.add_hline(y=-0.05, line_dash="dash", line_color="red",
                      annotation_text="Limiar de Anomalia (-0.05)")
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Valores abaixo de -0.05 indicam amostras anômalas.")

with col_b:
    if "rul_minutos" in df.columns:
        fig = px.line(df, x="timestamp", y="rul_minutos",
                      title="Previsão de Vida Útil Restante — RUL (minutos)",
                      color_discrete_sequence=["#16a085"])
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Estimativa de tempo até a falha, baseada na tendência de degradação.")

# --- Histórico de alertas ---
st.subheader("🚨 Histórico de Alertas")
if "eh_anomalia" in df.columns:
    alertas = df[df["eh_anomalia"] == 1][
        ["timestamp", "vibracao_mm_s", "temperatura_c", "corrente_a", "status", "rul_minutos"]
    ]
else:
    alertas = df[df["status"] != "NORMAL"][
        ["timestamp", "vibracao_mm_s", "temperatura_c", "corrente_a", "status"]
    ]

if len(alertas) == 0:
    st.success("Nenhum alerta registrado. O motor está operando dentro dos parâmetros normais.")
else:
    st.dataframe(alertas.tail(50), use_container_width=True, hide_index=True)
    st.caption(f"Total de alertas: {len(alertas)}")

# --- Auto-refresh ---
if auto_refresh:
    time.sleep(intervalo)
    st.rerun()
