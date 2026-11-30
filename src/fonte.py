# Converte texto ASCII em bits (0 e 1) e faz o caminho inverso de volta para texto.

import math
import numpy as np


# Transforma um texto ASCII em uma lista de bits (8 bits por letra, começando pelo bit mais significativo, o da esquerda).
# Exemplo: "A" vira [0, 1, 0, 0, 0, 0, 0, 1]
def texto_para_bits(texto):
    lista_bits = []

    for caractere in texto:
        codigo_ascii = ord(caractere)

        # Recusa acentos ou símbolos fora da tabela ASCII padrão (códigos de 0 a 127)
        if codigo_ascii > 127:
            raise ValueError(
                f"Caractere fora da tabela ASCII (0-127): '{caractere}' "
                f"(codigo {codigo_ascii}). Use apenas caracteres ASCII."
            )

        # Transforma o número da letra em 8 dígitos binários (ex.: 65 vira "01000001")
        binario_oito_bits = format(codigo_ascii, "08b")

        for digito in binario_oito_bits:
            lista_bits.append(int(digito))

    return np.array(lista_bits, dtype=np.uint8)


# Junta os bits de 8 em 8 e reconstrói o texto ASCII original.
# Exemplo: [0, 1, 0, 0, 0, 0, 0, 1] vira "A"
def bits_para_texto(bits):
    caracteres = []
    quantidade_bytes = len(bits) // 8

    for indice_byte in range(quantidade_bytes):
        inicio = indice_byte * 8
        valor_byte = 0

        # Converte o grupo de 8 bits em um número inteiro (da esquerda para a direita)
        for deslocamento in range(8):
            bit_atual = int(bits[inicio + deslocamento])
            valor_byte = valor_byte * 2 + bit_atual

        # Troca códigos que não são letras/símbolos imprimíveis por '?' para não quebrar a tela
        if valor_byte < 32 or valor_byte > 126:
            caracteres.append("?")
        else:
            caracteres.append(chr(valor_byte))

    return "".join(caracteres)


# Repete os bits da mensagem várias vezes até atingir pelo menos n_bits_min bits.
# Exemplo: texto="A" (8 bits) com n_bits_min=20 retorna 24 bits (3 cópias de "A")
def gerar_bits_simulacao(texto, n_bits_min):
    bits_mensagem = texto_para_bits(texto)
    tamanho_mensagem = len(bits_mensagem)

    if tamanho_mensagem == 0:
        raise ValueError("A mensagem nao pode ser vazia.")

    # Uma mensagem curta tem poucos bits para medir taxas de erro baixas, por isso repetimos
    repeticoes = math.ceil(n_bits_min / tamanho_mensagem)
    if repeticoes < 1:
        repeticoes = 1

    # np.tile cola várias cópias seguidas da mensagem mantendo o tamanho múltiplo de 8
    bits_simulacao = np.tile(bits_mensagem, repeticoes)
    return bits_simulacao
