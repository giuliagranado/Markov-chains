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
- **Amostra:** **4.782 registros (linhas de carga)** correspondentes a **4.277 atracações únicas (`ID Atracação`)** em **30 berços públicos** do Porto Organizado de Santos (`BRSSZ`; terminais privados foram separados pela diferença de gestão e comportamento operacional).
  - *Regra de unidade:* como `300` navios transportaram múltiplas cargas na mesma escala (`805` linhas, com tempo de espera idêntico em 100% das linhas do mesmo `ID Atracação`), a **espera semanal geral, a matriz de transição $P$ e a taxa de chegada** são calculadas sobre **atracações únicas (`4.277`)**. A contagem por **linhas de carga (`4.782`)** é usada apenas em análises descritivas por tipo de carga individual, devidamente sinalizada.
- **Período:** **01/01/2024 a 04/01/2026** (**105 semanas completas** de 7 dias e sem lacunas — Semana 105 completada com `01–04/01/2026`), reindexadas pela **data de chegada** do navio (em vez da data de saída/desatracação adotada originalmente no painel da ANTAQ).

### Análise de Outliers e Perfil do Açúcar (Distribuição Assimétrica)
- Por se tratar de uma distribuição fortemente assimétrica à direita, aplicou-se a **regra de Tukey ajustada pelo *medcouple*** (Hubert & Vandervieren, 2008):
  - **Por atracação única (`4.277`):** $MC = 0{,}4501$, fator $k \approx 5{,}79$, limite superior de **50,58 dias** → **4 outliers** (`95,28`, `56,23`, `56,12` e `51,87` dias). *(Na 1ª versão por linha, `4.782` registros: $MC = 0{,}4968$, $k \approx 6{,}66$, limite de `53,21` dias → 3 outliers).* Os outliers foram mantidos na base atual para posterior análise de sensibilidade (com e sem outliers).
- **Regra Açúcar × Resto e concentração na cauda longa:** toda atracação única com ao menos uma linha de **açúcar** compõe o grupo **Açúcar** (**662 atracações = 15,5%** do total, incluindo **14 atracações mistas** que levaram açúcar + outra carga); o grupo **Resto** reúne exclusivamente as **3.615 atracações (84,5%)** sem nenhuma linha de açúcar. Apesar de representar **15,5%** das atracações (`13,8%` das linhas), o açúcar corresponde a **40,2%** das atracações acima do P90, **52,8%** acima do P95 e **72,1%** acima do P99 (espera média individual de **9,63 dias** vs. **4,39 dias** no Resto).

### Estados Operacionais Definidos (`s0` a `s4`)
Os estados foram recalibrados a partir dos quantis das 105 médias semanais de espera por **atracação única** (variando de `2,16` a `11,45` dias; média `5,17` dias; $Q_1 = 4{,}06$, Mediana $= 4{,}82$, $Q_3 = 5{,}76$, $P_{90} = 7{,}02$), com faixa aberta em `s4`:

| Estado | Faixa de Espera Média Semanal ($t$) | Critério (Quantis) | Semanas | Significado Operacional |
| :---: | :---: | :---: | :---: | :--- |
| **`s0`** | $t < 4{,}1$ dias | $< Q_1$ | 27 | Operação fluida — espera baixa |
| **`s1`** | $4{,}1 \le t < 4{,}8$ dias | $Q_1$ a Mediana | 25 | Congestionamento leve — operação normal |
| **`s2`** | $4{,}8 \le t < 5{,}8$ dias | Mediana a $Q_3$ | 28 | Congestionamento moderado |
| **`s3`** | $5{,}8 \le t < 7{,}0$ dias | $Q_3$ a $P_{90}$ | 13 | Congestionamento elevado |
| **`s4`** | $t \ge 7{,}0$ dias | $\ge P_{90}$ (cauda superior) | 12 | Congestionamento severo / eventos atípicos |

### Matriz de Transição $P$ e Teste da Propriedade de Markov (1ª Ordem)
A partir das **104 transições semanais consecutivas** sobre **atracações únicas**, foi construída a matriz estocástica 5×5 disponível em [matriz_P_unicas_limites_recalibrados.csv](data/dados_filtrados/v2_atracoes_unicas/atracoes_unicas/matriz_P_unicas_limites_recalibrados.csv) *(a comparação completa com a 1ª versão por linhas — onde navios multicarga de líquidos subestimavam a média semanal — está em [results/relatorio_atracoes_unicas.md](results/relatorio_atracoes_unicas.md))*:

| Estado atual \ Próximo | `s0` | `s1` | `s2` | `s3` | `s4` |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **`s0`** | 0,3077 | 0,3077 | 0,2692 | 0,0769 | 0,0385 |
| **`s1`** | 0,2800 | 0,2400 | 0,3200 | 0,1600 | 0,0000 |
| **`s2`** | 0,3571 | 0,2143 | 0,2143 | 0,1429 | 0,0714 |
| **`s3`** | 0,0769 | 0,3077 | 0,2308 | 0,1538 | 0,2308 |
| **`s4`** | 0,0000 | 0,0833 | 0,3333 | 0,0833 | 0,5000 |

Para verificar se o estado anterior ($t-1$) influencia o próximo estado ($t+1$) além do estado atual ($t$), foi aplicado o **teste qui-quadrado por permutação** com **10.000 embaralhamentos** (`scripts/v2_atracoes_unicas/02_matriz_geral_atracoes_unicas.py`):
- **Resultado (atracações únicas):** $T_{\text{obs}} = 72{,}13$ e **$p = 0{,}330$** (estável entre `0,330` e `0,336` nas sementes 1, 2, 3 e 42; vetor estacionário $\pi = [0{,}250;\; 0{,}240;\; 0{,}269;\; 0{,}125;\; 0{,}115]$). *(Na 1ª versão por linhas: $T_{\text{obs}} = 81{,}15$, $p = 0{,}094$).*
- **Interpretação:** Como $p > 0{,}05$, não há evidência estatística contra a hipótese de cadeia de Markov de 1ª ordem nos dados agregados. O estudo exploratório segmentado por **perfil de carga** (`Açúcar × Resto` e 4 grupos operacionais) e a verificação completa de propriedades (ergodicidade, ordem 0 vs. 1 vs. 2 e homogeneidade temporal) estão documentados em [results/relatorio_caminho_do_meio.md](results/relatorio_caminho_do_meio.md) e [results/propriedades_markov.md](results/propriedades_markov.md).

### Visualização Comparativa (Açúcar × Resto e Avaliação Preditiva)
![Análise comparativa Açúcar × Resto e avaliação preditiva cronológica](results/grafico_caminho_do_meio.png)

---

## 📂 Estrutura do Repositório

```text
.
├── data/
│   ├── dados_brutos/                      # Base bruta da ANTAQ e berços de jan/2026
│   └── dados_filtrados/
│       ├── v1_linhas/                     # 1ª rodada arquivada (por linha de carga, sem berço)
│       └── v2_atracoes_unicas/            # 2ª rodada oficial (105 semanas completas, com berço)
│           ├── atracoes_unicas/           # CSVs da matriz geral por atracações únicas (4.277)
│           └── analise_caminho_do_meio/   # CSVs da análise por grupos de carga e previsão
├── scripts/
│   ├── v1_linhas/                         # Scripts históricos da 1ª rodada (+ testando_matriz/)
│   └── v2_atracoes_unicas/                # Pipeline oficial atual (rodável da raiz)
│       ├── 01_completar_semana_105.py
│       ├── 02_matriz_geral_atracoes_unicas.py
│       ├── 03_analise_caminho_do_meio.py
│       └── 04_propriedades_markov.py
├── results/                               # Relatórios (.md) e gráficos (.png) gerados
├── docs/                                  # PIBICT, notas metodológicas e dicionário de dados da ANTAQ
├── .gitignore                             # Ignora cache (__pycache__), venv e arquivos temporários
├── requirements.txt                       # Dependências Python do projeto
├── LICENSE                                # Licença de código aberto (MIT)
├── README.md                              # Documentação principal do projeto (Português)
└── README_english.md                      # Documentação em inglês do projeto (English)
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
   pip install -r requirements.txt
   ```

4. **Executar o pipeline oficial em `scripts/v2_atracoes_unicas/` (a partir da raiz do repositório):**
   1. `python scripts/v2_atracoes_unicas/01_completar_semana_105.py` — garante a Semana 105 completa (`29/12/2025` a `04/01/2026`) em `data/dados_filtrados/v2_atracoes_unicas/00_Analise_Exploratoria_com_Berco.csv`.
   2. `python scripts/v2_atracoes_unicas/02_matriz_geral_atracoes_unicas.py` — gera a matriz geral $P$ por **atracações únicas (`4.277`)**, compara com a contagem por linha (`4.782`), recalcula *medcouple*/outliers e executa o teste de permutação da propriedade de Markov.
   3. `python scripts/v2_atracoes_unicas/03_analise_caminho_do_meio.py` — executa os 5 passos da análise por perfil de carga (`Açúcar × Resto` e 4 grupos operacionais), a avaliação preditiva cronológica e gera o gráfico em `results/grafico_caminho_do_meio.png`.
   4. `python scripts/v2_atracoes_unicas/04_propriedades_markov.py` — verifica ergodicidade, distribuição estacionária, tempos de retorno/primeira passagem, testes de ordem (0 vs. 1 vs. 2) e homogeneidade temporal (2024 vs. 2025 e safra vs. entressafra), salvando `results/propriedades_markov.md`.

   *(Os scripts históricos da 1ª rodada por linha estão arquivados em `scripts/v1_linhas/`, com dados em `data/dados_filtrados/v1_linhas/`.)*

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
- [x] Estruturação e padronização do repositório no GitHub (`data/`, `scripts/`, `results/`, `docs/`).
- [x] Revisão bibliográfica e organização da base de dados da ANTAQ (30 berços públicos, 105 semanas completas, 2024–2026).
- [x] Análise exploratória, deduplicação por `ID Atracação`, análise de outliers (*Tukey ajustado pelo medcouple*) e definição dos estados operacionais (`s0`–`s4`).
- [x] Implementação da matriz de probabilidade $P$, vetor estacionário ($\pi$), teste de permutação, testes de ordem (0 vs. 1 vs. 2) e homogeneidade temporal.
- [x] Análise segmentada por perfil de carga (`Açúcar × Resto` e 4 grupos operacionais) com avaliação preditiva cronológica.
- [ ] Análise de sensibilidade com/sem outliers e comparação média vs. mediana semanal.
- [ ] Validação final (quantis estimados apenas no treino, erro MAPE e baselines) e integração com Teoria de Filas por berço ($\lambda$, $\mu$, $\rho$).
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
