# Modulação e demodulação digital: transforma bits em símbolos complexos (BPSK e QPSK) e vice-versa.

import math
import numpy as np


# Informa quantos bits cabem em cada símbolo da modulação (BPSK = 1, QPSK = 2).
# Exemplo: "QPSK" retorna 2
def bits_por_simbolo(esquema):
    esquema_normalizado = esquema.upper()
    if esquema_normalizado == "BPSK":
        return 1
    if esquema_normalizado == "QPSK":
        return 2
    raise ValueError(f"Esquema de modulacao nao suportado: '{esquema}'. Use 'BPSK' ou 'QPSK'.")


# Transforma bits em símbolos complexos (parte real = eixo I, parte imaginária = eixo Q) com energia média 1.
# Exemplo: [0, 1] em "BPSK" vira [-1+0j, +1+0j]
def modular(bits, esquema):
    esquema_normalizado = esquema.upper()

    # BPSK envia 1 bit por símbolo usando apenas o eixo real: 0 vira -1 e 1 vira +1
    if esquema_normalizado == "BPSK":
        lista_simbolos = []

        for bit in bits:
            if bit == 1:
                lista_simbolos.append(complex(1.0, 0.0))
            else:
                lista_simbolos.append(complex(-1.0, 0.0))

        return np.array(lista_simbolos, dtype=np.complex128)

    # QPSK envia 2 bits por símbolo usando os dois eixos (I e Q), com mapeamento Gray
    if esquema_normalizado == "QPSK":
        bits_entrada = np.array(bits, dtype=np.uint8)

        # Se sobrar 1 bit sem par no final, adiciona um 0 temporário (removido na demodulação)
        if len(bits_entrada) % 2 != 0:
            bits_entrada = np.append(bits_entrada, np.uint8(0))

        # Divide por raiz de 2 para que a distância do símbolo até a origem seja 1 (energia unitária)
        fator_normalizacao = math.sqrt(2.0)
        lista_simbolos = []

        # Pega os bits de 2 em 2: o primeiro define o sinal no eixo I e o segundo no eixo Q
        for indice in range(0, len(bits_entrada), 2):
            bit_eixo_i = int(bits_entrada[indice])
            bit_eixo_q = int(bits_entrada[indice + 1])

            amplitude_i = (2 * bit_eixo_i - 1) / fator_normalizacao
            amplitude_q = (2 * bit_eixo_q - 1) / fator_normalizacao
            lista_simbolos.append(complex(amplitude_i, amplitude_q))

        return np.array(lista_simbolos, dtype=np.complex128)

    raise ValueError(f"Esquema de modulacao nao suportado: '{esquema}'. Use 'BPSK' ou 'QPSK'.")


# Recupera os bits a partir dos símbolos recebidos olhando apenas o sinal (positivo vira 1, negativo vira 0).
# Exemplo: [-0.8+0.1j, 1.2-0.2j] em "BPSK" vira [0, 1]
def demodular(simbolos, esquema, n_bits):
    esquema_normalizado = esquema.upper()

    # No BPSK só importa a parte real: maior que 0 decide bit 1, caso contrário bit 0
    if esquema_normalizado == "BPSK":
        lista_bits = []

        for simbolo in simbolos:
            if simbolo.real > 0:
                lista_bits.append(1)
            else:
                lista_bits.append(0)

        bits_decididos = np.array(lista_bits[:n_bits], dtype=np.uint8)
        return bits_decididos

    # No QPSK decidimos dois bits por símbolo: parte real dá o 1º bit e parte imaginária dá o 2º
    if esquema_normalizado == "QPSK":
        lista_bits = []

        for simbolo in simbolos:
            if simbolo.real > 0:
                bit_eixo_i = 1
            else:
                bit_eixo_i = 0

            if simbolo.imag > 0:
                bit_eixo_q = 1
            else:
                bit_eixo_q = 0

            lista_bits.append(bit_eixo_i)
            lista_bits.append(bit_eixo_q)

        # Corta no tamanho n_bits para descartar o bit 0 extra caso tenha sido adicionado no QPSK
        bits_decididos = np.array(lista_bits[:n_bits], dtype=np.uint8)
        return bits_decididos

    raise ValueError(f"Esquema de modulacao nao suportado: '{esquema}'. Use 'BPSK' ou 'QPSK'.")
