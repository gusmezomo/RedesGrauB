# Junta todas as etapas do sistema de transmissão e roda a simulação para todos os cenários e SNRs.

import numpy as np
from src.canal import awgn
from src.codificacao import (
    manchester_codificar,
    manchester_decodificar,
    nrz_codificar,
    nrz_decodificar,
)
from src.fonte import bits_para_texto, texto_para_bits
from src.metricas import ber_teorica, calcular_ber
from src.modulacao import bits_por_simbolo, demodular, modular


# As 4 combinações simuladas no trabalho: (nome, codificação, modulação)
CENARIOS = [
    ("NRZ-BPSK", "NRZ", "BPSK"),
    ("NRZ-QPSK", "NRZ", "QPSK"),
    ("MAN-BPSK", "Manchester", "BPSK"),
    ("MAN-QPSK", "Manchester", "QPSK"),
]


# Passa os bits por todo o sistema (codificar -> modular -> ruído -> demodular -> decodificar) e mede a BER.
def executar_pipeline(bits_info, codificacao, modulacao, ebn0_db, rng):
    codificacao_normalizada = codificacao.upper()

    # 1. Aplica a codificação de canal (Manchester dobra os bits; NRZ mantém igual)
    if codificacao_normalizada == "MANCHESTER":
        bits_codificados = manchester_codificar(bits_info)
    elif codificacao_normalizada == "NRZ":
        bits_codificados = nrz_codificar(bits_info)
    else:
        raise ValueError(f"Codificacao nao suportada: '{codificacao}'.")

    # 2. Converte os bits codificados em símbolos complexos (BPSK ou QPSK)
    simbolos_transmitidos = modular(bits_codificados, modulacao)

    # 3. Envia os símbolos pelo canal AWGN somando ruído conforme o Eb/N0 escolhido
    k = bits_por_simbolo(modulacao)
    simbolos_recebidos = awgn(simbolos_transmitidos, ebn0_db, k, rng)

    # 4. Demodula os símbolos ruidosos de volta para bits (decisão pelo sinal)
    quantidade_bits_canal = len(bits_codificados)
    bits_demodulados = demodular(simbolos_recebidos, modulacao, quantidade_bits_canal)

    # 5. Desfaz a codificação de canal e conta quantos pares inválidos o Manchester detectou
    if codificacao_normalizada == "MANCHESTER":
        bits_decodificados, pares_invalidos = manchester_decodificar(bits_demodulados)
    else:
        bits_decodificados, pares_invalidos = nrz_decodificar(bits_demodulados)

    # 6. Calcula a taxa de erro comparando sempre os bits originais com os decodificados
    ber, quantidade_erros = calcular_ber(bits_info, bits_decodificados)

    return {
        "ber": ber,
        "erros": quantidade_erros,
        "n_bits": len(bits_info),
        "pares_invalidos": pares_invalidos,
        "bits_rx": bits_decodificados,
    }


# Roda o pipeline completo para cada cenário em todos os valores de SNR da lista.
def varrer_snr(bits_info, lista_snr_db, semente, cenarios=None, mostrar_progresso=False):
    if cenarios is None:
        cenarios = CENARIOS

    # Cria o gerador aleatório com semente fixa para os resultados serem sempre iguais
    rng = np.random.default_rng(semente)
    resultados = []

    for id_cenario, codificacao, modulacao in cenarios:
        if mostrar_progresso:
            print(f"Simulando {id_cenario}...", end=" ", flush=True)

        # Testa o mesmo cenário em cada valor de SNR e guarda os resultados na tabela
        for snr_db in lista_snr_db:
            saida = executar_pipeline(bits_info, codificacao, modulacao, snr_db, rng)
            ber_ref = ber_teorica(snr_db)

            registro = {
                "cenario": id_cenario,
                "codificacao": codificacao,
                "modulacao": modulacao,
                "snr_db": snr_db,
                "n_bits": saida["n_bits"],
                "erros": saida["erros"],
                "ber_simulada": saida["ber"],
                "ber_teorica": ber_ref,
                "pares_invalidos": saida["pares_invalidos"],
            }
            resultados.append(registro)

        if mostrar_progresso:
            print("concluído", flush=True)

    return resultados


# Executa o pipeline completo (MAN-QPSK) em um texto curto e devolve os valores de cada etapa.
def executar_pipeline_passo_a_passo(texto, ebn0_db, semente):
    rng = np.random.default_rng(semente)

    # 1. Converte o texto ASCII em bits (8 bits por caractere)
    bits_originais = texto_para_bits(texto)

    # 2. Aplica a codificação Manchester (cada bit vira um par com transição)
    bits_codificados = manchester_codificar(bits_originais)

    # 3. Modula os bits em símbolos QPSK (2 bits por símbolo nos eixos I e Q)
    simbolos_transmitidos = modular(bits_codificados, "QPSK")

    # 4. Adiciona ruído AWGN aos símbolos conforme o Eb/N0 escolhido
    k = bits_por_simbolo("QPSK")
    simbolos_recebidos = awgn(simbolos_transmitidos, ebn0_db, k, rng)

    # 5. Demodula os símbolos ruidosos de volta para bits (decisão pelo sinal)
    bits_demodulados = demodular(simbolos_recebidos, "QPSK", len(bits_codificados))

    # 6. Decodifica o Manchester e conta quantos pares inválidos foram detectados
    bits_decodificados, pares_invalidos = manchester_decodificar(bits_demodulados)

    # 7. Converte os bits decodificados de volta para texto ASCII
    texto_recebido = bits_para_texto(bits_decodificados)

    return {
        "texto_original": texto,
        "snr_db": ebn0_db,
        "bits_originais": bits_originais,
        "bits_codificados": bits_codificados,
        "simbolos_transmitidos": simbolos_transmitidos,
        "simbolos_recebidos": simbolos_recebidos,
        "bits_demodulados": bits_demodulados,
        "bits_decodificados": bits_decodificados,
        "pares_invalidos": pares_invalidos,
        "texto_recebido": texto_recebido,
    }


# Envia a mensagem real uma única vez (sem repetir) em alguns níveis de SNR para ver o texto corromper.
def executar_demonstracao(mensagem, lista_snr_demo_db, semente):
    bits_mensagem = texto_para_bits(mensagem)
    rng = np.random.default_rng(semente)
    resultados_demo = []

    # Testa todos os 4 cenários nos valores de SNR escolhidos e converte os bits recebidos em texto
    for id_cenario, codificacao, modulacao in CENARIOS:
        for snr_db in lista_snr_demo_db:
            saida = executar_pipeline(bits_mensagem, codificacao, modulacao, snr_db, rng)
            texto_recebido = bits_para_texto(saida["bits_rx"])

            resultados_demo.append(
                {
                    "cenario": id_cenario,
                    "codificacao": codificacao,
                    "modulacao": modulacao,
                    "snr_db": snr_db,
                    "texto_enviado": mensagem,
                    "texto_recebido": texto_recebido,
                    "n_bits": saida["n_bits"],
                    "erros": saida["erros"],
                    "ber": saida["ber"],
                    "pares_invalidos": saida["pares_invalidos"],
                }
            )

    return resultados_demo
