# Gera os gráficos PNG, a tabela CSV e os textos formatados para o terminal e para o log.

import csv
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from src.metricas import (
    ber_teorica,
    calcular_taxa_nyquist,
    eficiencia_espectral,
    taxa_do_codigo,
)
from src.modulacao import bits_por_simbolo
from src.simulacao import CENARIOS


# Cores e marcadores usados para diferenciar cada cenário nos gráficos
ESTILOS_CENARIOS = {
    "NRZ-BPSK": {"color": "#1f77b4", "marker": "o", "linestyle": "-", "linewidth": 1.8},
    "NRZ-QPSK": {"color": "#ff7f0e", "marker": "s", "linestyle": "-", "linewidth": 1.8},
    "MAN-BPSK": {"color": "#2ca02c", "marker": "^", "linestyle": "-.", "linewidth": 1.8},
    "MAN-QPSK": {"color": "#d62728", "marker": "D", "linestyle": ":", "linewidth": 1.8},
}


# Salva todos os resultados da simulação de BER em um arquivo CSV.
def salvar_csv(resultados, caminho_csv):
    caminho = Path(caminho_csv)
    caminho.parent.mkdir(parents=True, exist_ok=True)

    colunas = [
        "cenario",
        "codificacao",
        "modulacao",
        "snr_db",
        "n_bits",
        "erros",
        "ber_simulada",
        "ber_teorica",
        "pares_invalidos",
    ]

    with caminho.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=colunas)
        escritor.writeheader()
        escritor.writerows(resultados)


# Desenha a curva teórica tracejada e as curvas simuladas escolhidas em um gráfico (escala log).
def _plotar_curvas_no_eixo(ax, resultados, lista_snr_db, cenarios_alvo, titulo):
    snrs_continuos = np.linspace(min(lista_snr_db), max(lista_snr_db), 200)
    bers_teoricas = [ber_teorica(float(snr)) for snr in snrs_continuos]
    ax.semilogy(
        snrs_continuos,
        bers_teoricas,
        color="black",
        linestyle="--",
        linewidth=1.8,
        label="Teórica (BPSK/QPSK Gray)",
        zorder=2,
    )

    for id_cenario in cenarios_alvo:
        pontos = [
            reg
            for reg in resultados
            if reg["cenario"] == id_cenario and reg["erros"] > 0
        ]
        if not pontos:
            continue

        eixo_x = [reg["snr_db"] for reg in pontos]
        eixo_y = [reg["ber_simulada"] for reg in pontos]
        estilo = ESTILOS_CENARIOS[id_cenario]

        ax.semilogy(
            eixo_x,
            eixo_y,
            label=id_cenario,
            markersize=6,
            zorder=3,
            **estilo,
        )

    ax.set_title(titulo, fontsize=11, fontweight="bold")
    ax.set_xlabel("SNR (Eb/N0) [dB]", fontsize=10)
    ax.set_ylabel("BER", fontsize=10)
    ax.set_xticks(lista_snr_db)
    ax.set_ylim(1e-6, 1.0)
    ax.grid(True, which="both", linestyle=":", linewidth=0.7, alpha=0.8)
    ax.legend(loc="lower left", frameon=True)


# Cria uma imagem PNG com um único gráfico para os cenários informados.
def _plotar_conjunto(resultados, lista_snr_db, cenarios_alvo, titulo, caminho_saida):
    fig, ax = plt.subplots(figsize=(8.5, 5.5), dpi=150)
    _plotar_curvas_no_eixo(ax, resultados, lista_snr_db, cenarios_alvo, titulo)
    fig.tight_layout()

    caminho = Path(caminho_saida)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(caminho, dpi=150)
    plt.close(fig)


# Gera o gráfico de barras de eficiência espectral com eixo secundário da taxa de Nyquist.
def gerar_grafico_eficiencia(caminho_saida, largura_banda_hz=1000.0):
    nomes = []
    eficiencias = []
    taxas_bps = []
    cores = []

    for id_cenario, codificacao, modulacao in CENARIOS:
        efic = eficiencia_espectral(modulacao, codificacao)
        taxa = calcular_taxa_nyquist(efic, largura_banda_hz)
        nomes.append(id_cenario)
        eficiencias.append(efic)
        taxas_bps.append(taxa)
        cores.append(ESTILOS_CENARIOS[id_cenario]["color"])

    fig, ax_esq = plt.subplots(figsize=(8.5, 5.5), dpi=150)
    ax_esq.set_axisbelow(True)
    barras = ax_esq.bar(nomes, eficiencias, color=cores, width=0.55, edgecolor="none", zorder=3)

    limite_esq = 2.35
    ax_esq.set_title("Eficiência espectral por cenário (B = 1 kHz)", fontsize=11, fontweight="bold")
    ax_esq.set_ylabel("Eficiência espectral [bit info / símbolo]", fontsize=10)
    ax_esq.set_xlim(-0.6, len(nomes) - 0.4)
    ax_esq.set_ylim(0, limite_esq)
    ticks_esq = [0.0, 0.5, 1.0, 1.5, 2.0]
    ax_esq.set_yticks(ticks_esq)
    ax_esq.grid(True, axis="y", linestyle=":", linewidth=0.7, alpha=0.8)

    # Eixo secundário à direita alinhado com a taxa de Nyquist correspondente
    ax_dir = ax_esq.twinx()
    ax_dir.set_ylabel("Taxa de Nyquist [bps]", fontsize=10)
    ax_dir.set_ylim(0, calcular_taxa_nyquist(limite_esq, largura_banda_hz))
    ax_dir.set_yticks([calcular_taxa_nyquist(v, largura_banda_hz) for v in ticks_esq])

    for barra, efic, taxa in zip(barras, eficiencias, taxas_bps):
        texto_efic = f"{efic:.1f}".replace(".", ",")
        rotulo = f"{texto_efic} bit/símb · {int(round(taxa))} bps"
        ax_esq.text(
            barra.get_x() + barra.get_width() / 2.0,
            efic + 0.05,
            rotulo,
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
        )

    fig.tight_layout()
    caminho = Path(caminho_saida)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(caminho, dpi=150)
    plt.close(fig)


# Gera e salva os 4 gráficos PNG na pasta de resultados.
def gerar_graficos(resultados, lista_snr_db, pasta_resultados):
    pasta = Path(pasta_resultados)
    pasta.mkdir(parents=True, exist_ok=True)

    _plotar_conjunto(
        resultados,
        lista_snr_db,
        ["NRZ-BPSK", "NRZ-QPSK", "MAN-BPSK", "MAN-QPSK"],
        "BER × SNR (Eb/N0) — Todos os cenários",
        pasta / "ber_todos.png",
    )

    _plotar_conjunto(
        resultados,
        lista_snr_db,
        ["NRZ-BPSK", "NRZ-QPSK"],
        "BER × SNR (Eb/N0) — Comparação de modulações (BPSK vs QPSK)",
        pasta / "ber_modulacoes.png",
    )

    # Gráfico de codificação dividido em dois painéis (BPSK à esquerda, QPSK à direita)
    fig, (ax_bpsk, ax_qpsk) = plt.subplots(1, 2, figsize=(12, 5.0), dpi=150, sharey=True)
    _plotar_curvas_no_eixo(
        ax_bpsk,
        resultados,
        lista_snr_db,
        ["NRZ-BPSK", "MAN-BPSK"],
        "BPSK: NRZ × Manchester",
    )
    _plotar_curvas_no_eixo(
        ax_qpsk,
        resultados,
        lista_snr_db,
        ["NRZ-QPSK", "MAN-QPSK"],
        "QPSK: NRZ × Manchester",
    )
    ax_qpsk.set_ylabel("")
    fig.suptitle(
        "BER × SNR (Eb/N0) — Impacto da codificação de canal (NRZ vs Manchester)",
        fontsize=12,
        fontweight="bold",
    )
    fig.tight_layout()
    fig.savefig(pasta / "ber_codificacao.png", dpi=150)
    plt.close(fig)

    gerar_grafico_eficiencia(pasta / "eficiencia_espectral.png")


# Formata cada etapa do pipeline passo a passo (MAN-QPSK) com rótulos alinhados.
def formatar_pipeline_passo_a_passo(detalhes):
    bits_orig = [str(int(b)) for b in detalhes["bits_originais"]]
    bits_cod = [str(int(b)) for b in detalhes["bits_codificados"]]
    bits_dem = [str(int(b)) for b in detalhes["bits_demodulados"]]
    bits_dec = [str(int(b)) for b in detalhes["bits_decodificados"]]

    bytes_orig = " ".join("".join(bits_orig[i : i + 8]) for i in range(0, len(bits_orig), 8))
    bytes_dec = " ".join("".join(bits_dec[i : i + 8]) for i in range(0, len(bits_dec), 8))

    pares_cod = [f"{bits_cod[i]}{bits_cod[i + 1]}" for i in range(0, len(bits_cod), 2)]
    pares_dem = [f"{bits_dem[i]}{bits_dem[i + 1]}" for i in range(0, len(bits_dem), 2)]
    marcadores = [
        "^^" if par_dem != par_cod else "  "
        for par_cod, par_dem in zip(pares_cod, pares_dem)
    ]

    simb_tx = detalhes["simbolos_transmitidos"][:8]
    simb_rx = detalhes["simbolos_recebidos"][:8]
    str_tx = " ".join(f"({s.real:+.2f},{s.imag:+.2f})" for s in simb_tx) + " ..."
    str_rx = " ".join(f"({s.real:+.2f},{s.imag:+.2f})" for s in simb_rx) + " ..."

    n_inv = detalhes["pares_invalidos"]
    texto_inv = "1 par inválido detectado" if n_inv == 1 else f"{n_inv} pares inválidos detectados"

    largura = 23
    prefixo_vazio = " " * (largura + 4)

    linhas = [
        f"  Cenário: MAN-QPSK | SNR (Eb/N0) = {detalhes['snr_db']} dB",
        "",
        f"  {'[1] Texto original':<{largura}}: \"{detalhes['texto_original']}\"",
        f"  {'[2] Bits (ASCII)':<{largura}}: {bytes_orig}",
        f"  {'[3] Após Manchester':<{largura}}: {' '.join(pares_cod)}",
        f"  {'[4] Símbolos QPSK tx':<{largura}}: {str_tx}",
        f"  {'[5] Símbolos rx (ruído)':<{largura}}: {str_rx}",
        f"  {'[6] Bits demodulados':<{largura}}: {' '.join(pares_dem)}",
    ]

    if "^^" in marcadores:
        linhas.append(f"{prefixo_vazio}{' '.join(marcadores).rstrip()}")

    linhas.append(f"  {'[7] Após decodificar':<{largura}}: {bytes_dec}  ({texto_inv})")
    linhas.append(f"  {'[8] Texto recebido':<{largura}}: \"{detalhes['texto_recebido']}\"")
    return "\n".join(linhas)


# Monta o texto comparando a mensagem enviada com a recebida na demonstração.
def formatar_demonstracao(resultados_demo):
    linhas = []
    for item in resultados_demo:
        linhas.append(
            f"  [{item['cenario']}] SNR = {item['snr_db']:2d} dB | "
            f"Erros: {item['erros']:3d}/{item['n_bits']} | BER: {item['ber']:.4e} | "
            f"Pares invalidos: {item['pares_invalidos']}"
        )
        linhas.append(f"    Enviado:  \"{item['texto_enviado']}\"")
        linhas.append(f"    Recebido: \"{item['texto_recebido']}\"")
    return "\n".join(linhas)


# Monta a tabela de BER simulada e teórica para todos os cenários e SNRs.
def formatar_tabela_ber(resultados_ber):
    linhas = []
    cabecalho = (
        f"  {'Cenario':<10} {'SNR(dB)':>7} {'Bits':>8} {'Erros':>8} "
        f"{'BER Simulada':>14} {'BER Teorica':>14} {'Pares Inv.':>11}  Observacao"
    )
    linhas.append(cabecalho)
    linhas.append("  " + "-" * (len(cabecalho) - 2))

    for reg in resultados_ber:
        if reg["erros"] == 0:
            obs = f"0 erros em {reg['n_bits']} bits (BER < {1.0 / reg['n_bits']:.2e})"
            ber_str = "0.0000e+00"
        else:
            obs = ""
            ber_str = f"{reg['ber_simulada']:.4e}"

        linhas.append(
            f"  {reg['cenario']:<10} {reg['snr_db']:>7} {reg['n_bits']:>8} {reg['erros']:>8} "
            f"{ber_str:>14} {reg['ber_teorica']:>14.4e} {reg['pares_invalidos']:>11}  {obs}"
        )
    return "\n".join(linhas)


# Monta a tabela de eficiência espectral e taxa de Nyquist para a banda informada.
def formatar_tabela_eficiencia(largura_banda_hz=1000.0):
    linhas = []
    cab_ef = (
        f"  {'Cenario':<10} {'Bits/Simb (k)':>14} {'Taxa Codigo':>12} "
        f"{'Eficiencia (bit info/simb)':>27} {'Taxa Nyquist (bps)':>20}"
    )
    linhas.append(cab_ef)
    linhas.append("  " + "-" * (len(cab_ef) - 2))

    for id_cenario, codificacao, modulacao in CENARIOS:
        k = bits_por_simbolo(modulacao)
        r_cod = taxa_do_codigo(codificacao)
        efic = eficiencia_espectral(modulacao, codificacao)
        taxa_bps = calcular_taxa_nyquist(efic, largura_banda_hz)
        linhas.append(
            f"  {id_cenario:<10} {k:>14d} {r_cod:>12.1f} {efic:>27.1f} {taxa_bps:>20.1f}"
        )
    return "\n".join(linhas)


# Junta todas as informações da execução, salva no arquivo de log e retorna o texto.
def montar_e_salvar_log(
    parametros,
    detalhes_pipeline,
    resultados_demo,
    resultados_ber,
    caminho_log,
):
    linhas = []
    agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    mensagem = parametros["mensagem"]
    largura_banda_hz = 1000.0

    linhas.append("=" * 80)
    linhas.append("SIMULACAO DE SISTEMA DE TRANSMISSAO DIGITAL - REDES DE COMPUTADORES (UNISINOS)")
    linhas.append("=" * 80)
    linhas.append(f"Data/hora: {agora}")
    linhas.append("Parametros:")
    linhas.append(f"  Mensagem:          \"{mensagem}\" ({len(mensagem)} caracteres, {len(mensagem) * 8} bits)")
    linhas.append(
        f"  Faixa de SNR:      {parametros['snr_minima_db']} a {parametros['snr_maxima_db']} dB "
        f"(passo {parametros['passo_snr_db']} dB) — Eb/N0 por bit transmitido no canal"
    )
    linhas.append(
        f"  Bits por ponto:    minimo {parametros['bits_por_ponto']} "
        f"(efetivo: {parametros['n_bits_efetivo']} bits)"
    )
    linhas.append(f"  Semente aleatoria: {parametros['semente']}")
    linhas.append("")

    linhas.append("-" * 80)
    linhas.append("1. PIPELINE PASSO A PASSO (MAN-QPSK)")
    linhas.append("-" * 80)
    linhas.append(formatar_pipeline_passo_a_passo(detalhes_pipeline))
    linhas.append("")

    linhas.append("-" * 80)
    linhas.append("2. DEMONSTRACAO COM A MENSAGEM REAL (SEM REPETICAO)")
    linhas.append("-" * 80)
    linhas.append(formatar_demonstracao(resultados_demo))
    linhas.append("")

    linhas.append("-" * 80)
    linhas.append("3. TABELA DE BER SIMULADA X TEORICA (Eixo X = Eb/N0 do canal)")
    linhas.append("-" * 80)
    linhas.append(formatar_tabela_ber(resultados_ber))
    linhas.append("")

    linhas.append("-" * 80)
    linhas.append(f"4. EFICIENCIA ESPECTRAL E TAXA DE NYQUIST (B = {largura_banda_hz / 1000:.0f} kHz)")
    linhas.append("-" * 80)
    linhas.append(formatar_tabela_eficiencia(largura_banda_hz))
    linhas.append("=" * 80)

    texto_log = "\n".join(linhas) + "\n"
    caminho = Path(caminho_log)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(texto_log, encoding="utf-8")
    return texto_log
