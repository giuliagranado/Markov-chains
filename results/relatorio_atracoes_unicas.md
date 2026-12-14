# Atualização Metodológica: Matriz Geral por Atracações Únicas (105 Semanas Completas)

**Script:** `scripts/v2_atracoes_unicas/02_matriz_geral_atracoes_unicas.py`  
**Base:** `data/dados_filtrados/v2_atracoes_unicas/00_Analise_Exploratoria_com_Berco.csv`  
**Período:** `01/01/2024` a `04/01/2026` (**105 semanas completas** de 7 dias; Semana 105 completada com `01–04/01/2026`, totalizando 32 atracações / 38 registros).

---

## 1. Por que mudar de Linhas (4.782) para Atracações Únicas (4.277)?

Na base da ANTAQ, um mesmo navio (`ID Atracação`) aparece em múltiplas linhas quando carrega ou descarrega mais de um tipo de carga na mesma escala:
- **Total de registros (linhas de carga):** `4.782`
- **Total de atracações únicas (`ID Atracação`):** `4.277`
- **Atracações com 1 linha:** `3.977` (espera média = **5,42 dias**, mediana = **2,75 dias**)
- **Atracações com > 1 linha:** `300` (gerando **805 linhas**, ou 505 linhas extras; 0 atracações mudaram de berço). Em **100% dos casos**, o tempo de espera é idêntico em todas as linhas do mesmo `ID Atracação`.

**Por que isso impactou a média semanal?**  
Das 300 atracações multicarga, **232 (77%) são de Granel Líquido e Gasoso** (ex.: navios químicos/petroleiros com vários produtos a bordo), cuja espera média é muito menor (**2,29 dias**, mediana = **0,31 dia**). Ao calcular a média semanal por linha, esses navios rápidos eram contados de 2 a 7 vezes, **puxando a média semanal artificialmente para baixo** (de **5,17 dias** para **4,82 dias**).

### Regras de Unidade de Contagem Adotadas
| Tipo de Análise | Unidade | Justificativa |
| :--- | :---: | :--- |
| **Espera semanal geral, matriz principal $P$ e taxa de chegada ($\lambda$)** | **Atracação única (`4.277`)** | O tempo de espera e a ocupação do berço são propriedades do navio, não da carga. |
| **Proporção de açúcar e comparação Açúcar × Resto** | **Atracação única (`4.277`)** | **Açúcar** = atracação com ao menos 1 linha de açúcar (`662` = `15,5%`, incluindo `14` navios mistos). **Resto** = atracações sem nenhuma linha de açúcar (`3.615` = `84,5%`). |
| **Análise descritiva por tipo de carga individual** | **Atracações por carga + linhas (`4.782`)** | Cada linha representa uma carga; registra-se explicitamente que navios multicarga aparecem em cada carga transportada. |

---

## 2. Comparação: Matriz Geral por Linhas vs. Atracações Únicas

| Indicador | v1 — Por Linha (`4.782`)<br>Limites `[3,8; 4,5; 5,5; 7,0]` | v2a — Atracações Únicas (`4.277`)<br>Limites Originais `[3,8; 4,5; 5,5; 7,0]` | v2b — Atracações Únicas (`4.277`)<br>Limites Recalibrados `[4,1; 4,8; 5,8; 7,0]` |
| :--- | :---: | :---: | :---: |
| Espera média / mediana semanal | `4,82` / `4,42` d | `5,17` / `4,82` d | `5,17` / `4,82` d |
| Mínimo / Máximo semanal | `1,97` / `11,10` d | `2,16` / `11,45` d | `2,16` / `11,45` d |
| Autocorrelação lag-1 (média semanal) | `0,427` | **`0,486`** | **`0,486`** |
| Distribuição de semanas (`s0`..`s4`) | `25 / 31 / 24 / 15 / 10` | `18 / 21 / 32 / 22 / 12` | **`27 / 25 / 28 / 13 / 12`** |
| Semanas que mudaram de estado vs. v1 | — | `35` de `105` | `26` de `105` |
| Diferença média absoluta em $P$ vs. v1 | — | `0,0790` (máx `0,2970`) | `0,0661` (máx `0,2359`) |
| Persistência ($s_{t+1} = s_t$) | `25,0%` | `27,9%` | `26,9%` |
| Vetor estacionário $\pi$ (`s0`..`s4`) | `0,231 / 0,298 / 0,231 / 0,144 / 0,096` | `0,174 / 0,194 / 0,308 / 0,210 / 0,114` | `0,250 / 0,240 / 0,269 / 0,125 / 0,115` |
| Teste de Markov (1ª ordem, 10.000 perm.) | $T=81{,}15$; $p = 0{,}092\text{–}0{,}099$ | $T=66{,}40$; $p = 0{,}292\text{–}0{,}300$ | $T=72{,}13$; **$p = 0{,}330\text{–}0{,}336$** |

**Recomendação:** Adotar **v2b (Atracações Únicas com limites recalibrados `[4,1; 4,8; 5,8; 7,0]`)** como nova matriz geral principal, pois preserva o critério original de quantis ($Q_1 = 4{,}06$, Mediana $= 4{,}82$, $Q_3 = 5{,}76$, $P_{90} = 7{,}02$), mantém inalterado o corte superior de congestionamento severo (`s4` $\ge 7{,}0$ dias) e fortalece tanto a autocorrelação lag-1 (`0,486`) quanto a compatibilidade com a propriedade de Markov de 1ª ordem ($p \approx 0{,}33$).

### Nova Matriz de Transição $P$ — Atracações Únicas (Limites `[4,1; 4,8; 5,8; 7,0]`)
Arquivo: `matriz_P_unicas_limites_recalibrados.csv`

| Estado atual \ Próximo | `s0` | `s1` | `s2` | `s3` | `s4` | Total de transições |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`s0`** (`< 4,1 d`) | 0,3077 | 0,3077 | 0,2692 | 0,0769 | 0,0385 | 26 |
| **`s1`** (`4,1–4,8 d`) | 0,2800 | 0,2400 | 0,3200 | 0,1600 | 0,0000 | 25 |
| **`s2`** (`4,8–5,8 d`) | 0,3571 | 0,2143 | 0,2143 | 0,1429 | 0,0714 | 28 |
| **`s3`** (`5,8–7,0 d`) | 0,0769 | 0,3077 | 0,2308 | 0,1538 | 0,2308 | 13 |
| **`s4`** (`≥ 7,0 d`) | 0,0000 | 0,0833 | 0,3333 | 0,0833 | **0,5000** | 12 |

---

## 3. Outliers (*Tukey ajustado pelo medcouple*) — Atualização

| Base | $Q_1$ | Mediana | $Q_3$ | IQR | $MC$ | Fator $k$ | Limite Superior | Outliers |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| Por linha (`4.782`) | `0,06` d | `2,09` d | `7,00` d | `6,94` d | `0,4968` | `6,66` | `53,21` d | **3** (`95,28`; `56,23`; `56,12` d) |
| **Por atracação única (`4.277`)** | `0,08` d | `2,51` d | `7,52` d | `7,44` d | **`0,4501`** | **`5,79`** | **`50,58` d** | **4** (`95,28`; `56,23`; `56,12`; **`51,87`** d) |

---

## 4. Açúcar na Cauda Longa e Regra Açúcar × Resto

- **Por atracação única (`4.277`):** `662` atracações carregam açúcar (**15,5%**), incluindo **14 atracações mistas** (9 com Fibras/Fios/Tecidos, 2 com Soja, 2 com Milho e 1 com Plásticos). O grupo **Resto** soma `3.615` atracações (**84,5%**) sem nenhuma linha de açúcar.
- **Espera individual por atracação:** Açúcar = média **9,63 d** (mediana **5,98 d**) vs. Resto = média **4,39 d** (mediana **2,15 d**).

| Percentil | Corte (atracação única) | % Açúcar na cauda (atracação) | Razão vs. 15,5% | % Açúcar na cauda (linha, ref. 13,8%) | Razão (linha) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **P90** | `14,14` d | **40,2%** (172/428) | `2,60×` | 39,1% (187/478) | `2,83×` |
| **P95** | `19,72` d | **52,8%** (113/214) | `3,41×` | 49,6% (119/240) | `3,58×` |
| **P99** | `32,45` d | **72,1%** (31/43) | `4,66×` | 68,8% (33/48) | `4,97×` |

---

## 5. Texto pronto para colar em `docs/Markov - Notas.pdf`

> **Atualização Metodológica — Semana 105 Completa e Deduplicação por `ID Atracação` (Dez/2026)**
>
> 1. **Conclusão da Semana 105:** Foram incorporados os registros de chegadas de `01/01/2026` a `04/01/2026` (20 linhas / 17 atracações), completando os 7 dias da Semana 105 (`29/12/2025` a `04/01/2026`) e totalizando **4.782 registros (linhas de carga)** em **105 semanas completas**.
> 2. **Unidade de contagem (Atracações Únicas vs. Linhas de Carga):** Identificou-se que os `4.782` registros correspondem a **4.277 atracações únicas (`ID Atracação`)**, pois `300` navios transportaram múltiplas cargas na mesma escala (`805` linhas, sempre com tempo de espera idêntico em todas as linhas do mesmo navio). Como `77%` desses navios multicarga são de Granel Líquido e Gasoso (espera mediana de `0,31` dia), a contagem por linha subestimava a média semanal geral (`4,82` dias por linha vs. `5,17` dias por atracação única). Assim, adotou-se **atracação única (`4.277`)** como unidade oficial para a espera semanal, matriz principal $P$ e análise de filas, reservando a contagem por linha apenas para análises descritivas por carga individual (devidamente sinalizadas).
> 3. **Recalibração dos estados e outliers:** Sobre as `4.277` atracações únicas, o limite de Tukey ajustado pelo *medcouple* passou para `50,58` dias ($MC = 0{,}4501$, $k = 5{,}79$, identificando `4` outliers: `95,28`, `56,23`, `56,12` e `51,87` dias). Os quantis das médias semanais ($Q_1 = 4{,}06$, Mediana $= 4{,}82$, $Q_3 = 5{,}76$, $P_{90} = 7{,}02$) definiram as faixas recalibradas `s0` ($< 4{,}1$), `s1` ($4{,}1\text{–}4{,}8$), `s2` ($4{,}8\text{–}5{,}8$), `s3` ($5{,}8\text{–}7{,}0$) e `s4` ($\ge 7{,}0$ dias), mantendo `50%` de persistência em `s4` e reforçando o teste de permutação da propriedade de Markov de 1ª ordem ($T_{\text{obs}} = 72{,}13$, $p \approx 0{,}330\text{–}0{,}336$ em 10.000 embaralhamentos).
> 4. **Regra Açúcar × Resto:** Classificou-se como **Açúcar** toda atracação única com ao menos uma linha de açúcar (`662` atracações = `15,5%`, incluindo `14` navios mistos com outra carga) e como **Resto** as `3.615` atracações (`84,5%`) sem nenhuma linha de açúcar. A concentração do açúcar na cauda longa permanece elevada (`40,2%` acima do P90, `52,8%` acima do P95 e `72,1%` acima do P99).
