"""
04_atracoes_unicas.py
---------------------
Refaz a matriz de transicao geral contando ATRACACOES UNICAS (ID Atracacao)
em vez de linhas de carga, usando as 105 semanas completas
(01/01/2024 a 04/01/2026 — Semana 105 completa com 7 dias).

Regras metodologicas adotadas:
  1. Matriz geral / espera semanal / taxa de chegada -> ATRACACAO UNICA
     (1 ID Atracacao = 1 navio; a espera e uma propriedade do navio, nao da carga).
  2. Proporcao de acucar -> % de atracacoes unicas que carregam acucar
     (uma atracacao e classificada como "Acucar" se ao menos 1 linha dela for Acucar).
  3. Regra Acucar x Resto -> "Acucar" inclui atracacoes mistas (acucar + outra carga);
     "Resto" reune exclusivamente atracacoes sem nenhuma linha de acucar.
  4. Analise descritiva por tipo de carga individual -> pode usar linhas de carga
     (ou atracacoes por carga), registrando explicitamente que navios multicarga
     aparecem em cada carga transportada.

Uso (na raiz do projeto):
  python scripts/v2_atracoes_unicas/02_matriz_geral_atracoes_unicas.py

Saidas em:
  data/dados_filtrados/v2_atracoes_unicas/atracoes_unicas/
"""

from pathlib import Path
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
ENTRADA = RAIZ / "data" / "dados_filtrados" / "v2_atracoes_unicas" / "00_Analise_Exploratoria_com_Berco.csv"
SAIDA = ENTRADA.parent / "atracoes_unicas"
SAIDA.mkdir(parents=True, exist_ok=True)

LIMITES_ORIGINAIS = [0.0, 3.8, 4.5, 5.5, 7.0, np.inf]
ROTULOS = ["s0", "s1", "s2", "s3", "s4"]
INICIO = pd.Timestamp("2024-01-01")
N_PERM = 10_000
SEMENTES = [42, 1, 2, 3]


def medcouple(x: np.ndarray) -> float:
    """Calcula o medcouple (Brys, Hubert & Struyf, 2004) para assimetria robusta."""
    x = np.sort(np.asarray(x, dtype=float))
    x = x[~np.isnan(x)]
    med = np.median(x)
    x_low = x[x <= med]
    x_high = x[x >= med]
    # Para eficiencia em ~4.300 pontos, vetorizado por blocos
    # h(xi, xj) = ((xj - med) - (med - xi)) / (xj - xi)
    n_low = len(x_low)
    n_high = len(x_high)
    # Verifica se cabem na memoria (~2139 * 2139 * 8 bytes ~ 36 MB -> super rapido!)
    xi = x_low[:, None]
    xj = x_high[None, :]
    denom = xj - xi
    num = (xj - med) - (med - xi)
    with np.errstate(divide="ignore", invalid="ignore"):
        h = np.where(denom != 0, num / denom, 0.0)
    # Convencao de empates (xi == xj == med)
    empates = (denom == 0)
    if np.any(empates):
        # Indices dentro dos valores iguais a mediana
        i_idx, j_idx = np.where(empates)
        # x_low termina com os valores == med; x_high comeca com os valores == med
        n_ties = int(np.sum(x == med))
        first_tie_low = n_low - n_ties
        # Posicao relativa nos empates: p = i - first_tie_low, q = j
        s = (i_idx - first_tie_low) + j_idx
        h[empates] = np.where(s < n_ties - 1, -1.0, np.where(s > n_ties - 1, 1.0, 0.0))
    return float(np.median(h))


def tukey_medcouple_fence(x: np.ndarray) -> dict:
    x = np.asarray(x, dtype=float)
    x = x[~np.isnan(x)]
    mc = medcouple(x)
    q1, q2, q3 = np.percentile(x, [25, 50, 75])
    iqr = q3 - q1
    k = 1.5 * np.exp(3.0 * mc) if mc >= 0 else 1.5 * np.exp(4.0 * mc)
    limite_sup = q3 + k * iqr
    outliers = np.sort(x[x > limite_sup])[::-1]
    return {
        "n": len(x),
        "Q1": q1,
        "Mediana": q2,
        "Q3": q3,
        "IQR": iqr,
        "MC": mc,
        "k": k,
        "limite_sup": limite_sup,
        "n_outliers": len(outliers),
        "outliers": outliers.tolist(),
    }


def serie_semanal(base: pd.DataFrame, limites: list[float]) -> pd.DataFrame:
    s = (
        base.groupby("semana", as_index=False)
            .agg(
                data_inicio=("Data da Chegada", "min"),
                data_fim=("Data da Chegada", "max"),
                n=("espera", "size"),
                media=("espera", "mean"),
                mediana=("espera", "median"),
            )
            .sort_values("semana")
            .reset_index(drop=True)
    )
    s["media_round"] = s["media"].round(2)
    s["estado"] = pd.cut(s["media_round"], bins=limites, labels=ROTULOS, right=False)
    return s


def calcular_matrizes(estados: pd.Series):
    e = pd.Series(estados.astype(str).values)
    atual, prox = e.iloc[:-1].values, e.iloc[1:].values
    freq = pd.crosstab(atual, prox).reindex(index=ROTULOS, columns=ROTULOS, fill_value=0)
    freq.index.name = "estado"
    freq.columns.name = "estado_proximo"
    prob = freq.div(freq.sum(axis=1), axis=0).fillna(0.0)
    return freq, prob


def vetor_estacionario(P: pd.DataFrame) -> np.ndarray:
    w, v = np.linalg.eig(P.values.T)
    idx = int(np.argmax(np.real(w)))
    pi = np.real(v[:, idx])
    return pi / pi.sum()


def teste_markov_permutacao(estados: pd.Series, seed: int = 42, n_perm: int = N_PERM):
    """Teste qui-quadrado por permutacao para propriedade de Markov de 1a ordem."""
    idx_map = {s: i for i, s in enumerate(ROTULOS)}
    z = np.array([idx_map[s] for s in estados.astype(str)])
    a, b, c = z[:-2], z[1:-1], z[2:]
    K = len(ROTULOS)

    nb = np.zeros((K, K), dtype=float)
    np.add.at(nb, (b, c), 1.0)
    lin = nb.sum(axis=1, keepdims=True)
    P = np.divide(nb, lin, out=np.zeros_like(nb), where=lin > 0)

    def calcula_T(a_):
        O = np.zeros((K, K, K), dtype=float)
        np.add.at(O, (a_, b, c), 1.0)
        E = O.sum(axis=2)[:, :, None] * P[None, :, :]
        m = E > 0
        return float(((O[m] - E[m]) ** 2 / E[m]).sum())

    t_obs = calcula_T(a)
    rng = np.random.default_rng(seed)
    grupos = [np.where(b == g)[0] for g in range(K)]
    maiores = 0
    for _ in range(n_perm):
        a_emb = a.copy()
        for g in grupos:
            if len(g) > 1:
                a_emb[g] = rng.permutation(a[g])
        if calcula_T(a_emb) >= t_obs - 1e-12:
            maiores += 1
    p_val = (maiores + 1) / (n_perm + 1)
    return t_obs, p_val


def main() -> None:
    # 1. Leitura da base completa (105 semanas completas: 01/01/2024 a 04/01/2026)
    df = pd.read_csv(ENTRADA, sep=";", decimal=",", encoding="cp1252", usecols=range(18))
    df["Data da Chegada"] = pd.to_datetime(df["Data da Chegada"], dayfirst=True)
    df = df.sort_values("Data da Chegada").reset_index(drop=True)
    df["espera"] = pd.to_numeric(df["Duração (dias)"].astype(str).str.replace(",", "."), errors="coerce")
    df["acucar"] = df["Nomenclatura Simplificada"].astype(str).str.strip().str.lower().str.contains("açúcar|acucar", regex=True)
    df["semana"] = ((df["Data da Chegada"] - INICIO).dt.days // 7) + 1

    # 2. Consolidacao em 1 linha por atracacao unica (ID Atracacao)
    atr = (
        df.groupby("ID Atracação", as_index=False)
          .agg(
              Ano=("Ano", "first"),
              Berço=("Berço", "first"),
              **{"Data da Chegada": ("Data da Chegada", "first")},
              **{"Data da Atracação": ("Data da Atracação", "first")},
              **{"Data da Desatracação": ("Data da Desatracação", "first")},
              semana=("semana", "first"),
              espera=("espera", "first"),
              acucar=("acucar", "any"),
              n_linhas=("espera", "size"),
              n_cargas=("Nomenclatura Simplificada", "nunique"),
              n_bercos=("Berço", "nunique"),
              cargas=("Nomenclatura Simplificada", lambda s: " | ".join(sorted(set(s.astype(str))))),
              perfil_principal=("Perfil da Carga", lambda s: s.value_counts().index[0]),
          )
          .sort_values("Data da Chegada")
          .reset_index(drop=True)
    )

    # Verifica porque a media semanal muda entre linhas e atracacoes unicas
    mult = atr[atr["n_linhas"] > 1]
    simp = atr[atr["n_linhas"] == 1]

    print("=" * 78)
    print("RESUMO DA BASE (105 SEMANAS COMPLETAS: 01/01/2024 a 04/01/2026)")
    print("=" * 78)
    print(f"Registros (linhas de carga) : {len(df)}")
    print(f"Atracacoes unicas (navios)  : {len(atr)}")
    print(f"Semanas completas           : {atr['semana'].nunique()} "
          f"(Semana 105: {atr.loc[atr['semana']==105, 'Data da Chegada'].min().strftime('%d/%m/%Y')} a "
          f"{atr.loc[atr['semana']==105, 'Data da Chegada'].max().strftime('%d/%m/%Y')}, "
          f"{(atr['semana']==105).sum()} atracacoes / {(df['semana']==105).sum()} linhas)")
    print(f"Atracacoes com 1 linha      : {len(simp)} (espera media = {simp['espera'].mean():.2f} d, mediana = {simp['espera'].median():.2f} d)")
    print(f"Atracacoes com >1 linha     : {len(mult)} (espera media = {mult['espera'].mean():.2f} d, mediana = {mult['espera'].median():.2f} d, "
          f"total de linhas = {int(mult['n_linhas'].sum())})")
    print(f"Atracacoes com >1 berco     : {(atr['n_bercos'] > 1).sum()}")
    print("\nTop perfis entre atracacoes com >1 linha:")
    print(mult["perfil_principal"].value_counts().to_string())

    # 3. Analise de outliers (Tukey ajustado pelo medcouple) — Linhas vs Atracacoes Unicas
    print("\n" + "=" * 78)
    print("OUTLIERS (TUKEY AJUSTADO PELO MEDCOUPLE)")
    print("=" * 78)
    out_lin = tukey_medcouple_fence(df["espera"].values)
    out_atr = tukey_medcouple_fence(atr["espera"].values)
    for label, res in [("Por Linha (4.782)", out_lin), ("Por Atracacao Unica (4.277)", out_atr)]:
        print(f"{label:28s}: Q1={res['Q1']:.3f} | Med={res['Mediana']:.2f} | Q3={res['Q3']:.2f} | "
              f"IQR={res['IQR']:.2f} | MC={res['MC']:.4f} | k={res['k']:.2f} | "
              f"LimSup={res['limite_sup']:.2f} d | Outliers={res['n_outliers']} ({[round(v, 2) for v in res['outliers']]})")

    # 4. Series semanais e matrizes de transicao
    # (A) Por linha — limites originais [3.8, 4.5, 5.5, 7.0]
    s_linhas = serie_semanal(df, LIMITES_ORIGINAIS)
    # (B) Por atracacao unica — mesmos limites originais [3.8, 4.5, 5.5, 7.0]
    s_unicas_orig = serie_semanal(atr, LIMITES_ORIGINAIS)
    # (C) Por atracacao unica — limites recalibrados pelos quantis das atracacoes unicas (arredondados a 0,1 d)
    q_u = s_unicas_orig["media_round"].quantile([0.25, 0.50, 0.75, 0.90]).values
    limites_recal = [0.0, round(float(q_u[0]), 1), round(float(q_u[1]), 1), round(float(q_u[2]), 1), round(float(q_u[3]), 1), np.inf]
    s_unicas_recal = serie_semanal(atr, limites_recal)

    print("\n" + "=" * 78)
    print(f"QUANTIS DAS MEDIAS SEMANAIS (ATRACACOES UNICAS): Q1={q_u[0]:.2f}, Med={q_u[1]:.2f}, Q3={q_u[2]:.2f}, P90={q_u[3]:.2f}")
    print(f"Limites recalibrados (0,1 d): {limites_recal[1:-1]}")
    print("=" * 78)

    cenarios = [
        ("linhas_limites_originais", s_linhas, LIMITES_ORIGINAIS),
        ("unicas_limites_originais", s_unicas_orig, LIMITES_ORIGINAIS),
        ("unicas_limites_recalibrados", s_unicas_recal, limites_recal),
    ]

    resultados = {}
    for nome, s, lims in cenarios:
        freq, P = calcular_matrizes(s["estado"])
        pi = vetor_estacionario(P)
        persist = float((s["estado"].values[:-1] == s["estado"].values[1:]).mean())
        autocorr = float(s["media"].autocorr())
        p_seeds = {}
        t_obs = 0.0
        for sd in SEMENTES:
            t_obs, pv = teste_markov_permutacao(s["estado"], seed=sd)
            p_seeds[sd] = round(pv, 4)

        # Salvar CSVs
        freq.to_csv(SAIDA / f"matriz_frequencia_{nome}.csv", sep=";", decimal=",", encoding="utf-8-sig")
        P.round(4).to_csv(SAIDA / f"matriz_P_{nome}.csv", sep=";", decimal=",", encoding="utf-8-sig")

        # Tabela de transicoes
        tr = s[["semana", "data_inicio", "data_fim", "n", "media_round", "estado"]].copy()
        tr["data_inicio"] = tr["data_inicio"].dt.strftime("%d/%m/%Y")
        tr["data_fim"] = tr["data_fim"].dt.strftime("%d/%m/%Y")
        tr["estado_proximo"] = tr["estado"].shift(-1)
        tr = tr.dropna(subset=["estado_proximo"])
        tr.to_csv(SAIDA / f"tabela_transicoes_{nome}.csv", sep=";", decimal=",", index=False, encoding="utf-8-sig")

        resultados[nome] = {
            "limites": lims[1:-1],
            "estados": s["estado"].value_counts().reindex(ROTULOS, fill_value=0).to_dict(),
            "media_sem": float(s["media"].mean()),
            "mediana_sem": float(s["media"].median()),
            "min_sem": float(s["media"].min()),
            "max_sem": float(s["media"].max()),
            "persist": persist,
            "autocorr": autocorr,
            "pi": np.round(pi, 4).tolist(),
            "T_obs": round(t_obs, 2),
            "p_seeds": p_seeds,
            "freq": freq,
            "P": P,
        }

        print(f"\n### {nome.upper()} (limites={lims[1:-1]})")
        print(f"Estados (semanas) : {resultados[nome]['estados']}")
        print(f"Espera semanal    : media={s['media'].mean():.2f} d | mediana={s['media'].median():.2f} d | "
              f"min={s['media'].min():.2f} d | max={s['media'].max():.2f} d | autocorr(1)={autocorr:.3f}")
        print(f"Persistencia      : {persist:.3f}")
        print(f"Vetor pi          : {[round(v, 4) for v in pi]}")
        print(f"Teste Markov (1a) : T_obs={t_obs:.2f} | p por semente={p_seeds}")
        print("\nMatriz de Frequencia:")
        print(freq.to_string())
        print("\nMatriz de Probabilidade P:")
        print(P.round(4).to_string())

    # 5. Comparacao semana a semana (Linhas vs Unicas)
    comp = s_linhas[["semana", "data_inicio", "data_fim", "n", "media_round", "estado"]].merge(
        s_unicas_orig[["semana", "n", "media_round", "estado"]],
        on="semana",
        suffixes=("_linhas", "_unicas_orig"),
    ).merge(
        s_unicas_recal[["semana", "estado"]].rename(columns={"estado": "estado_unicas_recal"}),
        on="semana",
    )
    comp["dif_media"] = (comp["media_round_unicas_orig"] - comp["media_round_linhas"]).round(2)
    comp["mudou_orig"] = comp["estado_linhas"] != comp["estado_unicas_orig"]
    comp["mudou_recal"] = comp["estado_linhas"] != comp["estado_unicas_recal"]
    comp["data_inicio"] = comp["data_inicio"].dt.strftime("%d/%m/%Y")
    comp["data_fim"] = comp["data_fim"].dt.strftime("%d/%m/%Y")
    comp.to_csv(SAIDA / "comparacao_semanal_linhas_x_unicas.csv", sep=";", decimal=",", index=False, encoding="utf-8-sig")

    dif_P_orig = (resultados["unicas_limites_originais"]["P"] - resultados["linhas_limites_originais"]["P"]).abs()
    dif_P_recal = (resultados["unicas_limites_recalibrados"]["P"] - resultados["linhas_limites_originais"]["P"]).abs()
    print("\n" + "=" * 78)
    print("COMPARACAO LINHAS vs ATRACACOES UNICAS")
    print("=" * 78)
    print(f"Semanas que mudaram de estado (mesmos limites 3,8/4,5/5,5/7,0): {int(comp['mudou_orig'].sum())} de {len(comp)}")
    print(f"  Diferenca absoluta media em P: {dif_P_orig.values.mean():.4f} | maxima: {dif_P_orig.values.max():.4f}")
    print(f"Semanas que mudaram de estado (limites recalibrados {limites_recal[1:-1]}): {int(comp['mudou_recal'].sum())} de {len(comp)}")
    print(f"  Diferenca absoluta media em P: {dif_P_recal.values.mean():.4f} | maxima: {dif_P_recal.values.max():.4f}")

    # 6. Acucar: proporcao por atracacao vs linha + cauda longa + regra Acucar x Resto
    print("\n" + "=" * 78)
    print("ACUCAR (REGRA POR ATRACACAO UNICA vs POR LINHA)")
    print("=" * 78)
    tot_atr = len(atr)
    n_ac_atr = int(atr["acucar"].sum())
    n_re_atr = tot_atr - n_ac_atr
    mistas_ac = atr[atr["acucar"] & (atr["n_cargas"] > 1)]
    tot_lin = len(df)
    n_ac_lin = int(df["acucar"].sum())

    print(f"Atracacoes unicas : {tot_atr} | Acucar: {n_ac_atr} ({n_ac_atr/tot_atr:.2%}) | "
          f"Resto (sem nenhuma linha de acucar): {n_re_atr} ({n_re_atr/tot_atr:.2%})")
    print(f"  -> Destas {n_ac_atr} de Acucar, {len(mistas_ac)} levaram Acucar + outra carga (classificadas em Acucar)")
    print(f"Linhas de carga   : {tot_lin} | Acucar: {n_ac_lin} ({n_ac_lin/tot_lin:.2%})")

    if len(mistas_ac) > 0:
        print("\nDetalhamento das atracacoes mistas com acucar:")
        print(mistas_ac[["ID Atracação", "Data da Chegada", "espera", "n_linhas", "cargas"]].to_string(index=False))

    cauda_rows = []
    for pct in (90, 95, 99):
        c_atr = float(np.percentile(atr["espera"], pct))
        sub_atr = atr[atr["espera"] > c_atr]
        p_atr = float(sub_atr["acucar"].mean())

        c_lin = float(np.percentile(df["espera"], pct))
        sub_lin = df[df["espera"] > c_lin]
        p_lin = float(sub_lin["acucar"].mean())

        cauda_rows.append({
            "Percentil": f"P{pct}",
            "Corte_Atracacao_d": round(c_atr, 2),
            "N_Cauda_Atracacao": len(sub_atr),
            "N_Acucar_Atracacao": int(sub_atr["acucar"].sum()),
            "Prop_Acucar_Atracacao": round(p_atr, 4),
            "Razao_Atracacao": round(p_atr / (n_ac_atr / tot_atr), 2),
            "Corte_Linha_d": round(c_lin, 2),
            "N_Cauda_Linha": len(sub_lin),
            "N_Acucar_Linha": int(sub_lin["acucar"].sum()),
            "Prop_Acucar_Linha": round(p_lin, 4),
            "Razao_Linha": round(p_lin / (n_ac_lin / tot_lin), 2),
        })
    df_cauda = pd.DataFrame(cauda_rows)
    df_cauda.to_csv(SAIDA / "acucar_na_cauda_atracacao_x_linha.csv", sep=";", decimal=",", index=False, encoding="utf-8-sig")
    print("\nConcentracao do Acucar na Cauda Longa:")
    print(df_cauda.to_string(index=False))

    # Espera Acucar x Resto por atracacao
    print("\nEspera individual por atracacao (Acucar vs Resto):")
    print(
        atr.groupby("acucar")["espera"]
           .agg(N="count", Media="mean", Mediana="median", Q1=lambda s: s.quantile(0.25), Q3=lambda s: s.quantile(0.75))
           .round(2)
           .rename(index={True: "Acucar (incl. 14 mistos)", False: "Resto (sem acucar)"})
           .to_string()
    )

    # Distribuicao de estados por ano (2024 vs 2025/jan26)
    s_ano = s_unicas_recal.copy()
    s_ano["ano_inicio"] = s_ano["data_inicio"].dt.year
    print("\nSemanas por estado em cada ano (Unicas — limites recalibrados):")
    print(pd.crosstab(s_ano["ano_inicio"], s_ano["estado"]).to_string())

    s_ano_orig = s_unicas_orig.copy()
    s_ano_orig["ano_inicio"] = s_ano_orig["data_inicio"].dt.year
    print("\nSemanas por estado em cada ano (Unicas — limites originais):")
    print(pd.crosstab(s_ano_orig["ano_inicio"], s_ano_orig["estado"]).to_string())

    # Salvar base consolidada de atracacoes unicas e proporcao semanal de acucar
    atr_export = atr.copy()
    atr_export["Data da Chegada"] = atr_export["Data da Chegada"].dt.strftime("%d/%m/%Y %H:%M")
    atr_export.to_csv(SAIDA / "atracoes_unicas_105sem.csv", sep=";", decimal=",", index=False, encoding="utf-8-sig")

    prop_sem = (
        atr.groupby("semana", as_index=False)
           .agg(n_atracacoes=("espera", "size"), n_acucar=("acucar", "sum"), espera_media=("espera", "mean"))
    )
    prop_sem["prop_acucar"] = (prop_sem["n_acucar"] / prop_sem["n_atracacoes"]).round(4)
    prop_sem["espera_media"] = prop_sem["espera_media"].round(2)
    prop_sem.to_csv(SAIDA / "proporcao_acucar_semanal_atracacoes.csv", sep=";", decimal=",", index=False, encoding="utf-8-sig")

    print(f"\nArquivos gerados com sucesso em: {SAIDA}")


if __name__ == "__main__":
    main()
