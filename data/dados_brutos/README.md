# Dados Brutos (`data/dados_brutos/`)

Arquivos de origem extraídos do Painel Estatístico da ANTAQ (Porto de Santos — Terminais Públicos), usados como fonte para enriquecer e completar a base da segunda etapa.

| Arquivo | Função |
|---|---|
| `dataset_bruto-dadosFiltrados.xlsx` | Base bruta da ANTAQ com datas completas (hora/minuto), carga, navegação e número de capitania. Usada para validar registros e completar os dias `01–04/01/2026` da semana 105. |
| `bercos_jan2026.csv` | Registros de desatracação de jan/2026 com a coluna `Berço`. Usado para preencher os 37 registros de dez/2025 que desatracaram em jan/2026 e os 20 registros de `01–04/01/2026`. |
