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
- **Sample:** **4,762 berthing records** across approximately **35 public terminals** at the Port of Santos (private terminals were excluded due to differences in management and operational behavior).
- **Period:** **January 2024 to December 2025** (**105 continuous weeks** with no gaps), reindexed by vessel **arrival date** (rather than the departure/unberthing date originally used in ANTAQ's dashboard).

### Outlier Analysis (Skewed Distribution)
- Because waiting times follow a strongly right-skewed distribution, the **medcouple-adjusted Tukey rule** (Hubert & Vandervieren, 2008) was applied, yielding $MC = 0.4969$, factor $k \approx 6.66$, and an upper fence of **53.2 days**.
- **3 outliers** were identified (`95.3`, `56.2`, and `56.1` days of waiting time) and kept in the current dataset for future sensitivity analysis (with and without outliers).
- **Cargo concentration in the upper tail:** **sugar** vessels account for **14%** of the total sample, yet represent **39%** of records above P90, **50%** above P95, and **69%** above P99.

### Defined Operational States (`s0` to `s4`)
States were defined using quantiles of weekly average waiting times (ranging from `1.97` to `11.10` days), with an open-ended upper interval for `s4`:

| State | Weekly Average Waiting Time ($t$) | Quantile Criterion | Weeks | Operational Meaning |
| :---: | :---: | :---: | :---: | :--- |
| **`s0`** | $t < 3.8$ days | $< Q_1$ | 25 | Fluid operation — low waiting time |
| **`s1`** | $3.8 \le t < 4.5$ days | $Q_1$ to Median | 31 | Mild congestion — normal operation |
| **`s2`** | $4.5 \le t < 5.5$ days | Median to $Q_3$ | 24 | Moderate congestion |
| **`s3`** | $5.5 \le t < 7.0$ days | $Q_3$ to $P_{90}$ | 15 | High congestion |
| **`s4`** | $t \ge 7.0$ days | $\ge P_{90}$ (upper tail) | 10 | Severe congestion / atypical events |

### Transition Matrix $P$ and 1st-Order Markov Property Test
From the **104 consecutive weekly transitions**, the 5×5 stochastic matrix was built and saved in [03_matriz_probabilidade_P.csv](data/dados_filtrados/03_matriz_probabilidade_P.csv):

| Current State \ Next | `s0` | `s1` | `s2` | `s3` | `s4` |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **`s0`** | 0.3750 | 0.4167 | 0.1667 | 0.0417 | 0.0000 |
| **`s1`** | 0.2581 | 0.2581 | 0.2581 | 0.1935 | 0.0323 |
| **`s2`** | 0.2500 | 0.3333 | 0.1250 | 0.2083 | 0.0833 |
| **`s3`** | 0.0667 | 0.2667 | 0.4667 | 0.0667 | 0.1333 |
| **`s4`** | 0.0000 | 0.1000 | 0.2000 | 0.2000 | 0.5000 |

To test whether the previous state ($t-1$) influences the next state ($t+1$) beyond the current state ($t$), a **chi-square permutation test** with **10,000 permutations** (`testandoPropiedadesM.py`) was performed:
- **Result:** $T_{\text{obs}} = 81.15$ and **$p = 0.094$** (stable between `0.092` and `0.099` across different random seeds).
- **Interpretation:** Since $p > 0.05$, there is no statistical evidence against the 1st-order Markov property in the aggregated dataset. The next step is to repeat the analysis segmented by **cargo type**.

---

## 📂 Repository Structure

```text
.
├── data/
│   ├── dados_brutos/        # Raw dataset extracted from ANTAQ
│   ├── dados_filtrados/     # Cleaned data, weekly summaries, states, and matrix P
│   └── Documentação_estatisticoAquaviario.pdf
├── docs/                    # PIBICT proposal (Markov - PIBICT.pdf) and methodological notes (Markov - Notas.pdf)
├── script python/
│   ├── 01_agrupar_semanal.py
│   ├── 02_categorizar_estados.py
│   ├── 03_calcular_matriz_transicao.py
│   └── testando matriz/     # Markov property permutation test (testandoPropiedadesM.py)
├── trash/                   # Previous versions (dataset_v1) and draft notes
├── LICENSE                  # Open-source license (MIT)
├── README.md                # Main project documentation (Portuguese)
└── README_english.md        # English project documentation (English)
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
   pip install numpy pandas matplotlib seaborn
   ```

4. **Run the script pipeline in `script python/`:**
   Scripts `01` through `03` read and write CSV files in the current working directory (reference input/output files are located in `data/dados_filtrados/`):
   1. `script python/01_agrupar_semanal.py` — groups `00_Dados_Modelados.csv` into 7-day weeks starting from `01/01/2024` and computes the weekly average waiting time.
   2. `script python/02_categorizar_estados.py` — classifies weekly averages into the 5 operational states (`s0` to `s4`).
   3. `script python/03_calcular_matriz_transicao.py` — generates the absolute frequency matrix, the transition probability matrix $P$, and the transitions table.
   4. `script python/testando matriz/testandoPropiedadesM.py` — runs the permutation test (10,000 permutations) on `permutacao.CSV` to evaluate the 1st-order Markov property.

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
- [x] Setting up the repository on GitHub.
- [x] Literature review and organization of the ANTAQ dataset (public terminals, 2024–2025) in the `data/` folder.
- [x] Exploratory analysis, outlier analysis (*medcouple-adjusted Tukey rule*), and definition of operational states (`s0`–`s4`).
- [x] Implementation of the probability matrix $P$ and the Markov property permutation test in Python (`script python/`).
- [ ] Segmented analysis by cargo profile and sensitivity test with/without outliers.
- [ ] Train/test split (80/20), steady-state vector computation, simulations, and validation via MAPE error.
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
