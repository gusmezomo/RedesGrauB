# Codificação de canal: Manchester (troca cada bit por um par com transição) e NRZ (sem codificação).

import numpy as np


# Codifica os bits em Manchester (padrão IEEE 802.3): bit 1 vira [0, 1] (subida) e bit 0 vira [1, 0] (descida).
# Exemplo: [1, 0, 1] vira [0, 1, 1, 0, 0, 1] (sempre o dobro de bits)
def manchester_codificar(bits):
    bits_codificados = []

    # Cada bit gera uma transição no meio, o que ajuda o receptor a manter o relógio sincronizado
    for bit in bits:
        if bit == 1:
            bits_codificados.append(0)
            bits_codificados.append(1)
        else:
            bits_codificados.append(1)
            bits_codificados.append(0)

    return np.array(bits_codificados, dtype=np.uint8)


# Decodifica pares Manchester de volta para bits originais e conta quantos pares vieram com erro.
# Exemplo: [0, 1, 1, 0, 1, 1] vira ([1, 0, 1], 1 par inválido)
def manchester_decodificar(bits_canal):
    quantidade_bits_canal = len(bits_canal)
    if quantidade_bits_canal % 2 != 0:
        raise ValueError("A sequencia Manchester precisa ter quantidade par de bits.")

    bits_decodificados = []
    pares_invalidos = 0

    # Lê os bits de 2 em 2, porque no Manchester cada bit original virou um par
    for indice in range(0, quantidade_bits_canal, 2):
        primeiro_bit = int(bits_canal[indice])
        segundo_bit = int(bits_canal[indice + 1])

        if primeiro_bit == 0 and segundo_bit == 1:
            bits_decodificados.append(1)
        elif primeiro_bit == 1 and segundo_bit == 0:
            bits_decodificados.append(0)
        else:
            # Se o par for 00 ou 11, houve erro no canal (esse par não existe no Manchester);
            # decidimos pelo segundo bit, pois nessa convenção ele é sempre igual ao bit original
            pares_invalidos = pares_invalidos + 1
            bits_decodificados.append(segundo_bit)

    return np.array(bits_decodificados, dtype=np.uint8), pares_invalidos


# Mantém os bits exatamente como entraram, representando o caso NRZ (sem codificação).
# Exemplo: [1, 0, 1] vira [1, 0, 1]
def nrz_codificar(bits):
    return np.array(bits, dtype=np.uint8)


# Mantém os bits sem decodificação (NRZ) e retorna 0 pares inválidos para igualar o formato do Manchester.
# Exemplo: [1, 0, 1] vira ([1, 0, 1], 0)
def nrz_decodificar(bits_canal):
    return np.array(bits_canal, dtype=np.uint8), 0
