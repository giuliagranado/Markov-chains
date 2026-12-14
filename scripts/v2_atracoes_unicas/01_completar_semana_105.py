"""
Completa a semana 105 (29/12/2025 a 04/01/2026) no arquivo
`data/dados_filtrados/v2_atracoes_unicas/00_Analise_Exploratoria_com_Berco.csv`,
adicionando os registros públicos de chegada entre 01/01/2026 e 04/01/2026
extraídos de `data/dados_brutos/dataset_bruto-dadosFiltrados.xlsx` e
validados contra `data/dados_brutos/bercos_jan2026.csv`.

O script é idempotente: se os registros de 01–04/01/2026 já estiverem
presentes, não duplica nenhuma linha.
"""

import csv
from datetime import datetime
from pathlib import Path
import openpyxl

REPO_ROOT = Path(__file__).resolve().parents[2]
CSV_PATH = REPO_ROOT / "data" / "dados_filtrados" / "v2_atracoes_unicas" / "00_Analise_Exploratoria_com_Berco.csv"
RAW_XLSX = REPO_ROOT / "data" / "dados_brutos" / "dataset_bruto-dadosFiltrados.xlsx"
BERCOS_JAN26 = REPO_ROOT / "data" / "dados_brutos" / "bercos_jan2026.csv"


def format_duration_hms(delta_seconds: float) -> str:
    total_sec = int(round(delta_seconds))
    hours, rem = divmod(total_sec, 3600)
    minutes, seconds = divmod(rem, 60)
    return f"{hours}:{minutes:02d}:{seconds:02d}"


def format_dt(dt: datetime) -> str:
    return dt.strftime("%d/%m/%Y %H:%M")


def main() -> None:
    # 1. Carregar referência de berços de jan/2026
    berco_lookup = {}
    with open(BERCOS_JAN26, "r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            key = (
                row["ID Atracação"].strip(),
                row["IMO da embarcação"].strip(),
                row["Data da Chegada"].strip(),
                row["Data da Atracação"].strip(),
            )
            berco_lookup[key] = row["Berço"].strip()

    # 2. Ler CSV atual (mantendo exatamente as 29 colunas e tabelas auxiliares)
    with open(CSV_PATH, "r", encoding="cp1252", newline="") as f:
        rows = list(csv.reader(f, delimiter=";"))

    header = rows[0]
    n_cols = len(header)
    assert n_cols == 29 and header[4] == "Berço", f"Cabeçalho inesperado: {header[:8]}"

    existing_keys = set()
    for r in rows[1:]:
        existing_keys.add((r[6].strip(), r[8].strip(), r[13].strip()))

    # 3. Extrair chegadas de 01/01/2026 a 04/01/2026 do dataset bruto
    wb = openpyxl.load_workbook(RAW_XLSX, read_only=True, data_only=True)
    ws = wb[wb.sheetnames[0]]
    novas_linhas = []
    for i, r in enumerate(ws.iter_rows(values_only=True)):
        if i == 0 or not r[8]:
            continue
        dt_cheg: datetime = r[8]
        if not (datetime(2026, 1, 1) <= dt_cheg < datetime(2026, 1, 5)):
            continue
        if str(r[3]).strip() != "Público":
            continue

        id_atr = str(r[5]).strip()
        imo = str(r[6]).strip()
        dt_atr: datetime = r[9]
        dt_ini: datetime = r[10]
        dt_des: datetime = r[11]
        perfil = str(r[12]).strip()
        nomenclatura = str(r[13]).strip()
        total_atr = str(r[14]).strip()

        cheg_str = format_dt(dt_cheg)
        if (id_atr, cheg_str, nomenclatura) in existing_keys:
            continue

        key_ref = (id_atr, imo, dt_cheg.strftime("%Y-%m-%d"), dt_atr.strftime("%Y-%m-%d"))
        assert key_ref in berco_lookup, f"Berço não encontrado em bercos_jan2026.csv para {key_ref}"
        berco = berco_lookup[key_ref]

        delta_sec = (dt_atr - dt_cheg).total_seconds()
        hms = format_duration_hms(delta_sec)
        dur_dias = f"{delta_sec / 86400.0:.2f}".replace(".", ",")

        nova = [
            str(r[0]).strip(),       # A: Ano (2026)
            str(r[1]).strip(),       # B: Complexo Portuário
            str(r[2]).strip(),       # C: Código da instalação
            str(r[3]).strip(),       # D: Tipo de Terminal
            berco,                   # E: Berço
            str(r[4]).strip(),       # F: Navegação da Atracação
            id_atr,                  # G: ID Atracação
            imo,                     # H: IMO da embarcação
            cheg_str,                # I: Data da Chegada
            format_dt(dt_atr),       # J: Data da Atracação
            format_dt(dt_ini),       # K: Data do Início da Operação
            format_dt(dt_des),       # L: Data da Desatracação
            perfil,                  # M: Perfil da Carga
            nomenclatura,            # N: Nomenclatura Simplificada
            total_atr,               # O: Total de Atracações
            "",                      # P: separador em branco
            hms,                     # Q: Dt_Atracação - Dt_Chegada
            dur_dias,                # R: Duração (dias)
        ] + [""] * (n_cols - 18)

        novas_linhas.append((dt_cheg, id_atr, nomenclatura, nova))
    wb.close()

    # Ordenar cronologicamente as novas linhas antes de anexar
    novas_linhas.sort(key=lambda x: (x[0], x[1], x[2]))

    if not novas_linhas:
        print("Nenhuma linha nova para adicionar — semana 105 já está completa.")
        return

    rows.extend(x[3] for x in novas_linhas)

    with open(CSV_PATH, "w", encoding="cp1252", newline="") as f:
        writer = csv.writer(f, delimiter=";", lineterminator="\r\n")
        writer.writerows(rows)

    print(f"Adicionadas {len(novas_linhas)} linhas (01/01/2026 a 04/01/2026) em {CSV_PATH.name}.")
    print(f"Total de linhas de dados agora: {len(rows) - 1}.")


if __name__ == "__main__":
    main()
