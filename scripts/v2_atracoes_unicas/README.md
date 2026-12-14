# Scripts Python — Pipeline Oficial (`scripts/v2_atracoes_unicas/`)

Scripts reproduzíveis da 2ª rodada (**105 semanas completas**, `01/01/2024` a `04/01/2026`, com coluna `Berço` e deduplicação por `ID Atracação`). Todos podem ser executados diretamente a partir da raiz do repositório.

| Ordem | Script | Função |
| :---: | :--- | :--- |
| 1 | `01_completar_semana_105.py` | Garante os 7 dias completos da Semana 105 (`01–04/01/2026`) em `data/dados_filtrados/v2_atracoes_unicas/00_Analise_Exploratoria_com_Berco.csv` (idempotente). |
| 2 | `02_matriz_geral_atracoes_unicas.py` | Deduplica as `4.277` atracações únicas, recalcula *medcouple*/outliers, gera a matriz geral $P$ (limites originais e recalibrados), compara com a contagem por linha (`4.782`) e roda o teste de permutação (sementes 42, 1, 2 e 3). |
| 3 | `03_analise_caminho_do_meio.py` | Executa os 5 passos da análise por perfil de carga (34 tipos, 4 grupos operacionais, teste `Açúcar × Resto`), roda a avaliação preditiva cronológica e gera `results/grafico_caminho_do_meio.png`. |
| 4 | `04_propriedades_markov.py` | Verifica irredutibilidade, aperiodicidade, ergodicidade, distribuição estacionária ($\pi$), tempo médio de retorno, primeira passagem até `s4`, testes de ordem (0 vs. 1 vs. 2) e homogeneidade temporal (2024 vs. 2025 e safra vs. entressafra), salvando `results/propriedades_markov.md`. |

## Como executar
```bash
python scripts/v2_atracoes_unicas/01_completar_semana_105.py
python scripts/v2_atracoes_unicas/02_matriz_geral_atracoes_unicas.py
python scripts/v2_atracoes_unicas/03_analise_caminho_do_meio.py
python scripts/v2_atracoes_unicas/04_propriedades_markov.py
```
