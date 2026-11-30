# Programa principal do simulador de transmissão digital (Trabalho II - Redes UNISINOS).
# Roda todas as etapas em sequência, pausando entre elas para facilitar a leitura.

from pathlib import Path

from src.fonte import gerar_bits_simulacao
from src.graficos import (
    formatar_demonstracao,
    formatar_pipeline_passo_a_passo,
    formatar_tabela_ber,
    formatar_tabela_eficiencia,
    gerar_graficos,
    montar_e_salvar_log,
    salvar_csv,
)
from src.simulacao import (
    executar_demonstracao,
    executar_pipeline_passo_a_passo,
    varrer_snr,
)

# ==============================================================================
# CONFIGURAÇÕES DA SIMULAÇÃO (edite estes valores conforme desejado)
# ==============================================================================
SNR_MINIMA_DB = 0                 # menor SNR (Eb/N0, relação sinal-ruído em dB) simulada
SNR_MAXIMA_DB = 9                 # maior SNR (Eb/N0, em dB) simulada
PASSO_SNR_DB = 1                  # intervalo em dB entre um ponto de SNR e o próximo
BITS_POR_PONTO = 200000           # mínimo de bits enviados em cada ponto para medir erros raros
SEMENTE = 42                      # número fixo para gerar sempre o mesmo ruído aleatório
SNRS_DEMONSTRACAO_DB = [0, 4, 8]  # valores de SNR usados para mostrar o texto se corrompendo
SNR_PIPELINE_DB = 3               # SNR (em dB) usada na etapa 1 (pipeline passo a passo)


# Pausa o programa entre uma etapa e outra até o usuário apertar ENTER.
def pausar():
    input("\nPressione ENTER para continuar...")


# Coordena a execução completa: pipeline passo a passo, demonstração, simulação, eficiência e arquivos.
def main():
    mensagem = "Redes de Computadores - UNISINOS 2026"

    # Etapa 1: mostra cada passo do pipeline (MAN-QPSK) nos 2 primeiros caracteres da mensagem
    print("\n==================== 1. PIPELINE PASSO A PASSO ====================")
    detalhes_pipeline = executar_pipeline_passo_a_passo(mensagem[:2], SNR_PIPELINE_DB, SEMENTE)
    print(formatar_pipeline_passo_a_passo(detalhes_pipeline))
    pausar()

    # Etapa 2: envia a mensagem real (sem repetir) em 3 níveis de ruído para ver o texto corromper
    print("\n==================== 2. DEMONSTRAÇÃO COM A MENSAGEM ====================")
    resultados_demo = executar_demonstracao(mensagem, SNRS_DEMONSTRACAO_DB, SEMENTE)
    print(formatar_demonstracao(resultados_demo))
    pausar()

    # Etapa 3: repete a mensagem até atingir BITS_POR_PONTO e mede a BER de 0 a 9 dB
    print("\n==================== 3. SIMULAÇÃO DE BER ====================")
    lista_snr_db = list(range(SNR_MINIMA_DB, SNR_MAXIMA_DB + 1, PASSO_SNR_DB))
    bits_simulacao = gerar_bits_simulacao(mensagem, BITS_POR_PONTO)
    resultados_ber = varrer_snr(
        bits_simulacao,
        lista_snr_db,
        SEMENTE,
        mostrar_progresso=True,
    )
    print()
    print(formatar_tabela_ber(resultados_ber))
    pausar()

    # Etapa 4: mostra quantos bits úteis cada cenário envia por símbolo e a taxa de Nyquist em 1 kHz
    print("\n==================== 4. EFICIÊNCIA ESPECTRAL ====================")
    print(formatar_tabela_eficiencia(1000.0))
    pausar()

    # Etapa 5: salva a tabela CSV, os 4 gráficos PNG e o log completo na pasta resultados/
    print("\n==================== 5. ARQUIVOS GERADOS ====================")
    pasta = Path("resultados")
    caminho_csv = pasta / "ber_resultados.csv"
    caminho_log = pasta / "log_execucao.txt"

    salvar_csv(resultados_ber, caminho_csv)
    gerar_graficos(resultados_ber, lista_snr_db, pasta)

    parametros = {
        "mensagem": mensagem,
        "snr_minima_db": SNR_MINIMA_DB,
        "snr_maxima_db": SNR_MAXIMA_DB,
        "passo_snr_db": PASSO_SNR_DB,
        "bits_por_ponto": BITS_POR_PONTO,
        "n_bits_efetivo": len(bits_simulacao),
        "semente": SEMENTE,
    }
    montar_e_salvar_log(
        parametros,
        detalhes_pipeline,
        resultados_demo,
        resultados_ber,
        caminho_log,
    )

    arquivos_gerados = [
        caminho_csv,
        pasta / "ber_todos.png",
        pasta / "ber_modulacoes.png",
        pasta / "ber_codificacao.png",
        pasta / "eficiencia_espectral.png",
        caminho_log,
    ]
    for caminho_arquivo in arquivos_gerados:
        print(f"  - {caminho_arquivo}")


if __name__ == "__main__":
    main()
