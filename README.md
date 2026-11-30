# Simulação de Sistema de Transmissão Digital

- **Disciplina:** Redes de Computadores — UNISINOS (2026/02)
- **Professor:** Cristiano Bonato Both
- **Aluno:** Gustavo Mezomo

**Vídeo da demonstração:** https://youtu.be/yTe9obK1R8c

---

## 1. Objetivo

O objetivo deste trabalho é simular, em Python, um sistema completo de transmissão digital: uma mensagem em texto (ASCII) é convertida em bits, enviada por um canal com ruído (AWGN) e recuperada no receptor.

Para analisar o efeito do ruído, o programa mede a taxa de erro de bits (**BER**) em diferentes níveis de **SNR** (relação sinal-ruído) e compara quatro cenários, combinando duas codificações de canal (**sem codificação** e **Manchester**) com duas modulações (**BPSK** e **QPSK**). Com isso, é possível comparar quanto cada cenário erra e quão eficiente ele é na transmissão.

---

## 2. Arquitetura do Pipeline

```text
Texto ASCII → bits → codificação de canal → modulação → canal AWGN → demodulação → decodificação → bits → texto
```

### Cenários simulados

| ID | Codificação de canal | Modulação |
|---|---|---|
| `NRZ-BPSK` | Sem codificação (NRZ) | BPSK |
| `NRZ-QPSK` | Sem codificação (NRZ) | QPSK (Gray) |
| `MAN-BPSK` | Manchester (IEEE 802.3) | BPSK |
| `MAN-QPSK` | Manchester (IEEE 802.3) | QPSK (Gray) |

---

## 3. Explicação de cada etapa

### 3.1 Geração de dados (`src/fonte.py`)

**Texto → bits:** cada letra da mensagem é convertida para o seu código na tabela ASCII, e esse número é escrito em 8 bits. Por exemplo, a letra `'A'` tem código 65, que em binário é `01000001`. A mensagem `"Redes de Computadores - UNISINOS 2026"` tem 37 caracteres, então vira 296 bits.

**Repetição da mensagem:** para medir a BER, é preciso contar erros. Nas SNRs mais altas, os erros ficam muito raros (cerca de 1 a cada 30 mil bits a 9 dB), e com só 296 bits quase nunca apareceria um erro. Por isso, na simulação de BER a mensagem é repetida até passar de 200 mil bits. Como o ruído é sorteado de forma independente para cada bit, cada repetição funciona como uma nova tentativa.

**Bits → texto:** no receptor, os bits são agrupados de 8 em 8 e convertidos de volta em letras. Se o ruído transformar um byte em um caractere que não aparece na tela, ele é mostrado como `?`.

### 3.2 Codificação de canal (`src/codificacao.py`)

Foi usada a **codificação Manchester**, na convenção do slide da aula 13 (padrão IEEE 802.3). Cada bit vira um par de bits com uma transição no meio:

| Bit de informação | Par Manchester transmitido | Transição |
|---|---|---|
| `1` | `0 1` | Subida (baixo → alto) |
| `0` | `1 0` | Descida (alto → baixo) |

Exemplo: os bits `1 0 1` viram `01 10 01`. Como cada bit vira 2, a quantidade de bits transmitidos **dobra** (taxa de código = 1/2).

**Por que usar Manchester:** como todo bit tem uma transição no meio, o receptor consegue manter o sincronismo (saber onde começa e termina cada bit), o sinal não tem componente DC e alguns erros podem ser detectados.

**Decodificação:** os bits recebidos são lidos em pares, com `01` → `1` e `10` → `0`. Se chegar `00` ou `11`, o par é inválido, o que indica um erro no canal. O Manchester **detecta** o erro, mas não sabe corrigir. Então o par é contado como inválido e o decodificador escolhe o **segundo bit do par**, que nessa convenção é sempre igual ao bit original.

**Sem codificação (NRZ):** nos cenários NRZ, os bits passam direto, sem nenhuma alteração. Eles servem de referência para comparar com o Manchester.

### 3.3 Modulação e demodulação (`src/modulacao.py`)

A modulação transforma os bits em **símbolos**, que são os sinais enviados pelo canal. No programa, cada símbolo é um ponto num plano com dois eixos: **I** (horizontal) e **Q** (vertical). Esse desenho é o diagrama de constelação visto na aula 13.

**BPSK: 1 bit por símbolo**

Usa só o eixo I. O bit `1` vira o ponto **+1** e o bit `0` vira o ponto **−1**.

```
   bit 0          bit 1
    ●──────┼──────●        eixo I
   −1      0     +1
```

**QPSK: 2 bits por símbolo**

Os bits são agrupados de 2 em 2. O primeiro bit define o lado no eixo I (esquerda ou direita), e o segundo define o lado no eixo Q (embaixo ou em cima). Isso dá 4 pontos possíveis:

```
             Q
     01  ●   │   ●  11
   ──────────┼──────────  I
     00  ●   │   ●  10
```

| Bits | Ponto (I, Q) |
|---|---|
| `00` | (−0,71, −0,71) |
| `01` | (−0,71, +0,71) |
| `10` | (+0,71, −0,71) |
| `11` | (+0,71, +0,71) |

O valor 0,71 (= 1/√2) faz todos os pontos ficarem à mesma distância do centro que no BPSK, ou seja, com a mesma energia, para a comparação ser justa. Pontos vizinhos diferem em só 1 bit (mapeamento Gray), então quando o ruído empurra um símbolo para o ponto do lado, só 1 bit sai errado. Se o total de bits for ímpar, um `0` extra é adicionado no fim e removido depois da demodulação.

**Demodulação**

O receptor olha **de que lado do zero** o símbolo chegou:
- **BPSK:** se o eixo I for positivo, o bit é `1`. Se for negativo, é `0`.
- **QPSK:** o sinal do eixo I dá o primeiro bit, e o sinal do eixo Q dá o segundo.

Um erro acontece quando o ruído empurra o símbolo para o outro lado do zero.

**Por que o QPSK é mais eficiente:** ele manda 2 bits em cada símbolo, enquanto o BPSK manda 1. No mesmo tempo, o QPSK transmite o dobro de informação.

### 3.4 Canal com ruído AWGN (`src/canal.py`)

**O que é o AWGN:** é o modelo de ruído mais usado (aula 13). Ele é um valor aleatório que se **soma** ao sinal enviado. Ruídos pequenos são comuns, e ruídos grandes são raros (distribuição gaussiana). No programa, cada símbolo recebe um ruído sorteado no eixo I e outro no eixo Q, então o ponto chega um pouco deslocado da posição original.

```
símbolo enviado:    (+0,71, −0,71)
+ ruído sorteado:   (+0,10, +0,13)
= símbolo recebido: (+0,81, −0,58)
```

**Como a SNR controla o ruído:** a SNR (relação sinal-ruído) diz quanto o sinal é mais forte que o ruído. Ela é medida em dB, como na aula 12:

```
SNR (dB) = 10 · log(S / N)
```

- **0 dB:** sinal e ruído com a mesma força. Muitos erros.
- **10 dB:** sinal 10 vezes mais forte que o ruído. Poucos erros.

O programa faz o caminho inverso: recebe a SNR em dB, converte para o valor normal (`10^(SNR/10)`) e calcula o tamanho do ruído. **Quanto maior a SNR, menor o ruído sorteado.**

**Qual SNR é usada (Eb/N0):** nos gráficos, a SNR é medida **por bit** (Eb/N0, a energia de cada bit comparada com o ruído). Isso é importante porque um símbolo QPSK carrega 2 bits, então a energia dele é dividida entre os dois. Medindo por bit, BPSK e QPSK são comparados de forma justa, com a mesma energia gasta em cada bit. É o padrão usado para comparar modulações.

**Resultados repetíveis:** o ruído é sorteado a partir de uma semente fixa (`SEMENTE = 42`). Então, toda vez que o programa roda, os resultados saem iguais.

### 3.5 Métricas (`src/metricas.py`)

**BER (taxa de erro de bits):** compara os bits da mensagem original com os bits que saíram no final do receptor, e conta quantos são diferentes.

```
BER = bits errados / total de bits
```

Exemplo: 31 erros em 200 096 bits dão BER ≈ 0,00015 (1,5 × 10⁻⁴). A comparação é sempre feita com os **bits da mensagem**, depois de decodificar o Manchester, e não com os bits que passaram pelo canal. Assim, todos os cenários são medidos da mesma forma.

**BER teórica:** é o valor que a teoria prevê para BPSK e QPSK com ruído AWGN. Ela aparece nos gráficos como a **linha tracejada** e serve para conferir se a simulação está correta. Se os pontos simulados caem em cima dela, o sistema está funcionando certo. A fórmula usada é a padrão da literatura: `BER = ½ · erfc(√(Eb/N0))`.

**Eficiência espectral:** quantos bits **da mensagem** são enviados em cada símbolo. Depende da modulação (quantos bits cabem no símbolo) e da codificação (o Manchester gasta 2 bits para cada bit da mensagem):

| Cenário | Bits por símbolo | Manchester | Eficiência |
|---|---|---|---|
| NRZ-BPSK | 1 | não | **1,0** |
| NRZ-QPSK | 2 | não | **2,0** |
| MAN-BPSK | 1 | sim (÷2) | **0,5** |
| MAN-QPSK | 2 | sim (÷2) | **1,0** |

---

## 4. Como instalar e executar

Requisitos: **Python 3.10+** e apenas `numpy` e `matplotlib`.

```bash
# 1. Instalar dependências
pip install -r requirements.txt

# 2. Executar a simulação completa (pipeline passo a passo, demonstração, varredura de SNR, gráficos e log)
python main.py
```

A execução de `python main.py` é exibida em **5 etapas**, pausando automaticamente entre cada uma (pressione **ENTER** no terminal para avançar):

1. **Pipeline passo a passo:** transmite os 2 primeiros caracteres (`"Re"`) no cenário `MAN-QPSK` em `SNR_PIPELINE_DB`, exibindo cada etapa intermediária (texto, bits ASCII, Manchester, símbolos QPSK transmitidos e recebidos com ruído, bits demodulados com erros marcados, decodificação e texto final).
2. **Demonstração com a mensagem:** envia a mensagem completa sem repetição em 3 níveis de SNR (`0`, `4` e `8` dB) nos 4 cenários para observar a degradação do texto.
3. **Simulação de BER:** varre a faixa de SNR configurada nos 4 cenários com pelo menos `BITS_POR_PONTO` bits por ponto e exibe a tabela de BER simulada × teórica.
4. **Eficiência espectral:** apresenta a tabela de bits de informação por símbolo e a taxa de Nyquist para $B = 1\text{ kHz}$.
5. **Arquivos gerados:** salva o CSV, os 4 gráficos PNG e o log completo em `resultados/`.

### Personalização dos parâmetros

Para alterar os parâmetros da simulação (faixa de SNR, quantidade de bits, semente, SNRs da demonstração ou SNR do pipeline passo a passo), edite as constantes no topo de `main.py`:

```python
SNR_MINIMA_DB = 0                 # menor Eb/N0 simulado (em dB)
SNR_MAXIMA_DB = 9                 # maior Eb/N0 simulado (em dB)
PASSO_SNR_DB = 1                  # intervalo entre os pontos de SNR (em dB)
BITS_POR_PONTO = 200000           # quantidade mínima de bits simulados por ponto de SNR
SEMENTE = 42                      # semente fixa para resultados reproduzíveis
SNRS_DEMONSTRACAO_DB = [0, 4, 8]  # SNRs usados na demonstração visual do texto
SNR_PIPELINE_DB = 3               # SNR (em dB) usada na etapa 1 (pipeline passo a passo)
```

---

## 5. Arquivos gerados em `resultados/`

- `resultados/log_execucao.txt`: registro completo da execução (data/hora, parâmetros, pipeline passo a passo em `MAN-QPSK` nos 2 primeiros caracteres, demonstração texto enviado × recebido em 0, 4 e 8 dB, tabela completa de BER e tabela de eficiência espectral).
- `resultados/ber_resultados.csv`: tabela estruturada com todas as combinações de cenário e SNR (`cenario,codificacao,modulacao,snr_db,n_bits,erros,ber_simulada,ber_teorica,pares_invalidos`).
- `resultados/ber_todos.png`: gráfico comparando os 4 cenários simulados com a curva teórica.
- `resultados/ber_modulacoes.png`: comparação direta entre BPSK e QPSK (sem codificação) e a curva teórica.
- `resultados/ber_codificacao.png`: comparação NRZ × Manchester separada para BPSK e QPSK, com a curva teórica.
- `resultados/eficiencia_espectral.png`: gráfico de barras comparando a eficiência espectral (bits de informação/símbolo) e a taxa de Nyquist ($B = 1\text{ kHz}$) dos 4 cenários.

---

## 6. Resultados e análise

### 6.1 Todos os cenários
![BER x SNR - Todos os cenários](resultados/ber_todos.png)

**O que mostra:** a BER dos 4 cenários de 0 a 9 dB, junto com a curva teórica (tracejada). O eixo vertical está em escala logarítmica: cada linha da grade representa 10 vezes menos erros.

**Conclusão:** as 4 curvas ficam em cima da curva teórica. Isso mostra que a **simulação está correta** e que **os 4 cenários erram na mesma proporção**. Por exemplo, a 4 dB a BER teórica é 1,25 × 10⁻², e os 4 cenários ficaram entre 1,22 e 1,26 × 10⁻². A diferença entre os cenários não está nos erros, e sim na velocidade (ver 6.4). As pequenas variações em 8 e 9 dB são normais: ali aparecem poucos erros (de 30 a 46 a 8 dB, e só de 4 a 7 a 9 dB), então a sorte do ruído pesa mais.

### 6.2 Comparação de modulações (BPSK × QPSK)
![BER x SNR - Comparação de modulações](resultados/ber_modulacoes.png)

**O que mostra:** só os cenários sem codificação, comparando BPSK com QPSK.

**Conclusão:** **as duas têm a mesma BER.** O QPSK funciona como dois BPSK ao mesmo tempo, um em cada eixo (I e Q), então cada bit enfrenta o mesmo ruído que enfrentaria no BPSK. A vantagem do QPSK é que ele manda **2 bits por símbolo**: transmite o dobro de informação com a mesma taxa de erro.

### 6.3 Impacto da codificação (NRZ × Manchester)
![BER x SNR - Impacto da codificação](resultados/ber_codificacao.png)

**O que mostra:** os cenários com e sem Manchester, com BPSK à esquerda e QPSK à direita.

**Conclusão:** **o Manchester não melhora a BER.** Ele detecta erros (pares `00` e `11`), mas não corrige. O bit decidido depende só do segundo bit do par, que erra com a mesma chance de um bit sem codificação. Por exemplo, a 4 dB, o MAN-BPSK detectou 4 860 pares inválidos. Os ganhos do Manchester são o sincronismo, a ausência de componente DC e a detecção de erros. O custo é gastar o dobro de bits.

### 6.4 Eficiência espectral
![Eficiência espectral por cenário (B = 1 kHz)](resultados/eficiencia_espectral.png)

**O que mostra:** quantos bits da mensagem cada cenário envia por símbolo (eixo da esquerda) e a velocidade correspondente numa banda de 1 kHz (eixo da direita), calculada por Nyquist: C = 2B × eficiência (aula 12).

**Conclusão:** **o NRZ-QPSK é o mais rápido (4 000 bps) e o MAN-BPSK o mais lento (1 000 bps)**: 4 vezes mais rápido, com a mesma BER. O QPSK dobra a velocidade e o Manchester corta pela metade, por isso o MAN-QPSK empata com o NRZ-BPSK (2 000 bps).

---

## 7. Conclusão

- **A simulação confere com a teoria:** todas as curvas caem em cima da BER teórica.
- **Modulação:** o QPSK é a melhor escolha. Tem a mesma taxa de erro do BPSK, com o dobro da velocidade.
- **Codificação:** o Manchester troca metade da velocidade por sincronismo e detecção de erros, mas não reduz os erros.
- **Para reduzir a BER sem aumentar a SNR**, seria preciso um código **corretor** de erros, como o Hamming (aula 10), que ficou fora do escopo. É isso que permite chegar mais perto do limite de Shannon (aula 12).

**Em resumo:** os 4 cenários erram na mesma proporção. A diferença está na eficiência: o QPSK dobra a velocidade sem perder qualidade, e o Manchester troca metade da velocidade por sincronismo e detecção de erros. Para corrigir erros de verdade, seria preciso um código corretor, como o Hamming.

---

## 8. Limitações

- **Decisão simples no receptor:** o receptor decide cada bit só pelo lado do zero em que o símbolo caiu. Ele não leva em conta se o símbolo chegou perto ou longe do limite.
- **Só ruído AWGN:** o canal simula apenas ruído aleatório. Não simula outros problemas de canais reais, como rajadas de ruído, interferência entre símbolos ou perda de sinal.
- **Sem a onda real:** cada símbolo é representado por um ponto no plano I/Q, sem gerar a onda senoidal (portadora). Isso simplifica a simulação e não muda o resultado de BER.
