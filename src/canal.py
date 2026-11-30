# Simula o canal de transmissão adicionando ruído AWGN (ruído aleatório gaussiano somado ao sinal).

import numpy as np


# Soma ruído AWGN aos símbolos de acordo com a SNR desejada (Eb/N0 em dB, energia por bit sobre ruído).
# Exemplo: simbolos=[1+0j, -1+0j] com ebn0_db=10.0 retorna símbolos levemente deslocados pelo ruído
def awgn(simbolos, ebn0_db, k, rng):
    # Converte a SNR de dB para número normal, porque a fórmula do ruído usa o valor linear
    ebn0_linear = 10 ** (ebn0_db / 10.0)

    # Calcula a potência do ruído (N0) considerando energia de símbolo igual a 1 e k bits por símbolo
    densidade_ruido_n0 = 1.0 / (k * ebn0_linear)

    # Divide a potência do ruído igualmente entre os eixos real (I) e imaginário (Q)
    desvio_padrao = np.sqrt(densidade_ruido_n0 / 2.0)

    # Sorteia ruído gaussiano independente para cada eixo e soma aos símbolos enviados
    quantidade_simbolos = len(simbolos)
    ruido_eixo_i = rng.standard_normal(quantidade_simbolos)
    ruido_eixo_q = rng.standard_normal(quantidade_simbolos)
    ruido_complexo = desvio_padrao * (ruido_eixo_i + 1j * ruido_eixo_q)

    simbolos_recebidos = simbolos + ruido_complexo
    return simbolos_recebidos
