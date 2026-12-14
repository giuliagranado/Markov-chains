## ⛴ Modeling Ship Waiting Times at the Port of Santos

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![CEETEPS](https://img.shields.io/badge/CEETEPS-Scientific%20Initiation%20Grant-red.svg)](https://www.cps.sp.gov.br/)
[![Institution](https://img.shields.io/badge/Fatec-Rubens%20Lara-003366.svg)](https://fatecbs.edu.br/)
[![Status](https://img.shields.io/badge/Status-In%20Development-blue.svg)](#-timeline-and-execution-status-20262027)

> **Scientific and Technological Initiation Project (PIBICT — CEETEPS Grant)**  
> **Program:** B.Tech in Data Science — Faculdade de Tecnologia da Baixada Santista Rubens Lara (Fatec Baixada Santista) — CEETEPS  
> **Researcher:** Giulia Dias Granado de Marques  
> **Advisor:** Prof. Dr. João Paulo Ferreira de Mello  

*Para a versão em português do README ->* [clique aqui!](README.md)

## 📌 About the Project

This repository gathers the code, historical data, and documentation for the research project on **Modeling Ship Waiting Times for Berthing at the Port of Santos**.

The Port of Santos is the largest port complex in Latin America and faces operational bottlenecks in the berthing flow that generate significant costs (*demurrage* and loss of efficiency). The research combines **Markov Chains** and **Queueing Theory** applied to individual berthing records made publicly available by **ANTAQ** (Brazilian National Waterway Transportation Agency) to estimate transition probabilities between congestion states and forecast average short-term waiting time (1 to 3 weeks).

*Note: The project was awarded a Scientific Initiation grant by **CEETEPS (Centro Paula Souza)** and follows the detailed work plan drawn up for the research.*

## 🎯 Objectives

### General Objective
Model and simulate ship waiting times for berthing at the Port of Santos using Markov Chains and Queueing Theory, developing a probabilistic decision-support tool for the Port Authority and logistics operators to anticipate congestion scenarios and optimize berth allocation.

### Specific Objectives
- **Literature Review:** Mapping the literature on port logistics, stochastic processes, Markov Chains, and Queueing Theory.
- **Data Processing and Categorization:** Collection and cleaning of ANTAQ historical data, categorizing weekly average waiting times into discrete operational states (`s0` to `s4`).
- **Building the Transition Matrix:** Estimating transition probabilities ($p_{ij}$) and verifying the Markov property, with a subsequent 80% dataset split for training.
- **Computational Simulation:** Implementation in Python to compute the Steady State and generate time-progression matrices.
- **Validation and Sensitivity Analysis:** Evaluating the model on the remaining 20% of the data (test set) using the Mean Absolute Percentage Error (**MAPE**) and sensitivity analysis under variations in demand, capacity, and outliers.

## 🛠 Methodology and Data Pipeline

```mermaid
graph TD
    A[Data Collection from ANTAQ] --> B[Processing & Grouping into States s0–s4]
    B --> C[Data Split: 80% Training / 20% Testing]
    C --> D[Building Transition Matrix P & Markov Test]
    D --> E[Computational Simulation in Python]
    E --> F[Steady-State Calculation & Progression Matrix]
    F --> G[Validation via MAPE & Sensitivity Analysis]
```

### Tech Stack
- **Language:** Python 3.10+
- **Data Handling and Analysis:** `pandas`, `numpy`
- **Graphical Visualization:** `matplotlib`, `seaborn`
- **Modeling & Simulation:** Custom Python scripts

---

## 📊 Data Scope and Preliminary Results

Detailed methodological decisions are documented in [docs/Markov - Notas.pdf](docs/Markov%20-%20Notas.pdf).

### Sample Scope (ANTAQ)
- **Sample:** **4,782 records (cargo lines)** corresponding to **4,277 unique berthings (`ID Atracação`)** across **30 public berths** at the Organized Port of Santos (`BRSSZ`; private terminals were excluded due to differences in management and operational behavior).
  - *Counting-unit rule:* because `300` vessels carried multiple cargoes during the same call (`805` cargo lines, with identical waiting time across 100% of lines sharing an `ID Atracação`), **weekly general waiting time, transition matrix $P$, and arrival rates** are computed on **unique berthings (`4,277`)**. Counting by **cargo lines (`4,782`)** is reserved for descriptive per-cargo analyses and explicitly labeled.
- **Period:** **01/01/2024 to 04/01/2026** (**105 complete 7-day weeks** with no gaps — Week 105 completed with `01–04/01/2026`), reindexed by vessel **arrival date** (rather than the departure/unberthing date originally used in ANTAQ's dashboard).

### Outlier Analysis and Sugar Profile (Skewed Distribution)
- Because waiting times follow a strongly right-skewed distribution, the **medcouple-adjusted Tukey rule** (Hubert & Vandervieren, 2008) was applied:
  - **By unique berthing (`4,277`):** $MC = 0.4501$, factor $k \approx 5.79$, upper fence of **50.58 days** → **4 outliers** (`95.28`, `56.23`, `56.12`, and `51.87` days). *(In v1 by cargo line, `4,782` records: $MC = 0.4968$, $k \approx 6.66$, fence `53.21` days → 3 outliers).* Outliers are kept in the dataset for sensitivity analysis (with and without outliers).
- **Sugar vs. Rest rule and upper-tail concentration:** any unique berthing with at least one **sugar** cargo line is classified as **Sugar** (**662 berthings = 15.5%** of total berthings, including **14 mixed berthings** carrying sugar + another cargo); **Rest** comprises exclusively the **3,615 berthings (84.5%)** with zero sugar lines. Although accounting for **15.5%** of unique berthings (`13.8%` of cargo lines), sugar accounts for **40.2%** of berthings above P90, **52.8%** above P95, and **72.1%** above P99 (mean individual waiting time of **9.63 days** vs. **4.39 days** for Rest).

### Defined Operational States (`s0` to `s4`)
States were recalibrated using quantiles of the 105 weekly average waiting times computed on **unique berthings** (ranging from `2.16` to `11.45` days; mean `5.17` days; $Q_1 = 4.06$, Median $= 4.82$, $Q_3 = 5.76$, $P_{90} = 7.02$), with an open-ended upper interval for `s4`:

| State | Weekly Average Waiting Time ($t$) | Quantile Criterion | Weeks | Operational Meaning |
| :---: | :---: | :---: | :---: | :--- |
| **`s0`** | $t < 4.1$ days | $< Q_1$ | 27 | Fluid operation — low waiting time |
| **`s1`** | $4.1 \le t < 4.8$ days | $Q_1$ to Median | 25 | Mild congestion — normal operation |
| **`s2`** | $4.8 \le t < 5.8$ days | Median to $Q_3$ | 28 | Moderate congestion |
| **`s3`** | $5.8 \le t < 7.0$ days | $Q_3$ to $P_{90}$ | 13 | High congestion |
| **`s4`** | $t \ge 7.0$ days | $\ge P_{90}$ (upper tail) | 12 | Severe congestion / atypical events |

### Transition Matrix $P$ and 1st-Order Markov Property Test
From the **104 consecutive weekly transitions** over **unique berthings**, the 5×5 stochastic matrix was built and saved in [matriz_P_unicas_limites_recalibrados.csv](data/dados_filtrados/v2_atracoes_unicas/atracoes_unicas/matriz_P_unicas_limites_recalibrados.csv) *(full comparison against the row-level v1 matrix — where multi-line liquid-bulk vessels underestimated the weekly mean — is available in [results/relatorio_atracoes_unicas.md](results/relatorio_atracoes_unicas.md))*:

| Current State \ Next | `s0` | `s1` | `s2` | `s3` | `s4` |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **`s0`** | 0.3077 | 0.3077 | 0.2692 | 0.0769 | 0.0385 |
| **`s1`** | 0.2800 | 0.2400 | 0.3200 | 0.1600 | 0.0000 |
| **`s2`** | 0.3571 | 0.2143 | 0.2143 | 0.1429 | 0.0714 |
| **`s3`** | 0.0769 | 0.3077 | 0.2308 | 0.1538 | 0.2308 |
| **`s4`** | 0.0000 | 0.0833 | 0.3333 | 0.0833 | 0.5000 |

To test whether the previous state ($t-1$) influences the next state ($t+1$) beyond the current state ($t$), a **chi-square permutation test** with **10,000 permutations** (`scripts/v2_atracoes_unicas/02_matriz_geral_atracoes_unicas.py`) was performed:
- **Result (unique berthings):** $T_{\text{obs}} = 72.13$ and **$p = 0.330$** (stable between `0.330` and `0.336` across seeds 1, 2, 3, and 42; steady-state vector $\pi = [0.250,\; 0.240,\; 0.269,\; 0.125,\; 0.115]$). *(Row-level v1: $T_{\text{obs}} = 81.15$, $p = 0.094$).*
- **Interpretation:** Since $p > 0.05$, there is no statistical evidence against the 1st-order Markov property in the aggregated dataset. The exploratory analysis segmented by **cargo profile** (`Sugar vs. Rest` and 4 operational groups) and full theoretical checks (ergodicity, order 0 vs. 1 vs. 2, and time homogeneity) are documented in [results/relatorio_caminho_do_meio.md](results/relatorio_caminho_do_meio.md) and [results/propriedades_markov.md](results/propriedades_markov.md).

### Comparative Visualization (Sugar vs. Rest and Forecast Evaluation)
![Comparative analysis of Sugar vs. Rest and chronological forecast evaluation](results/grafico_caminho_do_meio.png)

---

## 📂 Repository Structure

```text
.
├── data/
│   ├── dados_brutos/                      # Raw ANTAQ dataset and Jan/2026 berths
│   └── dados_filtrados/
│       ├── v1_linhas/                     # Archived 1st round (cargo-line level, no berth)
│       └── v2_atracoes_unicas/            # Official 2nd round (105 complete weeks, with berth)
│           ├── atracoes_unicas/           # General matrix CSVs on unique berthings (4,277)
│           └── analise_caminho_do_meio/   # Cargo-group analysis and forecast CSVs
├── scripts/
│   ├── v1_linhas/                         # Historical 1st-round scripts (+ testando_matriz/)
│   └── v2_atracoes_unicas/                # Official current pipeline (runnable from repo root)
│       ├── 01_completar_semana_105.py
│       ├── 02_matriz_geral_atracoes_unicas.py
│       ├── 03_analise_caminho_do_meio.py
│       └── 04_propriedades_markov.py
├── results/                               # Generated reports (.md) and charts (.png)
├── docs/                                  # PIBICT proposal, methodological notes, and ANTAQ data dictionary
├── .gitignore                             # Ignores cache (__pycache__), venv, and temp files
├── requirements.txt                       # Python dependencies
├── LICENSE                                # Open-source license (MIT)
├── README.md                              # Main project documentation (Portuguese)
└── README_english.md                      # English project documentation (English)
```

---

## 🚀 How to Run the Project

### Prerequisites
Have **Python 3.10+** and **Git** installed on your machine.

### Step by Step

1. **Clone the repository:**
   ```bash
   git clone https://github.com/giuliagranado/Markov-chains.git
   cd Markov-chains
   ```

2. **Create and activate a virtual environment:**
   ```bash
   # Linux/macOS
   python3 -m venv venv
   source venv/bin/activate

   # Windows
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the official pipeline in `scripts/v2_atracoes_unicas/` (from the repository root):**
   1. `python scripts/v2_atracoes_unicas/01_completar_semana_105.py` — ensures Week 105 is complete (`29/12/2025` to `04/01/2026`) in `data/dados_filtrados/v2_atracoes_unicas/00_Analise_Exploratoria_com_Berco.csv`.
   2. `python scripts/v2_atracoes_unicas/02_matriz_geral_atracoes_unicas.py` — builds the general transition matrix $P$ on **unique berthings (`4,277`)**, compares with the cargo-line count (`4,782`), recomputes medcouple outliers, and runs the 1st-order Markov permutation test.
   3. `python scripts/v2_atracoes_unicas/03_analise_caminho_do_meio.py` — runs the 5-step cargo-profile analysis (`Sugar vs. Rest` and 4 operational groups), chronological forecast evaluation, and generates `results/grafico_caminho_do_meio.png`.
   4. `python scripts/v2_atracoes_unicas/04_propriedades_markov.py` — checks ergodicity, steady-state distribution, return/first-passage times, Markov order tests (0 vs. 1 vs. 2), and time homogeneity (2024 vs. 2025 and harvest vs. off-season), saving `results/propriedades_markov.md`.

   *(Historical 1st-round cargo-line scripts are archived in `scripts/v1_linhas/`, with data in `data/dados_filtrados/v1_linhas/`.)*

---

## 📅 Timeline and Execution Status (2026/2027)

The execution timeline for the CEETEPS Scientific Initiation grant covers the period from **September 2026 to August 2027**:

| Period | Planned Activity | Status |
| :--- | :--- | :---: |
| **Sep - Oct/2026** | Literature review on port logistics and theoretical study (Markov/Queueing) | [x] Completed |
| **Nov - Dec/2026** | Definition of system states and data collection/processing (ANTAQ) | [/] In Progress |
| **Jan - Feb/2027** | Parameter estimation and construction of the transition matrix ($P$) | [/] In Progress |
| **Mar - Apr/2027** | Computational implementation in Python, simulations, and chart generation | [ ] Not Started |
| **May - Jun/2027** | Model validation with the test set (20% via MAPE) and sensitivity analysis | [ ] Not Started |
| **Jul - Aug/2027** | Final report writing and paper submission to the 41st ANPET Congress (2027) | [ ] Not Started |

### Repository Checklist
- [x] Drafting of the research proposal and award of the CEETEPS grant.
- [x] Repository structuring and standardization on GitHub (`data/`, `scripts/`, `results/`, `docs/`).
- [x] Literature review and organization of the ANTAQ dataset (30 public berths, 105 complete weeks, 2024–2026).
- [x] Exploratory analysis, `ID Atracação` deduplication, outlier analysis (*medcouple-adjusted Tukey rule*), and definition of operational states (`s0`–`s4`).
- [x] Implementation of transition matrix $P$, steady-state vector ($\pi$), permutation test, Markov order tests (0 vs. 1 vs. 2), and time-homogeneity checks.
- [x] Cargo-profile segmented analysis (`Sugar vs. Rest` and 4 operational groups) with chronological forecast evaluation.
- [ ] Sensitivity analysis with/without outliers and weekly mean vs. median comparison.
- [ ] Final validation (train-only quantiles, MAPE error, and baselines) and integration with berth-level Queueing Theory ($\lambda$, $\mu$, $\rho$).
- [ ] Final report writing and paper submission for the 41st ANPET Congress (2027).

## 📖 Key References
1. **ANTAQ.** *Estatístico Aquaviário*. Brazilian National Waterway Transportation Agency, 2024. Available at: <https://www.gov.br/antaq/>.
2. **AUTORIDADE PORTUÁRIA DE SANTOS.** *Facts & Figures 2025*. Santos: Port of Santos, 2025.
3. **AZEVEDO, K. C. F. et al.** *Ship berthing time at the Port of Santos: an application of Quantile Regression*. UFF, 2024.
4. **FERREIRA, W. C.** *A basic study of Markov Chains and matrix applications in probability*. UEPB, 2025.
5. **HUBERT, M.; VANDERVIEREN, E.** *An adjusted boxplot for skewed distributions*. Computational Statistics & Data Analysis, v. 52, n. 12, p. 5186–5201, 2008.
6. **PRUYN, J. F. J.; KANA, A. A.; GROENEVELD, W. M.** *Analysis of port waiting time due to congestion by applying Markov chain analysis*. In: *Maritime Supply Chains*. Elsevier, 2020, p. 69–94.
7. **RODRIGUES, P. E.** *A Brief Introduction to Queueing Theory*. Goiânia: IFG, 2020.
8. **ROSS, S. M.** *Introduction to Probability Models*. 12th ed. San Diego: Academic Press, 2019.
