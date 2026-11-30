## ⛴ Modelagem do Tempo de Espera dos Navios no Porto de Santos

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![CEETEPS](https://img.shields.io/badge/CEETEPS-Bolsa%20de%20Inicia%C3%A7%C3%A3o%20Cient%C3%ADfica-red.svg)](https://www.cps.sp.gov.br/)
[![Institution](https://img.shields.io/badge/Fatec-Rubens%20Lara-003366.svg)](https://fatecbs.edu.br/)
[![Status](https://img.shields.io/badge/Status-Em%20Desenvolvimento-blue.svg)](#-cronograma-e-status-de-execução-20262027)

> **Projeto de Iniciação Científica e Tecnológica (PIBICT — Bolsa CEETEPS)**  
> **Curso:** Ciência de Dados - Fatec Baixada Santista Rubens Lara - CEETEPS  
> **Pesquisadora:** Giulia Dias Granado de Marques  
> **Orientador:** Prof. Dr. João Paulo Ferreira de Mello  

*For the English version of the README ->* [click here!](README_english.md)

## 📌 Sobre o Projeto

Este repositório reúne os códigos, dados históricos e documentações do projeto de pesquisa voltado à **Modelagem do Tempo de Espera dos Navios para Atracação no Porto de Santos**.

O Porto de Santos é o maior complexo portuário da América Latina e enfrenta gargalos operacionais no fluxo de atracação que geram custos significativos (*demurrage* e perda de eficiência). A pesquisa combina **Cadeias de Markov** e **Teoria de Filas** aplicadas aos registros individuais de atracação disponibilizados publicamente pela **ANTAQ** (Agência Nacional de Transportes Aquaviários) para estimar probabilidades de transição entre estados de congestionamento e prever o tempo médio de espera no curto prazo (1 a 3 semanas).

*Nota: O projeto foi contemplado com bolsa de Iniciação Científica pelo **CEETEPS (Centro Paula Souza)** e segue o plano de trabalho detalhado elaborado para a pesquisa.*

## 🎯 Objetivos

### Objetivo Geral
Modelar e simular o tempo de espera dos navios para atracação no Porto de Santos utilizando Cadeias de Markov e Teoria de Filas, desenvolvendo uma ferramenta probabilística de apoio à decisão para a Autoridade Portuária e operadores logísticos anteciparem cenários de congestionamento e otimizarem a alocação de berços.

### Objetivos Específicos
- **Revisão Bibliográfica:** Mapeamento de literatura em logística portuária, processos estocásticos, Cadeias de Markov e Teoria de Filas.
- **Tratamento e Categorização de Dados:** Coleta e limpeza dos dados históricos da ANTAQ, categorizando os tempos médios semanais de espera em estados operacionais discretos (`s0` a `s4`).
- **Construção da Matriz de Transição:** Estimação das probabilidades de transição ($p_{ij}$) e verificação da propriedade de Markov, com posterior divisão de 80% do conjunto de dados para treinamento.
- **Simulação Computacional:** Implementação em Python para cálculo do Estado Estável (*Steady State*) e geração de matrizes de progressão temporal.
- **Validação e Sensibilidade:** Avaliação do modelo em 20% dos dados (teste) utilizando o Erro Médio Absoluto Percentual (**MAPE**) e análise de sensibilidade sob variações de demanda, capacidade e presença de outliers.

## 🛠 Metodologia e Pipeline de Dados

```mermaid
graph TD
    A[Coleta de Dados da ANTAQ] --> B[Tratamento & Agrupamento em Estados s0–s4]
    B --> C[Divisão dos Dados: 80% Treino / 20% Teste]
    C --> D[Construção da Matriz de Transição P & Teste de Markov]
    D --> E[Simulação Computacional em Python]
    E --> F[Cálculo do Estado Estável & Matriz de Progressão]
    F --> G[Validação via MAPE & Análise de Sensibilidade]
```

### Stack Tecnológico
- **Linguagem:** Python 3.10+
- **Manipulação e Análise de Dados:** `pandas`, `numpy`
- **Visualização Gráfica:** `matplotlib`, `seaborn`
- **Modelagem & Simulação:** Scripts customizados em Python

---

## 📊 Recorte dos Dados e Resultados Preliminares

As decisões metodológicas detalhadas estão documentadas em [docs/Markov - Notas.pdf](docs/Markov%20-%20Notas.pdf).

### Recorte Amostral (ANTAQ)
- **Amostra:** **4.762 atracações** em aproximadamente **35 terminais públicos** do Porto de Santos (terminais privados foram separados pela diferença de gestão e comportamento operacional).
- **Período:** **Janeiro/2024 a Dezembro/2025** (**105 semanas contínuas** e sem lacunas), reindexadas pela **data de chegada** do navio (em vez da data de saída/desatracação adotada originalmente no painel da ANTAQ).

### Análise de Outliers (Distribuição Assimétrica)
- Por se tratar de uma distribuição fortemente assimétrica à direita, aplicou-se a **regra de Tukey ajustada pelo *medcouple*** (Hubert & Vandervieren, 2008), obtendo $MC = 0{,}4969$, fator $k \approx 6{,}66$ e limite superior de **53,2 dias**.
- Foram identificados **3 outliers** (`95,3`, `56,2` e `56,1` dias de espera), mantidos na base atual para posterior análise de sensibilidade (com e sem outliers).
- **Concentração por carga na cauda longa:** navios de **açúcar** correspondem a **14%** da amostra total, mas representam **39%** dos registros acima do P90, **50%** acima do P95 e **69%** acima do P99.

### Estados Operacionais Definidos (`s0` a `s4`)
Os estados foram definidos a partir dos quantis das médias semanais de tempo de espera (variando de `1,97` a `11,10` dias), com faixa aberta em `s4`:

| Estado | Faixa de Espera Média Semanal ($t$) | Critério (Quantis) | Semanas | Significado Operacional |
| :---: | :---: | :---: | :---: | :--- |
| **`s0`** | $t < 3{,}8$ dias | $< Q_1$ | 25 | Operação fluida — espera baixa |
| **`s1`** | $3{,}8 \le t < 4{,}5$ dias | $Q_1$ a Mediana | 31 | Congestionamento leve — operação normal |
| **`s2`** | $4{,}5 \le t < 5{,}5$ dias | Mediana a $Q_3$ | 24 | Congestionamento moderado |
| **`s3`** | $5{,}5 \le t < 7{,}0$ dias | $Q_3$ a $P_{90}$ | 15 | Congestionamento elevado |
| **`s4`** | $t \ge 7{,}0$ dias | $\ge P_{90}$ (cauda superior) | 10 | Congestionamento severo / eventos atípicos |

### Matriz de Transição $P$ e Teste da Propriedade de Markov (1ª Ordem)
A partir das **104 transições semanais consecutivas**, foi construída a matriz estocástica 5×5 disponível em [03_matriz_probabilidade_P.csv](data/dados_filtrados/03_matriz_probabilidade_P.csv):

| Estado atual \ Próximo | `s0` | `s1` | `s2` | `s3` | `s4` |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **`s0`** | 0,3750 | 0,4167 | 0,1667 | 0,0417 | 0,0000 |
| **`s1`** | 0,2581 | 0,2581 | 0,2581 | 0,1935 | 0,0323 |
| **`s2`** | 0,2500 | 0,3333 | 0,1250 | 0,2083 | 0,0833 |
| **`s3`** | 0,0667 | 0,2667 | 0,4667 | 0,0667 | 0,1333 |
| **`s4`** | 0,0000 | 0,1000 | 0,2000 | 0,2000 | 0,5000 |

Para verificar se o estado anterior ($t-1$) influencia o próximo estado ($t+1$) além do estado atual ($t$), foi aplicado um **teste qui-quadrado por permutação** com **10.000 embaralhamentos** (`testandoPropiedadesM.py`):
- **Resultado:** $T_{\text{obs}} = 81{,}15$ e **$p = 0{,}094$** (estável entre `0,092` e `0,099` em diferentes sementes).
- **Interpretação:** Como $p > 0{,}05$, não há evidência estatística contra a hipótese de cadeia de Markov de 1ª ordem nos dados agregados. O próximo passo é repetir a análise segmentada por **tipo de carga**.

---

## 📂 Estrutura do Repositório

```text
.
├── data/
│   ├── dados_brutos/        # Base bruta extraída da ANTAQ
│   ├── dados_filtrados/     # Dados tratados, resumos semanais, estados e matriz P
│   └── Documentação_estatisticoAquaviario.pdf
├── docs/                    # Projeto PIBICT (Markov - PIBICT.pdf) e notas metodológicas (Markov - Notas.pdf)
├── script python/
│   ├── 01_agrupar_semanal.py
│   ├── 02_categorizar_estados.py
│   ├── 03_calcular_matriz_transicao.py
│   └── testando matriz/     # Teste de permutação da propriedade de Markov (testandoPropiedadesM.py)
├── trash/                   # Versões anteriores (dataset_v1) e rascunhos de anotações
├── LICENSE                  # Licença de código aberto (MIT)
├── README.md                # Documentação principal do projeto (Português)
└── README_english.md        # Documentação em inglês do projeto (English)
```

---

## 🚀 Como Executar o Projeto

### Pré-requisitos
Ter o **Python 3.10+** e o **Git** instalados na sua máquina.

### Passo a Passo

1. **Clonar o repositório:**
   ```bash
   git clone https://github.com/giuliagranado/Markov-chains.git
   cd Markov-chains
   ```

2. **Criar e ativar um ambiente virtual:**
   ```bash
   # Linux/macOS
   python3 -m venv venv
   source venv/bin/activate

   # Windows
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Instalar as dependências:**
   ```bash
   pip install numpy pandas matplotlib seaborn
   ```

4. **Executar o pipeline de scripts em `script python/`:**
   Os scripts `01` a `03` leem e geram os arquivos CSV no diretório atual de execução (os arquivos de entrada/saída de referência estão em `data/dados_filtrados/`):
   1. `script python/01_agrupar_semanal.py` — agrupa `00_Dados_Modelados.csv` em semanas de 7 dias a partir de `01/01/2024` e calcula a média semanal de espera.
   2. `script python/02_categorizar_estados.py` — classifica as médias semanais nos 5 estados operacionais (`s0` a `s4`).
   3. `script python/03_calcular_matriz_transicao.py` — gera a matriz de frequência absoluta, a matriz de probabilidades $P$ e a tabela de transições.
   4. `script python/testando matriz/testandoPropiedadesM.py` — executa o teste de permutação (10.000 embaralhamentos) sobre `permutacao.CSV` para avaliar a propriedade de Markov de 1ª ordem.

---

## 📅 Cronograma e Status de Execução (2026/2027)

O cronograma de execução da bolsa de Iniciação Científica do CEETEPS abrange o período de **Setembro/2026 a Agosto/2027**:

| Período | Atividade Prevista | Status |
| :--- | :--- | :---: |
| **Set - Out/2026** | Revisão bibliográfica sobre logística portuária e estudo teórico (Markov/Filas) | [x] Concluído |
| **Nov - Dez/2026** | Definição dos estados do sistema e coleta/tratamento dos dados (ANTAQ) | [/] Em Andamento |
| **Jan - Fev/2027** | Estimação de parâmetros e construção da matriz de transição ($P$) | [/] Em Andamento |
| **Mar - Abr/2027** | Implementação computacional em Python, simulações e geração de gráficos | [ ] A Iniciar |
| **Mai - Jun/2027** | Validação do modelo com conjunto de teste (20% via MAPE) e análise de sensibilidade | [ ] A Iniciar |
| **Jul - Ago/2027** | Escrita final do relatório e submissão do artigo no 41º Congresso ANPET (2027) | [ ] A Iniciar |

### Checklist do Repositório
- [x] Elaboração da proposta de pesquisa e concessão da bolsa CEETEPS.
- [x] Estruturação do repositório no GitHub.
- [x] Revisão bibliográfica e organização da base de dados da ANTAQ (terminais públicos, 2024–2025) na pasta `data/`.
- [x] Análise exploratória, análise de outliers (*Tukey ajustado pelo medcouple*) e definição dos estados operacionais (`s0`–`s4`).
- [x] Implementação da matriz de probabilidade $P$ e do teste de permutação da propriedade de Markov em Python (`script python/`).
- [ ] Análise segmentada por perfil de carga e teste de sensibilidade com/sem outliers.
- [ ] Divisão treino/teste (80/20), cálculo do vetor de estado estacionário, simulações e validação via erro MAPE.
- [ ] Redação do relatório final e do artigo para o 41º Congresso ANPET (2027).

## 📖 Referências Fundamentais
1. **ANTAQ.** *Estatístico Aquaviário*. Agência Nacional de Transportes Aquaviários, 2024. Disponível em: <https://www.gov.br/antaq/>.
2. **AUTORIDADE PORTUÁRIA DE SANTOS.** *Facts & Figures 2025*. Santos: Porto de Santos, 2025.
3. **AZEVEDO, K. C. F. et al.** *Tempo de atracação dos navios no Porto de Santos: uma aplicação de Regressão Quantílica*. UFF, 2024.
4. **FERREIRA, W. C.** *Estudo básico das Cadeias de Markov e aplicações de matrizes em probabilidade*. UEPB, 2025.
5. **HUBERT, M.; VANDERVIEREN, E.** *An adjusted boxplot for skewed distributions*. Computational Statistics & Data Analysis, v. 52, n. 12, p. 5186–5201, 2008.
6. **PRUYN, J. F. J.; KANA, A. A.; GROENEVELD, W. M.** *Analysis of port waiting time due to congestion by applying Markov chain analysis*. In: *Maritime Supply Chains*. Elsevier, 2020, p. 69–94.
7. **RODRIGUES, P. E.** *Uma Breve Introdução à Teoria das Filas*. Goiânia: IFG, 2020.
8. **ROSS, S. M.** *Introduction to Probability Models*. 12. ed. San Diego: Academic Press, 2019.
