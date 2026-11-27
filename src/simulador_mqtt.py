"""
Simulador de Sensores IoT via MQTT — Manutenção Preditiva de Motores
Indústria 4.0 | IoT + Big Data + IA

Este módulo simula um motor elétrico industrial com 3 sensores:
  - Vibração (mm/s)
  - Temperatura (°C)
  - Corrente elétrica (A)

O motor segue um modelo de degradação progressiva:
  Fase saudável -> degradação gradual -> falha iminente

Os dados são publicados via MQTT (publish) no tópico:
  manutencao/motor1/sensores

Se o broker MQTT não estiver disponível, o simulador continua
funcionando em modo offline, salvando os dados em CSV
(data/historico.csv) — garantindo que a demo nunca pare.

Uso:
  python src/simulador_mqtt.py
  python src/simulador_mqtt.py --duracao 300 --intervalo 1.0
  python src/simulador_mqtt.py --sem-mqtt   # apenas gera CSV
"""

import argparse
import csv
import json
import os
import random
import time
from datetime import datetime, timedelta

# ------------------------------------------------------------------
# Configurações
# ------------------------------------------------------------------
BROKER = os.getenv("MQTT_BROKER", "localhost")
PORTA = int(os.getenv("MQTT_PORT", "1883"))
TOPICO = "manutencao/motor1/sensores"
ARQUIVO_CSV = os.path.join(os.path.dirname(__file__), "..", "data", "historico.csv")

# Limites operacionais (valores de referência industrial)
LIMITE_VIBRACAO = 7.1      # mm/s (ISO 10816 - zona C/D)
LIMITE_TEMPERATURA = 90.0  # °C
LIMITE_CORRENTE = 14.0     # A


def indice_degradacao(tempo_s: float, duracao_total_s: float) -> float:
    """
    Retorna o índice de degradação de 0.0 (novo) a 1.0 (falha).
    Usa curva sigmoide para simular degradação realista:
    começa lenta, acelera no meio e estabiliza no fim.
    """
    progresso = min(tempo_s / duracao_total_s, 1.0)
    # Sigmoide: 1 / (1 + exp(-k*(x - x0)))
    import math
    k = 8.0
    x0 = 0.55
    return 1.0 / (1.0 + math.exp(-k * (progresso - x0)))


def gerar_leitura(degradacao: float) -> dict:
    """
    Gera uma leitura dos 3 sensores a partir do nível de degradação.
    Inclui ruído gaussiano para realismo (Big Data ruidoso).
    """
    # Vibração: 1.8 mm/s (novo) -> 9.5 mm/s (falha)
    vibracao = 1.8 + degradacao * 7.7 + random.gauss(0, 0.25)
    vibracao = max(0.5, vibracao)

    # Temperatura: 62°C (novo) -> 98°C (falha)
    temperatura = 62.0 + degradacao * 36.0 + random.gauss(0, 0.8)
    temperatura = max(40.0, temperatura)

    # Corrente: 9.5 A (novo) -> 14.8 A (falha, atrito maior)
    corrente = 9.5 + degradacao * 5.3 + random.gauss(0, 0.3)
    corrente = max(5.0, corrente)

    return {
        "vibracao_mm_s": round(vibracao, 3),
        "temperatura_c": round(temperatura, 2),
        "corrente_a": round(corrente, 3),
        "degradacao_real": round(degradacao, 4),  # ground truth p/ validação
    }


def conectar_mqtt():
    """Tenta conectar ao broker MQTT. Retorna cliente ou None."""
    try:
        import paho.mqtt.client as mqtt
        cliente = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="simulador_motor1")
        cliente.connect(BROKER, PORTA, 60)
        cliente.loop_start()
        print(f"[MQTT] Conectado ao broker {BROKER}:{PORTA} | Tópico: {TOPICO}")
        return cliente
    except Exception as e:
        print(f"[MQTT] Broker indisponível ({e}). Modo offline: salvando apenas em CSV.")
        return None


def main():
    parser = argparse.ArgumentParser(description="Simulador de sensores IoT via MQTT")
    parser.add_argument("--duracao", type=float, default=300, help="Duração total da simulação em segundos (padrão: 300)")
    parser.add_argument("--intervalo", type=float, default=1.0, help="Intervalo entre leituras em segundos (padrão: 1.0)")
    parser.add_argument("--sem-mqtt", action="store_true", help="Não tenta conectar ao MQTT, apenas gera CSV")
    parser.add_argument("--rapido", action="store_true", help="Gera toda a série instantaneamente (sem sleep) para análise/relatório")
    parser.add_argument("--seed", type=int, default=42, help="Semente aleatória para reprodutibilidade")
    args = parser.parse_args()

    random.seed(args.seed)
    os.makedirs(os.path.dirname(ARQUIVO_CSV), exist_ok=True)
    cliente_mqtt = None if (args.sem_mqtt or args.rapido) else conectar_mqtt()

    print("=" * 60)
    print(" SIMULADOR IoT — Motor Industrial M1")
    print(f" Duração: {args.duracao}s | Intervalo: {args.intervalo}s | Rápido: {args.rapido}")
    print(" Sensores: vibração | temperatura | corrente")
    print("=" * 60)

    inicio = time.time()
    ts_base = datetime.now()
    n_leituras = 0
    decorrido_sim = 0.0

    # Cabeçalho do CSV (histórico Big Data)
    arquivo_novo = not os.path.exists(ARQUIVO_CSV)
    with open(ARQUIVO_CSV, "a", newline="", encoding="utf-8") as f_csv:
        escritor = csv.writer(f_csv)
        if arquivo_novo:
            escritor.writerow(["timestamp", "motor_id", "vibracao_mm_s", "temperatura_c",
                               "corrente_a", "degradacao_real"])

        try:
            while True:
                decorrido = decorrido_sim if args.rapido else (time.time() - inicio)
                if decorrido > args.duracao:
                    print("\n[SIMULADOR] Duração concluída. Motor atingiu falha simulada.")
                    break

                degradacao = indice_degradacao(decorrido, args.duracao)
                leitura = gerar_leitura(degradacao)

                ts_atual = ts_base + timedelta(seconds=decorrido) if args.rapido else datetime.now()
                agora = ts_atual.isoformat(timespec="seconds")
                payload = {
                    "timestamp": agora,
                    "motor_id": "M1",
                    **leitura,
                }

                # Publica via MQTT
                if cliente_mqtt:
                    cliente_mqtt.publish(TOPICO, json.dumps(payload), qos=1)

                # Salva no histórico (Big Data)
                escritor.writerow([agora, "M1", leitura["vibracao_mm_s"],
                                   leitura["temperatura_c"], leitura["corrente_a"],
                                   leitura["degradacao_real"]])
                f_csv.flush()

                n_leituras += 1
                if n_leituras % 25 == 0 or n_leituras <= 3:
                    print(f"[{agora}] vib={leitura['vibracao_mm_s']:.2f} mm/s | "
                          f"temp={leitura['temperatura_c']:.1f}°C | "
                          f"corr={leitura['corrente_a']:.2f}A | degradação={degradacao:.0%}")

                if args.rapido:
                    decorrido_sim += args.intervalo
                else:
                    time.sleep(args.intervalo)

        except KeyboardInterrupt:
            print("\n[SIMULADOR] Interrompido pelo usuário.")

    if cliente_mqtt:
        cliente_mqtt.loop_stop()
        cliente_mqtt.disconnect()

    print(f"\n[SIMULADOR] {n_leituras} leituras geradas -> {ARQUIVO_CSV}")


if __name__ == "__main__":
    main()
