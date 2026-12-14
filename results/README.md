# Resultados, Relatórios e Gráficos (`results/`)

Esta pasta centraliza todos os relatórios analíticos e figuras gerados pelo pipeline oficial (`scripts/v2_atracoes_unicas/`), mantendo a pasta `data/` exclusiva para planilhas e CSVs.

| Arquivo | Descrição |
| :--- | :--- |
| [relatorio_atracoes_unicas.md](relatorio_atracoes_unicas.md) | Comparativo completo entre contagem por linha (`4.782`) e por atracação única (`4.277`), nova matriz geral $P$, outliers (*medcouple*) e regra `Açúcar × Resto`. |
| [relatorio_caminho_do_meio.md](relatorio_caminho_do_meio.md) | Estudo de segmentação por perfil de carga (34 tipos → 4 grupos operacionais, `Açúcar × Resto` e avaliação preditiva cronológica). |
| [propriedades_markov.md](propriedades_markov.md) | Verificação formal de irredutibilidade, aperiodicidade, ergodicidade, $\pi$, tempo de retorno, MFPT até `s4`, ordem da cadeia (0 vs. 1 vs. 2) e homogeneidade temporal (2024 vs. 2025 e safra vs. entressafra). |
| [grafico_caminho_do_meio.png](grafico_caminho_do_meio.png) | Gráfico de 3 painéis comparando distribuição de estados, série semanal `Açúcar × Resto` e Brier Score nos 3 splits cronológicos. |
