# Calcula as métricas da simulação: taxa de erro de bits (BER), eficiência espectral e taxa de Nyquist.

import math
import numpy as np
from src.modulacao import bits_por_simbolo


# Compara os bits enviados com os recebidos e retorna a BER (fração de erros) e o total de erros.
# Exemplo: [1, 0, 1, 0] vs [1, 1, 1, 0] retorna (0.25, 1)
def calcular_ber(bits_tx, bits_rx):
    if len(bits_tx) != len(bits_rx):
        raise ValueError("Os vetores de bits transmitidos e recebidos devem ter o mesmo tamanho.")

    total_bits = len(bits_tx)
    if total_bits == 0:
        raise ValueError("Nao e possivel calcular BER para sequencia vazia.")

    # Conta quantas posições ficaram diferentes entre os bits originais e os recuperados
    quantidade_erros = int(np.sum(bits_tx != bits_rx))
    ber = quantidade_erros / total_bits
    return ber, quantidade_erros


# Calcula a BER teórica esperada em canal AWGN para BPSK e QPSK Gray, usada como referência nos gráficos.
# Exemplo: ebn0_db=7.0 retorna cerca de 0.00077
def ber_teorica(ebn0_db):
    # Converte Eb/N0 de dB para valor linear e aplica a fórmula 0.5 * erfc(raiz(Eb/N0))
    ebn0_linear = 10 ** (ebn0_db / 10.0)
    raiz_ebn0 = math.sqrt(ebn0_linear)
    return 0.5 * math.erfc(raiz_ebn0)


# Retorna a fração de bits úteis por bit transmitido no canal (NRZ = 1.0, Manchester = 0.5).
# Exemplo: "Manchester" retorna 0.5 (pois cada bit útil gera 2 bits no canal)
def taxa_do_codigo(codificacao):
    codificacao_normalizada = codificacao.upper()
    if codificacao_normalizada == "NRZ":
        return 1.0
    if codificacao_normalizada == "MANCHESTER":
        return 0.5
    raise ValueError(f"Codificacao nao suportada: '{codificacao}'. Use 'NRZ' ou 'Manchester'.")


# Calcula quantos bits de informação (úteis) passam por símbolo combinando modulação e codificação.
# Exemplo: esquema="QPSK" (2 bits/símbolo) com "Manchester" (taxa 0.5) retorna 1.0
def eficiencia_espectral(esquema, codificacao):
    k = bits_por_simbolo(esquema)
    taxa_codigo = taxa_do_codigo(codificacao)
    return k * taxa_codigo


# Calcula a taxa máxima de informação pela fórmula de Nyquist (C = 2 * banda * eficiência) em bits/s.
# Exemplo: eficiencia=2.0 em largura_banda_hz=1000 retorna 4000.0 bps
def calcular_taxa_nyquist(eficiencia, largura_banda_hz):
    taxa_bits_por_segundo = 2.0 * largura_banda_hz * eficiencia
    return taxa_bits_por_segundo
