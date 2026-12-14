# Estudo "Caminho do Meio": Segmentação por Carga na Cadeia de Markov (Porto de Santos — Terminais Públicos, 2024–2025)

**Base analisada:** `00_Analise_Exploratoria_com_Berco.csv` (**4.782 registros / linhas de carga** correspondentes a **4.277 atracações únicas** `ID Atracação`, **105 semanas completas** de 7 dias entre `01/01/2024` e `04/01/2026` — Semana 105 completada com `01–04/01/2026`, 0 valores nulos nas colunas-chave).

### Regras Metodológicas (Unidade de Contagem e Classificação)
- **Espera semanal geral, matriz principal e taxa de chegada:** calculadas sobre **atracações únicas (`ID Atracação`, $n = 4.277$)**, pois o tempo de espera é uma propriedade do navio, não de cada linha de carga (em 100% das 300 atracações multicarga, o tempo de espera é idêntico em todas as linhas do mesmo `ID Atracação`).
- **Faixas de estado (recalibradas pelos quantis das médias semanais por atracação única — $Q_1 = 4{,}06$, Mediana $= 4{,}82$, $Q_3 = 5{,}76$, $P_{90} = 7{,}02$):** `s0: [0,0; 4,1)`, `s1: [4,1; 4,8)`, `s2: [4,8; 5,8)`, `s3: [5,8; 7,0)`, `s4: [7,0; ∞)` dias.
- **Regra de classificação Açúcar × Resto:**
  - **Açúcar ($n = 662$ atracações; 15,5% das atracações únicas):** toda atracação (`ID Atracação`) que contenha **pelo menos uma linha** com `Nomenclatura Simplificada = Açúcar`. Isso inclui **14 atracações mistas** que transportaram açúcar junto com outra carga (9 com Fibras/Fios/Tecidos, 2 com Soja, 2 com Milho e 1 com Plásticos), evitando duplicar o mesmo navio nos dois grupos.
  - **Resto ($n = 3.615$ atracações; 84,5%):** exclusivamente atracações sem **nenhuma** linha de açúcar.
- **Análise descritiva por tipo de carga individual (Passo 1):** reporta tanto o número de **atracações que transportam cada carga** quanto o total de **linhas de carga** (`4.782`), deixando explícito que um navio multicarga é contabilizado em cada carga transportada.

---

## Passo 1 — Contagem de dados por tipo de carga (`Nomenclatura Simplificada`)

Dos **34 tipos de carga** existentes na base:
- Apenas **2 tipos** atingem $\ge 5$ navios/semana: **Petróleo e Derivados (Sem Óleo Bruto)** (`7,31/sem`, 0 semanas vazias) e **Açúcar** (`6,30/sem`, 1 semana vazia).
- **4 tipos** ficam na faixa limítrofe (3 a 5 navios/semana): **Soja** (`4,88/sem`, mas com 21 semanas vazias por entressafra), **Adubos (Fertilizantes)** (`3,90/sem`), **Produtos Químicos Orgânicos** (`3,56/sem`) e **Resíduos da Extração do Óleo de Soja** (`3,30/sem`).
- **28 tipos (82%)** têm menos de 3 navios/semana — inviáveis para gerar matrizes de transição estáveis.
- **Contêineres** tem apenas **2 navios em 2 anos** (103 semanas vazias) porque o recorte da pesquisa é de **terminais públicos**.

> Tabela completa com os 34 tipos (atracações com a carga e linhas de carga) salva em `passo1_por_tipo_carga.csv`.

---

## Passo 2 — Agrupamento em 4 grupos pela lógica operacional de carregamento

Combinou-se `Perfil da Carga` (forma física de embarque/desembarque) + `Nomenclatura Simplificada`. Como **Contêineres** possui apenas 2 registros nos terminais públicos, foi incorporado em **Carga Geral e Outros**. *(Nota: navios multicarga podem aparecer em mais de um grupo se carregarem cargas de perfis distintos; no Passo 3, Açúcar × Resto são estritamente disjuntos.)*

| Grupo Operacional | Critério (como o navio é carregado) | Atracações | Navios/sem | Semanas vazias | Espera média (d) | Espera mediana (d) |
|---|---|---:|---:|---:|---:|---:|
| **1. Açúcar** | `Nomenclatura = Açúcar` (637 Granel Sólido + 25 sacaria/Carga Geral nos mesmos terminais açucareiros) | 662 | 6,30 | 1 | **9,63** | 5,98 |
| **2. Granel Sólido (sem Açúcar)** | `Perfil = Granel Sólido` (exceto Açúcar): Soja, Adubos sólidos, Farelo de Soja, Milho, Trigo, Sal, etc. | 1.750 | 16,67 | 0 | **6,25** | 4,39 |
| **3. Granel Líquido e Gasoso** | `Perfil = Granel Líquido e Gasoso`: Petróleo/Derivados, Químicos Orgânicos, Etanol, Soda Cáustica, Suco (Arm 29), etc. | 1.589 | 15,13 | 0 | **2,87** | 1,10 |
| **4. Carga Geral e Outros** | `Perfil = Carga Geral` (exceto Açúcar) + `Carga Conteinerizada`: Pasta de Celulose (89%), sacaria, máquinas, 2 contêineres | 293 | 2,79 | 2 | **1,52** | 0,25 |

> Lista completa de cada `(Nomenclatura Simplificada, Perfil da Carga)` e seu berço principal: `passo2_mapeamento_grupos.csv`.

---

## Passo 3 — Teste principal: Açúcar × Resto (mesmas faixas de estado: 4,1 / 4,8 / 5,8 / 7,0)

- **Espera média semanal (todas calculadas sobre atracações únicas):**
  - **Açúcar** ($n = 104$ semanas; apenas semana 28 sem navio): **9,24 dias**.
  - **Resto** ($n = 105$ semanas): **4,38 dias**.
  - **Geral** ($n = 105$ semanas): **5,17 dias**.

| Estado | Faixa (dias) | Geral ($n=105$) | Açúcar ($n=104$) | Açúcar (%) | Resto ($n=105$) | Resto (%) |
|---|---|---:|---:|---:|---:|---:|
| `s0` | `[0,0; 4,1)` | 27 | 21 | 20,2% | 48 | 45,7% |
| `s1` | `[4,1; 4,8)` | 25 | 4 | 3,8% | 25 | 23,8% |
| `s2` | `[4,8; 5,8)` | 28 | 9 | 8,7% | 20 | 19,0% |
| `s3` | `[5,8; 7,0)` | 13 | 8 | 7,7% | 8 | 7,6% |
| `s4` | `[7,0; ∞)` | 12 | **62** | **59,6%** | **4** | **3,8%** |

- **Teste Qui-Quadrado de homogeneidade (exploratório):** $\chi^2 = 80,91$, $\text{gl} = 4$, $p = 1,1 \times 10^{-16}$ (permutação exata $p = 0,0001$), **V de Cramér = 0,622** (efeito grande). *(Ressalva: como semanas consecutivas têm autocorrelação, o p-valor assintótico deve ser interpretado de forma exploratória; a evidência principal está na diferença prática de espera — 9,24 d vs. 4,38 d semanais e 59,6% vs. 3,8% em `s4`.)*
- **Teste Mann-Whitney U (médias semanais):** $z = 6,73$, $p = 1,7 \times 10^{-11}$.

---

## Passo 4 e Avaliação Preditiva — O que decidir?

Além da esparsidade das matrizes 5×5 separadas (`Açúcar` tem apenas 4 semanas em `s1` e 8 em `s3`; `Resto` tem apenas 4 em `s4`), avaliamos o ganho real de previsão em **3 divisões cronológicas (treino → teste)** usando atracações únicas na série geral:

| Split Cronológico | Modelo | Acurácia | Macro-F1 | MAE ordinal | Brier Score ↓ | Log-Loss ↓ |
|---|---|---:|---:|---:|---:|---:|
| **2024 → 2025** (52 treino / 52 teste) | 0. Persistência ($s_t$) | 0,231 | **0,182** | **1,135** | 1,464 | 3,552 |
| | **1. Cadeia Única (sem carga)** | 0,269 | 0,095 | 1,404 | **0,774** | **1,509** |
| | 2A. Cadeia Única + Prop. Açúcar (Logit) | 0,288 | **0,182** | 1,192 | 0,785 | 1,566 |
| | 2B. Regime Açúcar (2 matrizes: alta/baixa) | **0,308** | 0,156 | 1,269 | 0,779 | 1,552 |
| | 2C. Matrizes Separadas (Açúcar + Resto) | 0,212 | 0,148 | 1,308 | 0,927 | 1,895 |
| **70/30** (sem 1–73 → 74–104) | 0. Persistência ($s_t$) | **0,290** | **0,275** | **1,097** | 1,350 | 3,280 |
| | **1. Cadeia Única (sem carga)** | 0,194 | 0,177 | 1,258 | **0,817** | **1,598** |
| | 2A. Cadeia Única + Prop. Açúcar (Logit) | 0,161 | 0,115 | 1,387 | 0,843 | 1,696 |
| | 2B. Regime Açúcar (2 matrizes) | 0,194 | 0,121 | 1,387 | 0,870 | 1,765 |
| | 2C. Matrizes Separadas (Açúcar + Resto) | 0,258 | 0,252 | 1,258 | 0,843 | 1,711 |
| **80/20** (sem 1–83 → 84–104) | 0. Persistência ($s_t$) | **0,286** | **0,234** | 1,095 | 1,359 | 3,301 |
| | **1. Cadeia Única (sem carga)** | **0,286** | 0,225 | **0,952** | **0,764** | **1,459** |
| | 2A. Cadeia Única + Prop. Açúcar (Logit) | 0,190 | 0,152 | 1,238 | 0,774 | 1,500 |
| | 2B. Regime Açúcar (2 matrizes) | **0,286** | 0,159 | 1,143 | 0,795 | 1,552 |
| | 2C. Matrizes Separadas (Açúcar + Resto) | 0,238 | 0,169 | 1,095 | 0,825 | 1,681 |

**Decisão do Passo 4:**
1. **Para diagnóstico:** Confirmada a hipótese do orientador — o açúcar tem espera drasticamente maior (`9,63 d` vs. `4,39 d` por atracação; 59,6% das semanas em `s4`).
2. **Para previsão:** Com a série geral corrigida para atracações únicas, a **Cadeia Única (sem segmentação)** obteve o **melhor Brier Score e o melhor Log-Loss em todos os 3 splits cronológicos**. Matrizes 5×5 separadas (`2C`) pioram consistentemente a calibração por esparsidade, e a proporção de açúcar (`2A`) não supera a cadeia única em probabilidade nos 2 anos atuais (sendo uma extensão a reavaliar caso a base seja ampliada para 4 anos, 2022–2025).

---

## Passo 5 — Outros grupos operacionais

- **Granel Sólido (sem Açúcar)** (`16,67 navios/sem`, 0 semanas vazias, espera média `6,25 d`): único outro grupo com volume e boa distribuição nos 5 estados (`s0=11, s1=18, s2=19, s3=25, s4=32`), apto para matriz complementar de diagnóstico.
- **Granel Líquido e Gasoso** (`15,13 navios/sem`, 0 semanas vazias, espera média `2,87 d`): apesar do volume alto, **88,6% das semanas (93/105) ficam em `s0`** (apenas 2 semanas em `s4`), tornando uma matriz 5×5 nas faixas globais degenerada em `s0`.
- **Carga Geral e Outros** (`2,79 navios/sem`, 2 semanas vazias, espera média `1,52 d`): **volume insuficiente** (< 3 navios/sem) e **94,2% das semanas (97/103) em `s0`** — justifica-se formalmente no texto não montar matriz separada.
