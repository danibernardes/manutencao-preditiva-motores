"""
Pipeline de IA — Manutenção Preditiva de Motores
Indústria 4.0 | IoT + Big Data + IA

Responsabilidades:
  1. Consumir dados dos sensores via MQTT (subscribe)
  2. Pré-processamento (média móvel, normalização, engenharia de features)
  3. Detecção de anomalias com Isolation Forest (não supervisionado)
  4. Previsão de vida útil restante (RUL - Remaining Useful Life)
  5. Classificação de status: NORMAL / ATENÇÃO / CRÍTICO
  6. Publicar resultado via MQTT e salvar histórico (Big Data)

Modo offline (para testes e demo sem broker):
  python src/pipeline_ia.py --offline
  -> lê data/historico.csv, processa tudo e gera resultados + gráficos

Modo online (tempo real):
  python src/pipeline_ia.py
  -> assina o tópico MQTT e processa em streaming
"""

import argparse
import json
import os
import time
from datetime import datetime

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

# ------------------------------------------------------------------
# Caminhos
# ------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARQ_HISTORICO = os.path.join(BASE_DIR, "data", "historico.csv")
ARQ_RESULTADOS = os.path.join(BASE_DIR, "data", "resultados.csv")
ARQ_PROCESSADO = os.path.join(BASE_DIR, "data", "historico_processado.csv")
DIR_GRAFICOS = os.path.join(BASE_DIR, "docs", "graficos")

BROKER = os.getenv("MQTT_BROKER", "localhost")
PORTA = int(os.getenv("MQTT_PORT", "1883"))
TOPICO_SENSORES = "manutencao/motor1/sensores"
TOPICO_STATUS = "manutencao/motor1/status"

FEATURES = ["vibracao_mm_s", "temperatura_c", "corrente_a"]
FEATURES_MODELO = [
    "vibracao_mm_s_media_movel",
    "temperatura_c_media_movel",
    "corrente_a_media_movel",
]


# ------------------------------------------------------------------
# Pré-processamento
# ------------------------------------------------------------------
def pre_processar(df: pd.DataFrame, janela: int = 5) -> pd.DataFrame:
    """
    Pré-processamento dos dados dos sensores:
      - Média móvel (suavização de ruído)
      - Features derivadas (ex.: potência aparente ~ corrente, taxa de variação)
      - Normalização (StandardScaler) para o modelo
    """
    df = df.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"])

    for col in FEATURES:
        df[f"{col}_media_movel"] = df[col].rolling(window=janela, min_periods=1).mean()
        df[f"{col}_variacao"] = df[col].diff().fillna(0)

    # Feature derivada: potência aparente proporcional à corrente
    df["potencia_proxy"] = df["corrente_a"] * df["vibracao_mm_s"]

    return df


# ------------------------------------------------------------------
# Modelo de IA
# ------------------------------------------------------------------
class ModeloPreditivo:
    """
    Isolation Forest + estimativa de RUL.

    O Isolation Forest é treinado apenas com dados saudáveis
    (primeiros 30% da série, quando o motor ainda está novo),
    pois em manutenção preditiva real não há histórico rotulado
    de falhas — é um problema não supervisionado.
    """

    def __init__(self, contamination: float = 0.02):
        self.modelo = IsolationForest(
            n_estimators=150,
            contamination=contamination,
            random_state=42,
        )
        self.scaler = StandardScaler()
        self.treinado = False

    def treinar(self, df_saudavel: pd.DataFrame):
        X = df_saudavel[FEATURES_MODELO].values
        X_esc = self.scaler.fit_transform(X)
        self.modelo.fit(X_esc)
        self.treinado = True
        print(f"[IA] Isolation Forest treinado com {len(df_saudavel)} amostras saudáveis.")

    def prever(self, df: pd.DataFrame) -> pd.DataFrame:
        X_esc = self.scaler.transform(df[FEATURES_MODELO].values)
        # Score contínuo: quanto menor, mais anômala a amostra
        df["score_anomalia"] = self.modelo.decision_function(X_esc)
        # Limiar ajustado (-0.05) para evitar falsos alarmes por ruído gaussiano leve
        df["eh_anomalia"] = (df["score_anomalia"] < -0.05).astype(int)
        df["anomalia"] = np.where(df["eh_anomalia"] == 1, -1, 1)
        return df


def estimar_rul(df: pd.DataFrame, limiar_vibracao: float = 7.1, cap_max_min: float = 60.0) -> pd.Series:
    """
    Previsão de vida útil restante (RUL) em minutos equivalentes de operação.

    Estratégia: ajusta uma reta à tendência de degradação
    (vibração média móvel nas últimas N amostras) e extrapola
    até atingir o limiar de falha (7,1 mm/s - ISO 10816).
    Assume 1 amostra simulada = 1 minuto equivalente de operação industrial.
    """
    rul = []
    janela = 25  # últimas 25 amostras para estimar a taxa

    for i in range(len(df)):
        inicio = max(0, i - janela + 1)
        trecho = df.iloc[inicio:i + 1]
        vib_atual = trecho["vibracao_mm_s_media_movel"].iloc[-1]

        if vib_atual >= limiar_vibracao:
            rul.append(0.0)
            continue

        if len(trecho) < 8:
            rul.append(cap_max_min)
            continue

        # Taxa de variação da vibração suavizada (mm/s por amostra)
        x = np.arange(len(trecho))
        y = trecho["vibracao_mm_s_media_movel"].values
        taxa, _ = np.polyfit(x, y, 1)

        if taxa <= 0.008:  # sem tendência clara de degradação
            rul.append(cap_max_min)
        else:
            amostras_restantes = (limiar_vibracao - vib_atual) / taxa
            minutos_eq = min(max(amostras_restantes * 0.5, 0.0), cap_max_min)
            rul.append(round(minutos_eq, 1))

    return pd.Series(rul, index=df.index)


def classificar_status(row) -> str:
    """Classifica o estado do motor em NORMAL / ATENÇÃO / CRÍTICO."""
    vib = row["vibracao_mm_s_media_movel"]
    temp = row["temperatura_c_media_movel"]
    if vib >= 7.1 or temp >= 90.0 or (row["eh_anomalia"] == 1 and row["rul_minutos"] <= 12.0):
        return "CRÍTICO"
    if row["eh_anomalia"] == 1 or vib >= 4.5 or row["rul_minutos"] <= 30.0:
        return "ATENÇÃO"
    return "NORMAL"


# ------------------------------------------------------------------
# Processamento completo (modo offline / lote)
# ------------------------------------------------------------------
def processar_lote(caminho_csv: str = ARQ_HISTORICO) -> pd.DataFrame:
    print(f"[PIPELINE] Lendo histórico: {caminho_csv}")
    df = pd.read_csv(caminho_csv)
    print(f"[PIPELINE] {len(df)} leituras carregadas.")

    df = pre_processar(df)

    # Treina apenas com a fase saudável (primeiros 30%)
    n_saudavel = max(int(len(df) * 0.30), 10)
    modelo = ModeloPreditivo()
    modelo.treinar(df.iloc[:n_saudavel])

    df = modelo.prever(df)
    df["rul_minutos"] = estimar_rul(df)
    df["status"] = df.apply(classificar_status, axis=1)

    df.to_csv(ARQ_PROCESSADO, index=False)
    df.to_csv(ARQ_RESULTADOS, index=False)
    print(f"[PIPELINE] Resultados salvos em:\n  - {ARQ_PROCESSADO}\n  - {ARQ_RESULTADOS}")

    gerar_graficos(df)
    imprimir_resumo(df)
    return df


def gerar_graficos(df: pd.DataFrame):
    """Gera os gráficos usados no relatório técnico."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    os.makedirs(DIR_GRAFICOS, exist_ok=True)
    plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")

    ciclos = np.arange(1, len(df) + 1)
    df = df.copy()
    df["ciclo"] = ciclos

    # 1. Série temporal dos sensores
    fig, axes = plt.subplots(3, 1, figsize=(11, 8.5), sharex=True)
    configs = [
        (axes[0], "vibracao_mm_s", "vibracao_mm_s_media_movel", "#c0392b", "Vibração (mm/s)", 7.1, "Limiar ISO 10816 (7,1 mm/s)"),
        (axes[1], "temperatura_c", "temperatura_c_media_movel", "#d35400", "Temperatura (°C)", 90.0, "Limite Térmico (90 °C)"),
        (axes[2], "corrente_a", "corrente_a_media_movel", "#2980b9", "Corrente (A)", 14.0, "Limite Nominal (14,0 A)"),
    ]
    anom = df[df["eh_anomalia"] == 1]

    for ax, col, col_mm, cor, rotulo, limite, txt_lim in configs:
        ax.plot(df["ciclo"], df[col], color=cor, alpha=0.35, linewidth=1.0, label="Sinal bruto IoT")
        ax.plot(df["ciclo"], df[col_mm], color=cor, linewidth=2.0, label="Média móvel (pré-processado)")
        ax.axhline(limite, color="#7f8c8d", linestyle="--", linewidth=1.1, label=txt_lim)
        ax.scatter(anom["ciclo"], anom[col], color="#111111", s=14, zorder=5, label="Anomalia (Isolation Forest)")
        ax.set_ylabel(rotulo, fontsize=10, fontweight="bold")
        ax.legend(loc="upper left", fontsize=8, ncol=2)

    axes[0].set_title("Monitoramento IoT do Motor M1 — Evolução dos Sensores e Detecção de Anomalias", fontsize=12, fontweight="bold")
    axes[2].set_xlabel("Ciclo de Amostragem (Tempo de Operação)", fontsize=10, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(DIR_GRAFICOS, "serie_temporal.png"), dpi=180)
    plt.close()

    # 2. Score de anomalia + RUL
    fig, ax1 = plt.subplots(figsize=(11, 4.8))
    l1, = ax1.plot(df["ciclo"], df["score_anomalia"], color="#8e44ad", linewidth=2.0, label="Score Isolation Forest")
    l2 = ax1.axhline(-0.05, color="#c0392b", linestyle="--", linewidth=1.1, label="Limiar de Anomalia (-0,05)")
    ax1.set_xlabel("Ciclo de Amostragem (Tempo de Operação)", fontsize=10, fontweight="bold")
    ax1.set_ylabel("Score de Anomalia", color="#8e44ad", fontsize=10, fontweight="bold")
    ax1.tick_params(axis="y", labelcolor="#8e44ad")

    ax2 = ax1.twinx()
    l3, = ax2.plot(df["ciclo"], df["rul_minutos"], color="#16a085", linewidth=2.2, label="RUL Estimado (min eq.)")
    ax2.set_ylabel("Vida Útil Restante — RUL (min eq.)", color="#16a085", fontsize=10, fontweight="bold")
    ax2.tick_params(axis="y", labelcolor="#16a085")

    ax1.set_title("Sinergia de IA: Score do Isolation Forest vs. Previsão de Vida Útil Restante (RUL)", fontsize=12, fontweight="bold")
    ax1.legend(handles=[l1, l2, l3], loc="upper right", fontsize=9)
    plt.tight_layout()
    plt.savefig(os.path.join(DIR_GRAFICOS, "score_e_rul.png"), dpi=180)
    plt.close()

    # 3. Status ao longo do tempo + degradação real
    fig, ax = plt.subplots(figsize=(11, 4.0))
    mapa_y = {"NORMAL": 0, "ATENÇÃO": 1, "CRÍTICO": 2}
    cores = {"NORMAL": "#27ae60", "ATENÇÃO": "#f39c12", "CRÍTICO": "#c0392b"}
    for status, cor in cores.items():
        trecho = df[df["status"] == status]
        ax.scatter(trecho["ciclo"], [mapa_y[status]] * len(trecho), color=cor, s=28, label=f"{status} ({len(trecho)} leituras)")
    ax.set_yticks([0, 1, 2])
    ax.set_yticklabels(["NORMAL", "ATENÇÃO", "CRÍTICO"], fontweight="bold")
    ax.set_xlabel("Ciclo de Amostragem (Tempo de Operação)", fontsize=10, fontweight="bold")
    ax.set_title("Classificação Inteligente de Estado Operacional e Disparo Antecipado de Alertas", fontsize=12, fontweight="bold")
    ax.legend(loc="upper left", fontsize=9)
    plt.tight_layout()
    plt.savefig(os.path.join(DIR_GRAFICOS, "status_tempo.png"), dpi=180)
    plt.close()

    # 4. Correlação multivariada (Vibração x Temperatura colorido por Status)
    fig, ax = plt.subplots(figsize=(8.5, 5.0))
    for status, cor in cores.items():
        trecho = df[df["status"] == status]
        ax.scatter(trecho["vibracao_mm_s"], trecho["temperatura_c"], color=cor, alpha=0.75, s=30, label=status, edgecolors="white", linewidth=0.4)
    ax.axvline(7.1, color="#c0392b", linestyle="--", linewidth=1.0, label="Limiar Vibração (7,1 mm/s)")
    ax.axhline(90.0, color="#d35400", linestyle=":", linewidth=1.0, label="Limiar Temperatura (90 °C)")
    ax.set_xlabel("Vibração (mm/s)", fontsize=10, fontweight="bold")
    ax.set_ylabel("Temperatura (°C)", fontsize=10, fontweight="bold")
    ax.set_title("Espaço de Estados Multivariado — Separação de Regimes Operacionais", fontsize=11, fontweight="bold")
    ax.legend(loc="upper left", fontsize=9)
    plt.tight_layout()
    plt.savefig(os.path.join(DIR_GRAFICOS, "espaco_estados.png"), dpi=180)
    plt.close()

    print(f"[PIPELINE] Gráficos gerados em {DIR_GRAFICOS}")


def imprimir_resumo(df: pd.DataFrame):
    total_anom = int(df["eh_anomalia"].sum())
    primeira_anom = df[df["eh_anomalia"] == 1]["timestamp"].min()
    primeiro_critico = df[df["status"] == "CRÍTICO"]["timestamp"].min()
    print("\n" + "=" * 60)
    print(" RESUMO DA ANÁLISE")
    print(f"  Total de leituras:        {len(df)}")
    print(f"  Anomalias detectadas:     {total_anom} ({total_anom/len(df):.1%})")
    print(f"  Primeira anomalia em:     {primeira_anom}")
    print(f"  Primeiro estado CRÍTICO:  {primeiro_critico}")
    print(f"  RUL final estimado:       {df['rul_minutos'].iloc[-1]} min")
    print("=" * 60)


# ------------------------------------------------------------------
# Modo online (MQTT em tempo real)
# ------------------------------------------------------------------
def modo_online():
    import paho.mqtt.client as mqtt

    print(f"[MQTT] Conectando ao broker {BROKER}:{PORTA}...")
    cliente = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="pipeline_ia")
    cliente.connect(BROKER, PORTA, 60)
    cliente.subscribe(TOPICO_SENSORES)
    cliente.loop_start()

    buffer = []
    modelo = ModeloPreditivo()
    treinado = False

    def ao_receber(cli, userdata, msg):
        nonlocal treinado
        try:
            payload = json.loads(msg.payload.decode())
            buffer.append(payload)

            # Treina após coletar 30 amostras saudáveis
            if not treinado and len(buffer) >= 30:
                df_buf = pd.DataFrame(buffer)
                modelo.treinar(df_buf)
                treinado = True

            if treinado:
                df_buf = pd.DataFrame(buffer[-50:])  # janela recente
                df_buf = pre_processar(df_buf)
                df_buf = modelo.prever(df_buf)
                df_buf["rul_minutos"] = estimar_rul(df_buf)
                df_buf["status"] = df_buf.apply(classificar_status, axis=1)
                ultimo = df_buf.iloc[-1]

                resultado = {
                    "timestamp": payload["timestamp"],
                    "status": ultimo["status"],
                    "rul_minutos": float(ultimo["rul_minutos"]),
                    "score_anomalia": float(ultimo["score_anomalia"]),
                    "eh_anomalia": int(ultimo["eh_anomalia"]),
                }
                cli.publish(TOPICO_STATUS, json.dumps(resultado), qos=1)
                print(f"[IA] {payload['timestamp']} | status={resultado['status']} | "
                      f"RUL={resultado['rul_minutos']:.0f}min | anomalia={resultado['eh_anomalia']}")

                # Persiste no histórico (Big Data)
                pd.DataFrame([payload]).to_csv(ARQ_HISTORICO, mode="a", header=False, index=False)

        except Exception as e:
            print(f"[ERRO] Falha ao processar mensagem: {e}")

    cliente.on_message = ao_receber
    print("[MQTT] Pipeline em tempo real ativo. Ctrl+C para parar.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[PIPELINE] Encerrado.")
    finally:
        cliente.loop_stop()
        cliente.disconnect()


# ------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="Pipeline de IA — Manutenção Preditiva")
    parser.add_argument("--offline", action="store_true", help="Processa o CSV existente (sem MQTT)")
    parser.add_argument("--historico", default=ARQ_HISTORICO, help="Caminho do CSV de entrada")
    args = parser.parse_args()

    if args.offline:
        if not os.path.exists(args.historico):
            print(f"[ERRO] Arquivo não encontrado: {args.historico}")
            print("       Rode primeiro: python src/simulador_mqtt.py --sem-mqtt")
            return
        processar_lote(args.historico)
    else:
        modo_online()


if __name__ == "__main__":
    main()
