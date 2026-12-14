# Propriedades Teóricas e Testes da Cadeia de Markov (105 Semanas)

Resultados calculados sobre a matriz de transição global (`00_Analise_Exploratoria_com_Berco.csv`, 105 semanas completas, 104 transições).

## 1. Classificação da Cadeia (Ergodicidade)
- **Irredutível:** **Sim** — todos os 5 estados (`s0` a `s4`) comunicam-se entre si em número finito de passos.
- **Aperiódica:** **Sim** — todos os 5 estados possuem autotransição positiva ($P_{ii} > 0$: `s0, s1, s2, s3, s4`).
- **Ergódica:** **Sim** — portanto, existe uma **distribuição estacionária única** $\pi$ tal que $\pi P = \pi$, independente do estado inicial.
- **Velocidade de convergência:** em **6 semanas**, $\max |P^n - \pi| < 0,01$ (o sistema "esquece" o estado inicial em cerca de 6 semanas).

## 2. Distribuição Estacionária ($\pi$), Tempo Médio de Retorno e Primeira Passagem até `s4`

| Estado | Faixa (dias) | $\pi$ (Estacionária) | Empírica (105 sem) | Tempo médio de retorno ($1/\pi_i$) | Tempo médio até `s4` (MFPT) |
|---|---|---:|---:|---:|---:|
| `s0` | `[0,0; 3,8)` | 25.0% | 25.7% | 4.00 semanas | 16.35 semanas |
| `s1` | `[3,8; 4,5)` | 24.0% | 23.8% | 4.16 semanas | 16.64 semanas |
| `s2` | `[4,5; 5,5)` | 26.9% | 26.7% | 3.71 semanas | 15.60 semanas |
| `s3` | `[5,5; 7,0)` | 12.5% | 12.4% | 8.00 semanas | 12.97 semanas |
| `s4` | `[7,0; ∞)` | 11.5% | 11.4% | 8.67 semanas | 0,00 (alvo) |

## 3. Teste da Propriedade de Markov (Ordem da Cadeia)
- **Ordem 0 (independência) vs. Ordem 1 (memória de 1 semana):** $G^2 = 31.66$, $\text{gl} = 16$, **$p = 0.0111$** (permutação: $p = 0.0260$). Rejeita-se independência — o estado da semana $t$ informa significativamente o estado de $t+1$.
- **Ordem 1 vs. Ordem 2 (memória de 2 semanas):** $G^2 = 84.83$, $\text{gl} = 65$, **$p = 0.0500$**. Não há ganho estatístico em adicionar um segundo passo de memória, e os critérios de informação penalizam fortemente a explosão de parâmetros da Ordem 2:
  - Ordem 0 (4 params): $\text{AIC} = 326.51$ | $\text{BIC} = 337.05$
  - **Ordem 1 (20 params):** $\text{AIC} = 325.37$ | $\text{BIC} = 378.07$
  - Ordem 2 (100 params): $\text{AIC} = 400.55$ | $\text{BIC} = 664.02$

## 4. Teste de Homogeneidade Temporal (Estacionariedade)
- **2024 vs. 2025 (Anderson-Goodman na matriz de transição):** $G^2 = 15.62$, $\text{gl} = 18$, **$p = 0.6188$** (distribuição marginal dos estados: $G^2 = 12.39$, $\text{gl} = 4$, $p = 0.0147$; 2024 = `[13, 9, 12, 7, 11]` vs. 2025 = `[13, 16, 16, 6, 1]`).
- **Safra (abr–nov) vs. Entressafra (dez–mar) na matriz de transição:** $G^2 = 21.14$, $\text{gl} = 18$, **$p = 0.2725$** (distribuição marginal dos estados: $G^2 = 11.24$, $\text{gl} = 4$, $p = 0.0240$; Entressafra = `[9, 5, 8, 4, 9]` vs. Safra = `[17, 20, 20, 9, 3]`).
