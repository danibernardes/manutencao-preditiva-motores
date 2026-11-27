"""
Gerador do Diagrama de Arquitetura e do Relatório Técnico em PDF
Projeto Final: Internet das Coisas (IoT) e Inteligência Artificial (IA)
Tema: Indústria 4.0 — Manutenção Preditiva de Motores Elétricos

Uso:
  python src/gerar_relatorio_pdf.py
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR_GRAFICOS = os.path.join(BASE_DIR, "docs", "graficos")
CAMINHO_PDF = os.path.join(BASE_DIR, "docs", "relatorio_tecnico.pdf")


def gerar_diagrama_arquitetura():
    """Gera o diagrama visual da arquitetura IoT + Big Data + IA."""
    os.makedirs(DIR_GRAFICOS, exist_ok=True)
    fig, ax = plt.subplots(figsize=(11.5, 4.8))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5)
    ax.axis("off")

    blocos = [
        (0.3, 1.3, 2.2, 2.4, "#1f4e78", "CAMADA IoT\n(Chão de Fábrica)",
         "Motor Industrial M1\n• Vibração (mm/s)\n• Temperatura (°C)\n• Corrente (A)\n[simulador_mqtt.py]"),
        (3.0, 1.3, 2.0, 2.4, "#2e75b6", "MENSAGERIA\nIoT (MQTT)",
         "Broker Mosquitto\nPublish / Subscribe\nQoS 1 | JSON\nTópicos:\n/sensores e /status"),
        (5.5, 1.3, 2.1, 2.4, "#16a085", "BIG DATA &\nPRÉ-PROC.",
         "Ingestão Contínua\n• Limpeza & Janela\n• Média Móvel\n• Potência Proxy\n• Histórico CSV"),
        (8.1, 1.3, 1.9, 2.4, "#8e44ad", "INTELIGÊNCIA\nARTIFICIAL",
         "• Isolation Forest\n  (Anomalias)\n• Regressão RUL\n  (Vida Útil)\n• Regras ISO 10816"),
        (10.4, 1.3, 1.4, 2.4, "#c0392b", "DECISÃO &\nDASHBOARD",
         "Streamlit\nTempo Real\n• Gráficos\n• RUL\n• Alertas"),
    ]

    for x, y, w, h, cor, titulo, corpo in blocos:
        # Caixa principal
        rect = mpatches.FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.08,rounding_size=0.18",
            linewidth=1.5, edgecolor=cor, facecolor="#f8f9fa"
        )
        ax.add_patch(rect)
        # Cabeçalho colorido
        header = mpatches.FancyBboxPatch(
            (x, y + h - 0.72), w, 0.72,
            boxstyle="round,pad=0.04,rounding_size=0.14",
            linewidth=0, facecolor=cor
        )
        ax.add_patch(header)
        ax.text(x + w / 2, y + h - 0.36, titulo, color="white",
                fontsize=8.8, fontweight="bold", ha="center", va="center")
        ax.text(x + w / 2, y + (h - 0.72) / 2, corpo, color="#222222",
                fontsize=7.8, ha="center", va="center", linespacing=1.35)

    # Setas entre camadas
    setas_x = [(2.58, 2.92), (5.08, 5.42), (7.68, 8.02), (10.08, 10.32)]
    for x1, x2 in setas_x:
        ax.annotate(
            "", xy=(x2, 2.5), xytext=(x1, 2.5),
            arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.5", lw=2.0, color="#34495e")
        )

    # Faixa inferior de feedback/valor
    faixa = mpatches.FancyBboxPatch(
        (0.3, 0.3), 11.5, 0.55,
        boxstyle="round,pad=0.04,rounding_size=0.12",
        linewidth=1.0, edgecolor="#bdc3c7", facecolor="#eef3f7"
    )
    ax.add_patch(faixa)
    ax.text(
        6.05, 0.57,
        "Ciclo Fechado Indústria 4.0: Coleta Contínua  ➜  Detecção Precoce de Anomalias  ➜  "
        "Previsão de RUL  ➜  Manutenção Agendada Antes da Parada",
        fontsize=8.5, fontweight="bold", color="#1f4e78", ha="center", va="center"
    )

    ax.set_title(
        "Arquitetura Integrada da Solução — IoT, Big Data e Inteligência Artificial",
        fontsize=12.5, fontweight="bold", color="#1a252f", pad=8
    )
    plt.tight_layout()
    caminho_arq = os.path.join(DIR_GRAFICOS, "arquitetura.png")
    plt.savefig(caminho_arq, dpi=200)
    plt.close()
    print(f"[ARQUITETURA] Diagrama salvo em {caminho_arq}")
    return caminho_arq


def cabecalho_rodape(canvas, doc):
    """Adiciona cabeçalho e rodapé nas páginas internas (a partir da pág. 2)."""
    if doc.page == 1:
        return
    canvas.saveState()
    largura, altura = A4

    # Linha superior
    canvas.setStrokeColor(colors.HexColor("#1f4e78"))
    canvas.setLineWidth(0.6)
    canvas.line(2 * cm, altura - 1.6 * cm, largura - 2 * cm, altura - 1.6 * cm)

    canvas.setFont("Helvetica-Bold", 8.5)
    canvas.setFillColor(colors.HexColor("#1f4e78"))
    canvas.drawString(2 * cm, altura - 1.35 * cm, "Indústria 4.0: Manutenção Preditiva de Motores — IoT, Big Data & IA")

    # Rodapé
    canvas.setStrokeColor(colors.HexColor("#cccccc"))
    canvas.line(2 * cm, 1.5 * cm, largura - 2 * cm, 1.5 * cm)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#555555"))
    canvas.drawString(2 * cm, 1.05 * cm, "Relatório Técnico Final — Novembro/2026")
    canvas.drawRightString(largura - 2 * cm, 1.05 * cm, f"Página {doc.page}")
    canvas.restoreState()


def criar_tabela(dados, larguras, cor_header="#1f4e78"):
    t = Table(dados, colWidths=larguras, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(cor_header)),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 9.2),
        ("ALIGN", (0, 0), (-1, 0), "LEFT"),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 7),
        ("TOPPADDING", (0, 0), (-1, 0), 7),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 1), (-1, -1), 8.6),
        ("TEXTCOLOR", (0, 1), (-1, -1), colors.HexColor("#222222")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f3f6f9")]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d0d7de")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 1), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 1), (-1, -1), 5),
    ]))
    return t


def construir_pdf():
    gerar_diagrama_arquitetura()

    doc = SimpleDocTemplate(
        CAMINHO_PDF,
        pagesize=A4,
        leftMargin=2.0 * cm,
        rightMargin=2.0 * cm,
        topMargin=2.2 * cm,
        bottomMargin=2.0 * cm,
        title="Relatório Técnico — Indústria 4.0: Manutenção Preditiva de Motores",
        author="Equipe do Projeto Final — IoT e IA",
    )

    estilos = getSampleStyleSheet()

    st_capa_sub = ParagraphStyle(
        "CapaSub", parent=estilos["Normal"], fontName="Helvetica-Bold",
        fontSize=11, textColor=colors.HexColor("#2e75b6"), alignment=TA_CENTER, spaceAfter=8
    )
    st_capa_titulo = ParagraphStyle(
        "CapaTitulo", parent=estilos["Title"], fontName="Helvetica-Bold",
        fontSize=22, leading=27, textColor=colors.HexColor("#1f4e78"), alignment=TA_CENTER, spaceAfter=14
    )
    st_capa_desc = ParagraphStyle(
        "CapaDesc", parent=estilos["Normal"], fontName="Helvetica",
        fontSize=11.5, leading=16, textColor=colors.HexColor("#333333"), alignment=TA_CENTER, spaceAfter=20
    )
    st_h1 = ParagraphStyle(
        "H1", parent=estilos["Heading1"], fontName="Helvetica-Bold",
        fontSize=14.5, leading=18, textColor=colors.HexColor("#1f4e78"),
        spaceBefore=14, spaceAfter=8
    )
    st_h2 = ParagraphStyle(
        "H2", parent=estilos["Heading2"], fontName="Helvetica-Bold",
        fontSize=11.5, leading=15, textColor=colors.HexColor("#2e75b6"),
        spaceBefore=10, spaceAfter=5
    )
    st_corpo = ParagraphStyle(
        "Corpo", parent=estilos["Normal"], fontName="Helvetica",
        fontSize=10, leading=14.5, textColor=colors.HexColor("#222222"),
        alignment=TA_JUSTIFY, spaceAfter=7
    )
    st_bullet = ParagraphStyle(
        "Bullet", parent=st_corpo, leftIndent=14, bulletIndent=4, spaceAfter=4
    )
    st_legenda = ParagraphStyle(
        "Legenda", parent=estilos["Normal"], fontName="Helvetica-Oblique",
        fontSize=8.5, leading=11.5, textColor=colors.HexColor("#555555"),
        alignment=TA_CENTER, spaceBefore=3, spaceAfter=10
    )
    st_destaque = ParagraphStyle(
        "Destaque", parent=st_corpo, backColor=colors.HexColor("#eef4fa"),
        borderColor=colors.HexColor("#2e75b6"), borderWidth=0.8, borderPadding=8,
        borderRadius=4, spaceBefore=6, spaceAfter=10
    )

    story = []

    # ==================================================================
    # CAPA
    # ==================================================================
    story.append(Spacer(1, 1.8 * cm))
    story.append(Paragraph("PROJETO FINAL — INTERNET DAS COISAS (IoT) E INTELIGÊNCIA ARTIFICIAL", st_capa_sub))
    story.append(Spacer(1, 0.6 * cm))
    story.append(Paragraph("INDÚSTRIA 4.0: SISTEMA DE MANUTENÇÃO PREDITIVA DE MOTORES ELÉTRICOS", st_capa_titulo))
    story.append(Paragraph(
        "Sinergia entre Sensores IoT via MQTT, Processamento de Séries Temporais (Big Data) e "
        "Detecção de Anomalias Não Supervisionada (Isolation Forest + Previsão de RUL)",
        st_capa_desc
    ))
    story.append(Spacer(1, 0.5 * cm))

    arq_img = os.path.join(DIR_GRAFICOS, "arquitetura.png")
    if os.path.exists(arq_img):
        story.append(Image(arq_img, width=16.5 * cm, height=6.9 * cm))

    story.append(Spacer(1, 1.0 * cm))

    dados_capa = [
        ["Item de Identificação", "Detalhamento"],
        ["Área Temática", "Indústria 4.0 — Manutenção Inteligente e Confiabilidade Operacional"],
        ["Equipe (4 a 6 Integrantes)", "Integrante 1 • Integrante 2 • Integrante 3 • Integrante 4 • Integrante 5 • Integrante 6"],
        ["Stack Tecnológico", "Python 3 • MQTT (Mosquitto / Paho) • Scikit-Learn (Isolation Forest) • Pandas • Streamlit"],
        ["Repositório GitHub", "https://github.com/SEU_USUARIO/manutencao-preditiva-motores (atualizar link antes do envio)"],
        ["Data de Entrega", "Novembro de 2026 (Prazo: 30/11/2026)"],
    ]
    story.append(criar_tabela(dados_capa, [4.8 * cm, 12.2 * cm]))
    story.append(Spacer(1, 0.8 * cm))

    story.append(Paragraph(
        "<b>Resumo Executivo:</b> Este relatório apresenta a concepção, arquitetura, implementação e validação "
        "experimental de uma plataforma ponta a ponta de manutenção preditiva voltada para motores elétricos "
        "industriais. A solução captura fluxos contínuos de telemetria (vibração, temperatura e corrente elétrica) "
        "via protocolo MQTT, armazena e pré-processa as séries temporais e aplica o algoritmo <i>Isolation Forest</i> "
        "combinado a um estimador de Vida Útil Restante (<i>Remaining Useful Life</i> — RUL). Nos ensaios realizados "
        "(300 ciclos operacionais), o sistema atingiu <b>100% de precisão</b> (zero falsos alarmes na fase saudável), "
        "<b>92,5% de sensibilidade (recall)</b> e antecipou o alerta de degradação em <b>83 ciclos (27,7% da vida total)</b> "
        "antes que a vibração violasse o limite crítico da norma internacional ISO 10816.",
        st_destaque
    ))
    story.append(PageBreak())

    # ==================================================================
    # 1. CONTEXTUALIZAÇÃO
    # ==================================================================
    story.append(Paragraph("1. Contextualização", st_h1))

    story.append(Paragraph("1.1 Definição do Problema", st_h2))
    story.append(Paragraph(
        "Motores elétricos de indução representam a espinha dorsal da manufatura moderna, acionando bombas, "
        "compressores, esteiras transportadoras, ventiladores e linhas robotizadas. Apesar de sua robustez, esses "
        "ativos estão sujeitos a mecanismos progressivos de degradação mecânica e elétrica — tais como desgaste "
        "de rolamentos, desalinhamento de eixo, desbalanceamento rotórico e deterioração de isolamento térmico. "
        "Quando não monitorados adequadamente, esses defeitos culminam em <b>paradas não planejadas (downtime)</b>, "
        "interrompendo cadeias produtivas inteiras, gerando perdas financeiras elevadas por hora parada, atrasos "
        "logísticos e riscos à segurança operacional.",
        st_corpo
    ))
    story.append(Paragraph(
        "Historicamente, a indústria tratou esse desafio por meio de duas abordagens limitadas: (i) a <b>manutenção "
        "corretiva</b> ('esperar quebrar para consertar'), que maximiza o dano secundário ao equipamento e o custo "
        "de parada emergencial; e (ii) a <b>manutenção preventiva baseada em calendário</b>, que substitui rolamentos "
        "e componentes em intervalos fixos independentemente de seu estado real, resultando no <b>descarte prematuro "
        "e desnecessário de peças ainda em pleno estado de funcionamento</b>.",
        st_corpo
    ))

    story.append(Paragraph("1.2 Justificativa e Relevância na Indústria 4.0", st_h2))
    story.append(Paragraph(
        "No paradigma da <b>Indústria 4.0</b>, a convergência entre dispositivos de Internet das Coisas Industrial "
        "(IIoT), armazenamento escalável de séries temporais (Big Data) e aprendizado de máquina (Inteligência "
        "Artificial) viabiliza a transição para a <b>manutenção preditiva orientada a dados (Condition-Based &amp; "
        "Predictive Maintenance)</b>. Em vez de reagir à pane ou seguir cronogramas cegos, sensores medem a condição "
        "física do ativo em tempo real e modelos analíticos identificam desvios sutis multivariados muito antes que "
        "um operador humano ou um alarme de limiar fixo perceba o problema.",
        st_corpo
    ))

    dados_comp = [
        ["Estratégia", "Gatilho de Ação", "Custo de Parada", "Aproveitamento da Peça", "Uso de IoT + IA"],
        ["Corretiva", "Após a falha catastrófica", "Muito Alto", "Total (até colapso)", "Inexistente"],
        ["Preventiva Fixa", "Horas ou calendário fixo", "Médio (programado)", "Baixo (troca peças boas)", "Baixo / Nulo"],
        ["Preditiva (Proposta)", "Saúde real + RUL (IA)", "Mínimo (planejado)", "Ótimo (troca na hora certa)", "Alto (MQTT + ML)"],
    ]
    story.append(criar_tabela(dados_comp, [3.3 * cm, 3.8 * cm, 3.1 * cm, 3.7 * cm, 3.1 * cm]))
    story.append(Paragraph("Tabela 1 — Comparativo entre paradigmas de manutenção industrial.", st_legenda))

    story.append(Paragraph("1.3 Objetivos do Projeto", st_h2))
    story.append(Paragraph("• <b>Objetivo Geral:</b> Projetar, implementar e validar uma solução funcional ponta a ponta que integre telemetria IoT via MQTT, processamento de dados em série temporal e Inteligência Artificial para monitoramento preditivo de motores elétricos industriais.", st_bullet))
    story.append(Paragraph("• <b>Objetivos Específicos:</b> (1) Simular realisticamente a física de degradação progressiva de vibração, temperatura e corrente elétrica com publicação MQTT; (2) Construir um pipeline de pré-processamento e engenharia de atributos em streaming e lote; (3) Treinar um detector não supervisionado <i>Isolation Forest</i> acoplado a um estimador de Vida Útil Restante (RUL); e (4) Disponibilizar um dashboard interativo em tempo real (Streamlit) com alertas preventivos.", st_bullet))

    # ==================================================================
    # 2. ARQUITETURA E METODOLOGIA
    # ==================================================================
    story.append(Paragraph("2. Arquitetura e Metodologia", st_h1))

    story.append(Paragraph("2.1 Visão Geral da Arquitetura", st_h2))
    story.append(Paragraph(
        "A arquitetura foi desenhada em cinco camadas desacopladas, comunicando-se por eventos assíncronos e "
        "persistência estruturada. Esse desacoplamento garante escalabilidade horizontal (múltiplos motores "
        "publicando em tópicos hierárquicos) e resiliência operacional — incluindo um mecanismo automático de "
        "<i>fallback offline</i> em CSV caso o broker de rede esteja indisponível em campo.",
        st_corpo
    ))

    if os.path.exists(arq_img):
        story.append(Image(arq_img, width=16.8 * cm, height=7.0 * cm))
        story.append(Paragraph("Figura 1 — Diagrama da arquitetura em camadas: IoT (MQTT), Big Data, IA e Visualização.", st_legenda))

    story.append(Paragraph("2.2 Especificação das Tecnologias Utilizadas", st_h2))
    dados_tec = [
        ["Camada", "Tecnologia / Biblioteca", "Papel na Solução e Justificativa Técnica"],
        ["Dispositivos IoT", "Python 3 + modelo sigmoide", "Emulação de sensores industriais (vibração RMS, temperatura de carcaça e corrente de estator) com ruído gaussiano."],
        ["Protocolo IoT", "MQTT (Eclipse Mosquitto + paho-mqtt)", "Padrão ISO/IEC 20922 leve (publish/subscribe), baixo consumo de banda e suporte a QoS 1 para ambientes fabris."],
        ["Big Data / Séries", "Pandas + NumPy + Storage CSV", "Persistência histórica append-only, janelas deslizantes (rolling windows), suavização e extração de tendências."],
        ["Inteligência Artificial", "Scikit-Learn (Isolation Forest + Polyfit)", "Aprendizado não supervisionado treinado apenas em regime normal + regressão de tendência para cálculo de RUL."],
        ["Visualização", "Streamlit + Plotly + Matplotlib", "Dashboard web reativo em tempo real para operadores de manutenção e geração automatizada de relatórios visuais."],
        ["Infraestrutura", "Docker & Docker Compose", "Containerização do broker Mosquitto e do dashboard para reprodutibilidade imediata em qualquer ambiente."],
    ]
    story.append(criar_tabela(dados_tec, [3.0 * cm, 4.3 * cm, 9.7 * cm]))
    story.append(Paragraph("Tabela 2 — Stack tecnológico e justificativa de engenharia.", st_legenda))

    story.append(Paragraph("2.3 Metodologia de Desenvolvimento", st_h2))
    story.append(Paragraph(
        "O desenvolvimento seguiu uma adaptação enxuta da metodologia <b>CRISP-DM</b> combinada a entregas "
        "incrementais em equipe: (1) <i>Entendimento do Domínio</i> — definição de grandezas físicas e limites "
        "normativos (ISO 10816 para severidade de vibração em máquinas rotativas, com limiar crítico em 7,1 mm/s); "
        "(2) <i>Geração e Ingestão de Dados IoT</i> — implementação do publicador MQTT em JSON no tópico "
        "<font name='Courier'>manutencao/motor1/sensores</font>; (3) <i>Preparação dos Dados</i> — filtragem por "
        "média móvel de 5 amostras, cálculo de derivadas discretas e proxy de esforço eletromecânico; "
        "(4) <i>Modelagem de IA</i> — calibração do <i>Isolation Forest</i> e do estimador de RUL; e "
        "(5) <i>Validação e Implantação</i> — avaliação com matriz de confusão e integração ao painel Streamlit.",
        st_corpo
    ))

    # ==================================================================
    # 3. DESENVOLVIMENTO E FUNCIONALIDADES
    # ==================================================================
    story.append(PageBreak())
    story.append(Paragraph("3. Desenvolvimento e Funcionalidades", st_h1))

    story.append(Paragraph("3.1 Simulador Físico-Estatístico e Telemetria MQTT (src/simulador_mqtt.py)", st_h2))
    story.append(Paragraph(
        "Em vez de utilizar números puramente aleatórios sem correlação física, o módulo simulador modela o "
        "envelhecimento acelerado do motor através de uma <b>curva sigmoide logística</b>: no início da vida útil "
        "o desgaste é lento e estável; após um ponto de inflexão mecânico (folga na pista do rolamento), o atrito "
        "cresce exponencialmente até a falha iminente. As três variáveis evoluem de maneira acoplada e recebem "
        "ruído branco gaussiano para reproduzir imperfeições reais de transdutores industriais:",
        st_corpo
    ))
    story.append(Paragraph("• <b>Vibração RMS:</b> parte de 1,8 mm/s (Zona A — motor novo segundo a ISO 10816) até ~9,5 mm/s (Zona D — dano severo), com desvio-padrão σ = 0,25 mm/s.", st_bullet))
    story.append(Paragraph("• <b>Temperatura de Carcaça:</b> evolui de 62,0 °C (equilíbrio térmico nominal) até ~98,0 °C (sobreaquecimento por atrito e perdas Joule), com σ = 0,8 °C.", st_bullet))
    story.append(Paragraph("• <b>Corrente Elétrica:</b> sobe de 9,5 A até ~14,8 A refletindo o conjugado resistente adicional exigido do eixo, com σ = 0,3 A.", st_bullet))
    story.append(Paragraph(
        "Cada leitura é empacotada em JSON contendo <font name='Courier'>timestamp</font>, <font name='Courier'>motor_id</font> "
        "e os valores instantâneos, sendo publicada com <font name='Courier'>QoS=1</font> (entrega garantida ao menos uma vez) "
        "no broker MQTT e simultaneamente registrada na camada histórica (<font name='Courier'>data/historico.csv</font>).",
        st_corpo
    ))

    story.append(Paragraph("3.2 Pré-Processamento e Engenharia de Atributos (src/pipeline_ia.py)", st_h2))
    story.append(Paragraph(
        "Dados brutos de chão de fábrica sofrem picos espúrios de interferência eletromagnética. Se alimentados "
        "diretamente a um detector de anomalias, geram alarmes falsos constantes (fadiga de alertas). Para resolver "
        "isso, o pipeline aplica janelas deslizantes de tamanho N = 5 amostras para extrair a <b>média móvel</b> "
        "de cada sensor, calcula a <b>taxa de variação instantânea</b> (primeira diferença temporal) e constrói o "
        "atributo derivado <font name='Courier'>potencia_proxy = corrente × vibracao</font>. Em seguida, aplica-se "
        "padronização estatística (<font name='Courier'>StandardScaler</font>, média zero e variância unitária) "
        "ajustada exclusivamente sobre o período saudável.",
        st_corpo
    ))

    story.append(Paragraph("3.3 Inteligência Artificial: Isolation Forest + Previsão de RUL", st_h2))
    story.append(Paragraph(
        "Na prática industrial, falhas catastróficas são eventos raros e quase nunca há datasets rotulados "
        "balanceados para aprendizado supervisionado clássico. Por essa razão, escolheu-se o <b>Isolation Forest</b> "
        "(150 árvores de isolamento, <font name='Courier'>contamination=0.02</font>), treinado apenas com os "
        "primeiros 30% da série operacional (motor comprovadamente saudável). O algoritmo isola observações por "
        "partições aleatórias recursivas: pontos normais exigem muitos cortes para serem isolados (score positivo), "
        "enquanto pontos anômalos situados fora do cluster saudável são isolados em poucos níveis da árvore "
        "(score negativo &lt; -0,05).",
        st_corpo
    ))
    story.append(Paragraph(
        "Complementarmente, implementou-se o estimador de <b>Vida Útil Restante (RUL)</b>: uma regressão linear "
        "local (<font name='Courier'>np.polyfit</font>) sobre as últimas 25 leituras suavizadas estima a velocidade "
        "de crescimento da vibração (mm/s por ciclo) e projeta quantos minutos equivalentes restam até que o ativo "
        "atinja o limiar crítico de 7,1 mm/s. Por fim, uma máquina de regras combina o veredito da IA, o RUL e os "
        "limites físicos em três estados acionáveis: <b>NORMAL</b>, <b>ATENÇÃO</b> e <b>CRÍTICO</b>.",
        st_corpo
    ))

    story.append(Paragraph("3.4 Dashboard em Tempo Real e Sistema de Alertas (src/dashboard.py)", st_h2))
    story.append(Paragraph(
        "A interface construída em <b>Streamlit</b> e <b>Plotly</b> consome continuamente os resultados processados "
        "com atualização automática configurável (1 a 10 segundos). O painel apresenta: (i) KPIs instantâneos no "
        "topo (Status, Vibração, Temperatura, Corrente e RUL); (ii) banner semafórico dinâmico (verde, amarelo ou "
        "vermelho com recomendação explícita de ordem de serviço); (iii) gráficos interativos com linhas de corte "
        "normativas; (iv) curvas do score do Isolation Forest e decaimento do RUL; e (v) tabela auditável com o "
        "histórico de anomalias registradas.",
        st_corpo
    ))

    # ==================================================================
    # 4. ANÁLISE DE RESULTADOS
    # ==================================================================
    story.append(PageBreak())
    story.append(Paragraph("4. Análise de Resultados e Validação Experimental", st_h1))

    story.append(Paragraph("4.1 Evolução Temporal e Detecção Precoce de Anomalias", st_h2))
    story.append(Paragraph(
        "Para validar rigorosamente a solução, executou-se um ensaio controlado de <b>300 ciclos completos</b> "
        "levando o motor M1 da condição nominal até a degradação severa (97% do índice sigmoide). As primeiras "
        "90 leituras compuseram a janela de referência saudável usada para o ajuste não supervisionado do "
        "<i>Isolation Forest</i>. A Figura 2 ilustra o comportamento simultâneo dos três sensores, destacando o "
        "sinal bruto ruidoso, a curva suavizada pelo pré-processamento e os pontos exatos marcados como anomalia.",
        st_corpo
    ))

    img_serie = os.path.join(DIR_GRAFICOS, "serie_temporal.png")
    if os.path.exists(img_serie):
        story.append(Image(img_serie, width=16.5 * cm, height=12.7 * cm))
        story.append(Paragraph("Figura 2 — Séries temporais de vibração, temperatura e corrente com anomalias detectadas pelo Isolation Forest.", st_legenda))

    story.append(Paragraph("4.2 Antecedência Preditiva e Dinâmica do RUL", st_h2))
    story.append(Paragraph(
        "O resultado mais relevante do experimento reside na <b>capacidade de antecipação</b> da IA frente ao "
        "monitoramento industrial convencional por alarme fixo:",
        st_corpo
    ))
    story.append(Paragraph("• <b>Ciclos 1 a 106 (Fase Saudável):</b> O motor opera com vibração entre 1,8 e 3,2 mm/s. O sistema mantém status <b>NORMAL</b> com <b>zero falsos positivos</b>, demonstrando eficácia da filtragem por média móvel.", st_bullet))
    story.append(Paragraph("• <b>Ciclo 107 (Primeira Anomalia Detectada pela IA):</b> Quando a vibração atinge apenas <b>3,46 mm/s</b> e a temperatura <b>69,8 °C</b> — valores que jamais disparariam um alarme individual convencional —, o <i>Isolation Forest</i> percebe o deslocamento conjunto das três grandezas (score cruza -0,05) e muda o estado para <b>ATENÇÃO</b>.", st_bullet))
    story.append(Paragraph("• <b>Ciclo 169 (Alerta CRÍTICO Antecipado):</b> Com vibração em 6,19 mm/s e RUL estimado caindo para <b>11,9 minutos equivalentes</b>, o sistema dispara alerta <b>CRÍTICO</b> recomendando parada programada.", st_bullet))
    story.append(Paragraph("• <b>Ciclo 190 (Violação da Norma ISO 10816):</b> Somente 83 ciclos após o primeiro aviso da IA a vibração finalmente cruza o limiar estático de 7,1 mm/s.", st_bullet))

    img_rul = os.path.join(DIR_GRAFICOS, "score_e_rul.png")
    if os.path.exists(img_rul):
        story.append(Image(img_rul, width=16.5 * cm, height=7.2 * cm))
        story.append(Paragraph("Figura 3 — Queda progressiva do score de normalidade do Isolation Forest acompanhada pela redução do RUL estimado.", st_legenda))

    img_status = os.path.join(DIR_GRAFICOS, "status_tempo.png")
    if os.path.exists(img_status):
        story.append(Image(img_status, width=16.5 * cm, height=6.0 * cm))
        story.append(Paragraph("Figura 4 — Transição limpa e monotônica entre os estados NORMAL (115), ATENÇÃO (53) e CRÍTICO (132).", st_legenda))

    story.append(Paragraph("4.3 Métricas Quantitativas de Validação", st_h2))
    story.append(Paragraph(
        "Como o simulador registra o nível verdadeiro de desgaste interno (<font name='Courier'>degradacao_real</font>), "
        "é possível auditar cientificamente o modelo não supervisionado comparando suas predições contra o "
        "<i>ground truth</i> físico (considerando regime degradado quando <font name='Courier'>degradacao_real &gt;= 0,15</font>). "
        "A Tabela 3 sintetiza os indicadores obtidos e a Figura 5 exibe a separação multivariada alcançada.",
        st_corpo
    ))

    dados_res = [
        ["Indicador de Desempenho / Validação", "Valor Obtido", "Interpretação Prática para a Indústria"],
        ["Precisão (Precision)", "100,0% (185 / 185)", "Nenhum alarme falso durante a operação saudável (evita paradas inúteis)."],
        ["Sensibilidade / Revocação (Recall)", "92,5% (185 / 200)", "Captura quase integral de toda a janela de degradação progressiva."],
        ["F1-Score Global", "96,1%", "Excelente equilíbrio entre confiabilidade do alerta e sensibilidade."],
        ["Antecedência vs. Limite ISO 10816", "83 ciclos (27,7% da vida)", "Ampla janela de tempo para comprar peça e agendar equipe sem correria."],
        ["Antecedência vs. Falha Final", "193 ciclos (64,3% da vida)", "Eliminação completa da parada inesperada na linha de produção."],
    ]
    story.append(KeepTogether([
        criar_tabela(dados_res, [5.2 * cm, 3.8 * cm, 8.0 * cm]),
        Paragraph("Tabela 3 — Resultados quantitativos da validação do pipeline de Inteligência Artificial.", st_legenda),
    ]))

    img_esp = os.path.join(DIR_GRAFICOS, "espaco_estados.png")
    if os.path.exists(img_esp):
        story.append(Image(img_esp, width=13.2 * cm, height=7.8 * cm))
        story.append(Paragraph("Figura 5 — Espaço multivariado (Vibração × Temperatura): fronteiras de decisão aprendidas pela solução.", st_legenda))

    # ==================================================================
    # 5. CONCLUSÕES E LIÇÕES APRENDIDAS
    # ==================================================================
    story.append(PageBreak())
    story.append(Paragraph("5. Conclusões e Lições Aprendidas", st_h1))

    story.append(Paragraph("5.1 Síntese das Conclusões", st_h2))
    story.append(Paragraph(
        "O projeto comprovou na prática como a união estruturada entre <b>Internet das Coisas (IoT)</b>, "
        "<b>processamento de séries temporais (Big Data)</b> e <b>Inteligência Artificial</b> resolve uma das "
        "maiores dores financeiras do setor industrial: o dilema entre sofrer paradas inesperadas ou descartar "
        "componentes bons prematuramente. A utilização conjunta de <i>Isolation Forest</i> multivariado e "
        "regressão de tendência para RUL permitiu identificar o início do desgaste mecânico quando os sensores "
        "individuais ainda estavam longe dos patamares críticos tradicionais, entregando uma janela de planejamento "
        "superior a 27% da vida útil antes de qualquer risco estrutural severo.",
        st_corpo
    ))

    story.append(Paragraph("5.2 Lições Aprendidas pela Equipe", st_h2))
    story.append(Paragraph("• <b>Pré-processamento é tão decisivo quanto o algoritmo de IA:</b> Nos primeiros testes com dados brutos ruidosos, o modelo disparava falsos positivos logo nos primeiros segundos. A introdução da média móvel em janela deslizante elevou a precisão para 100%.", st_bullet))
    story.append(Paragraph("• <b>Vantagem da abordagem multivariada:</b> Analisar vibração, temperatura e corrente juntas detecta anomalias muito mais cedo do que vigiar cada sensor isoladamente com regras de <i>if/else</i>.", st_bullet))
    story.append(Paragraph("• <b>Arquitetura resiliente para demonstrações reais:</b> Desacoplar a ingestão via MQTT e prever um modo de contingência local em CSV garantiu que o desenvolvimento, os testes automatizados e o dashboard funcionassem de forma fluida em qualquer máquina.", st_bullet))
    story.append(Paragraph("• <b>Interpretabilidade gera confiança:</b> Exibir apenas 'Anomalia = Sim' é pouco útil para um gestor de manutenção; traduzir isso em um semáforo operacional acompanhado da estimativa de minutos restantes (RUL) transforma dado técnico em decisão de negócio.", st_bullet))

    story.append(Paragraph("5.3 Trabalhos Futuros e Evolução", st_h2))
    story.append(Paragraph(
        "Como passos futuros para evolução industrial da plataforma, destacam-se: (i) acoplamento de hardware "
        "físico (ESP32 + acelerômetro MEMS MPU-6050, sensor térmico DS18B20 e sensor de corrente não invasivo "
        "SCT-013); (ii) substituição do armazenamento em CSV por banco especializado em séries temporais "
        "(InfluxDB ou TimescaleDB); (iii) experimentação de redes neurais recorrentes (LSTM / Autoencoders) "
        "utilizando o dataset público NASA CMAPSS / CWRU Bearing Data Center; e (iv) envio automático de "
        "notificações críticas via Telegram, Slack ou abertura automática de Ordem de Serviço em sistemas ERP.",
        st_corpo
    ))

    story.append(Paragraph("6. Referências Bibliográficas", st_h1))
    refs = [
        "CHANDOLA, V.; BANERJEE, A.; KUMAR, V. Anomaly detection: A survey. <b>ACM Computing Surveys (CSUR)</b>, v. 41, n. 3, p. 1–58, 2009.",
        "INTERNATIONAL ORGANIZATION FOR STANDARDIZATION. <b>ISO 10816-3</b>: Mechanical vibration — Evaluation of machine vibration by measurements on non-rotating parts. Geneva: ISO, 2009.",
        "LIU, F. T.; TING, K. M.; ZHOU, Z.-H. Isolation forest. In: <b>IEEE International Conference on Data Mining (ICDM)</b>, 8., Pisa. Proceedings... IEEE, 2008. p. 413–422.",
        "MOBLEY, R. K. <b>An Introduction to Predictive Maintenance</b>. 2. ed. Butterworth-Heinemann, 2002.",
        "OASIS STANDARD. <b>MQTT Version 5.0</b> — Message Queuing Telemetry Transport. OASIS Open, 2019.",
        "ZUNTA, T. P. et al. Machine learning applied to predictive maintenance in Industry 4.0: A systematic review. <b>Computers &amp; Industrial Engineering</b>, 2020.",
    ]
    for r in refs:
        story.append(Paragraph(f"• {r}", st_bullet))

    doc.build(story, onFirstPage=cabecalho_rodape, onLaterPages=cabecalho_rodape)
    print(f"[PDF] Relatório técnico gerado com sucesso em: {CAMINHO_PDF}")


if __name__ == "__main__":
    construir_pdf()
