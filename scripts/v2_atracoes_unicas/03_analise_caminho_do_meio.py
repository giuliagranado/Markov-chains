"""
Executa o estudo "Caminho do Meio" (Passos 1 a 5 + Avaliação Preditiva
Treino/Teste Cronológico) sobre o arquivo:
  data/dados_filtrados/v2_atracoes_unicas/00_Analise_Exploratoria_com_Berco.csv

Regras metodológicas adotadas (105 semanas completas: 01/01/2024 a 04/01/2026):
  1. Unidade de espera semanal e matriz geral: ATRACAÇÃO ÚNICA (`ID Atracação`,
     n = 4.277), pois o tempo de espera é uma propriedade do navio, não da carga.
  2. Faixas de estado recalibradas pelos quantis das médias semanais por
     atracação única (Q1=4,06 | Med=4,82 | Q3=5,76 | P90=7,02):
     s0: [0,0; 4,1) | s1: [4,1; 4,8) | s2: [4,8; 5,8) | s3: [5,8; 7,0) | s4: [7,0; inf)
  3. Proporção de açúcar e regra Açúcar × Resto:
     - "Açúcar": toda atracação única que contenha AO MENOS 1 linha de Açúcar
       (662 atracações = 15,5%, incluindo 14 navios mistos com açúcar + outra carga).
     - "Resto": exclusivamente atracações sem nenhuma linha de Açúcar (3.615 = 84,5%).
  4. Análise descritiva por tipo de carga individual (Passo 1): conta atracações
     por carga e registra também o total de linhas de carga (4.782), deixando
     explícito que navios multicarga aparecem em cada carga transportada.

Gera CSVs em:
  data/dados_filtrados/v2_atracoes_unicas/analise_caminho_do_meio/
Gera gráfico em:
  results/grafico_caminho_do_meio.png
"""

import math
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

REPO_ROOT = Path(__file__).resolve().parents[2]
CSV_PATH = REPO_ROOT / "data" / "dados_filtrados" / "v2_atracoes_unicas" / "00_Analise_Exploratoria_com_Berco.csv"
OUT_DIR = REPO_ROOT / "data" / "dados_filtrados" / "v2_atracoes_unicas" / "analise_caminho_do_meio"
RESULTS_DIR = REPO_ROOT / "results"
OUT_DIR.mkdir(parents=True, exist_ok=True)
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

LIMITES = [0.0, 4.1, 4.8, 5.8, 7.0, np.inf]
ROTULOS = ["s0", "s1", "s2", "s3", "s4"]


# =============================================================================
# Funções estatísticas (sem dependência externa de scipy/sklearn)
# =============================================================================
def _gammaincc(a: float, x: float) -> float:
    if x <= 0:
        return 1.0
    if x < a + 1.0:
        ap = a
        s = 1.0 / a
        delta = s
        for _ in range(500):
            ap += 1.0
            delta *= x / ap
            s += delta
            if abs(delta) < abs(s) * 1e-14:
                break
        p = s * math.exp(-x + a * math.log(x) - math.lgamma(a))
        return max(0.0, min(1.0, 1.0 - p))
    b = x + 1.0 - a
    c = 1e30
    d = 1.0 / b
    h = d
    for i in range(1, 500):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < 1e-30:
            d = 1e-30
        c = b + an / c
        if abs(c) < 1e-30:
            c = 1e-30
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-14:
            break
    q = math.exp(-x + a * math.log(x) - math.lgamma(a)) * h
    return max(0.0, min(1.0, q))


def chi2_contingency_2xk(obs):
    obs = np.asarray(obs, dtype=float)
    obs = obs[:, obs.sum(axis=0) > 0]
    n = obs.sum()
    exp = (obs.sum(axis=1, keepdims=True) @ obs.sum(axis=0, keepdims=True)) / n
    stat = float(np.sum((obs - exp) ** 2 / exp))
    df = (obs.shape[0] - 1) * (obs.shape[1] - 1)
    pval = _gammaincc(df / 2.0, stat / 2.0)
    cramers_v = math.sqrt(stat / (n * min(obs.shape[0] - 1, obs.shape[1] - 1)))
    return stat, df, pval, cramers_v


def permutation_chi2_pval(obs, n_perm: int = 10000, seed: int = 42) -> float:
    obs = np.asarray(obs, dtype=int)
    obs = obs[:, obs.sum(axis=0) > 0]
    stat_obs, _, _, _ = chi2_contingency_2xk(obs)
    n0 = int(obs[0].sum())
    col_sums = obs.sum(axis=0).astype(float)
    n = float(obs.sum())
    n1 = n - n0
    exp0 = n0 * col_sums / n
    exp1 = n1 * col_sums / n
    labels = np.repeat(np.arange(obs.shape[1]), obs.sum(axis=0))
    rng = np.random.default_rng(seed)
    count_ge = 0
    for _ in range(n_perm):
        perm = rng.permutation(labels)
        c0 = np.bincount(perm[:n0], minlength=obs.shape[1]).astype(float)
        c1 = col_sums - c0
        st = float(np.sum((c0 - exp0) ** 2 / exp0 + (c1 - exp1) ** 2 / exp1))
        if st >= stat_obs - 1e-12:
            count_ge += 1
    return (count_ge + 1) / (n_perm + 1)


def mann_whitney_u(x, y):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    n1, n2 = len(x), len(y)
    combined = np.concatenate([x, y])
    ranks = pd.Series(combined).rank(method="average").to_numpy()
    u1 = ranks[:n1].sum() - n1 * (n1 + 1) / 2.0
    mu = n1 * n2 / 2.0
    _, counts = np.unique(combined, return_counts=True)
    tie_term = np.sum(counts**3 - counts)
    n = n1 + n2
    sigma = math.sqrt((n1 * n2 / 12.0) * ((n + 1) - tie_term / (n * (n - 1))))
    z = (u1 - mu) / sigma
    pval = math.erfc(abs(z) / math.sqrt(2.0))
    return u1, z, pval


def to_state(series):
    return pd.cut(series, bins=LIMITES, labels=ROTULOS, right=False)


def map_grupo(row) -> str:
    if row["Nomenclatura Simplificada"] == "Açúcar":
        return "Açúcar"
    if row["Perfil da Carga"] == "Granel Sólido":
        return "Granel Sólido (sem Açúcar)"
    if row["Perfil da Carga"] == "Granel Líquido e Gasoso":
        return "Granel Líquido e Gasoso"
    return "Carga Geral e Outros"


def fit_markov(y_t, y_t1, alpha: float = 0.5):
    counts = np.zeros((5, 5), dtype=float)
    for a, b in zip(y_t, y_t1):
        if a >= 0 and b >= 0:
            counts[a, b] += 1.0
    return (counts + alpha) / (counts.sum(axis=1, keepdims=True) + 5 * alpha)


def fit_multinomial_logit(X_train, y_train, reg: float = 2.0, lr: float = 0.1, n_iter: int = 3000):
    n, d = X_train.shape
    W = np.zeros((d, 5), dtype=float)
    b = np.zeros(5, dtype=float)
    Y = np.eye(5)[y_train]
    for _ in range(n_iter):
        logits = X_train @ W + b
        logits -= logits.max(axis=1, keepdims=True)
        P = np.exp(logits)
        P /= P.sum(axis=1, keepdims=True)
        diff = (P - Y) / n
        W -= lr * (X_train.T @ diff + (reg / n) * W)
        b -= lr * diff.sum(axis=0)
    return W, b


def predict_multinomial_logit(X, W, b):
    logits = X @ W + b
    logits -= logits.max(axis=1, keepdims=True)
    P = np.exp(logits)
    P /= P.sum(axis=1, keepdims=True)
    return P


def evaluate_preds(y_true, P_pred):
    y_pred = P_pred.argmax(axis=1)
    acc = float(np.mean(y_pred == y_true))
    mae_ord = float(np.mean(np.abs(y_pred - y_true)))
    f1s = []
    for k in range(5):
        tp = np.sum((y_true == k) & (y_pred == k))
        fp = np.sum((y_true != k) & (y_pred == k))
        fn = np.sum((y_true == k) & (y_pred != k))
        if (tp + fn) > 0:
            denom = 2 * tp + fp + fn
            f1s.append(2 * tp / denom if denom > 0 else 0.0)
    macro_f1 = float(np.mean(f1s))
    Y_oh = np.eye(5)[y_true]
    brier = float(np.mean(np.sum((P_pred - Y_oh) ** 2, axis=1)))
    logloss = float(-np.mean(np.log(np.clip(P_pred[np.arange(len(y_true)), y_true], 1e-12, 1.0))))
    return {"Acc": acc, "MacroF1": macro_f1, "MAE_ord": mae_ord, "Brier": brier, "LogLoss": logloss}


def main() -> None:
    df = pd.read_csv(CSV_PATH, sep=";", decimal=",", encoding="cp1252", usecols=range(18))
    df["Data da Chegada"] = pd.to_datetime(df["Data da Chegada"], dayfirst=True)
    df = df.sort_values("Data da Chegada").reset_index(drop=True)

    primeira_data = pd.to_datetime("01/01/2024", dayfirst=True)
    df["numero_semana"] = ((df["Data da Chegada"] - primeira_data).dt.days // 7) + 1
    all_weeks = np.arange(1, df["numero_semana"].max() + 1)
    n_semanas = len(all_weeks)

    w105 = df[df["numero_semana"] == 105]
    print(f"Base carregada: {len(df)} linhas | {df['ID Atracação'].nunique()} navios únicos | {n_semanas} semanas")
    print(f"Semana 105: {w105['Data da Chegada'].min()} a {w105['Data da Chegada'].max()} | {len(w105)} linhas | {w105['ID Atracação'].nunique()} navios únicos | espera média {w105['Duração (dias)'].mean():.2f} d")

    # -------------------------------------------------------------------------
    # PASSO 1: Tabela por tipo de carga
    # -------------------------------------------------------------------------
    p1_rows = []
    for carga, grp in df.groupby("Nomenclatura Simplificada"):
        grp_nav = grp.drop_duplicates("ID Atracação")
        sem_nav = grp_nav.groupby("numero_semana")["ID Atracação"].nunique()
        sem_vazias = n_semanas - len(sem_nav)
        nav_sem = len(grp_nav) / n_semanas
        viavel = "Sim (>=5/sem)" if nav_sem >= 5 else ("Limítrofe (3-5/sem)" if nav_sem >= 3 else "Não (<3/sem)")
        p1_rows.append({
            "Nomenclatura Simplificada": carga,
            "Total_Atracoes_com_Carga": len(grp_nav),
            "Total_Linhas_Carga": len(grp),
            "Navios_por_Semana": round(nav_sem, 2),
            "Semanas_Sem_Navio": sem_vazias,
            "Pct_Semanas_Vazias": round(100 * sem_vazias / n_semanas, 1),
            "Espera_Media_dias": round(grp_nav["Duração (dias)"].mean(), 2),
            "Espera_Mediana_dias": round(grp_nav["Duração (dias)"].median(), 2),
            "Perfil_Predominante": grp["Perfil da Carga"].value_counts().index[0],
            "Viavel_Matriz_Propria": viavel,
        })
    df_p1 = pd.DataFrame(p1_rows).sort_values("Total_Atracoes_com_Carga", ascending=False).reset_index(drop=True)
    df_p1.to_csv(OUT_DIR / "passo1_por_tipo_carga.csv", sep=";", decimal=",", index=False, encoding="utf-8-sig")

    # -------------------------------------------------------------------------
    # PASSO 2: Agrupamento por lógica operacional
    # -------------------------------------------------------------------------
    df["Grupo_Carga"] = df.apply(map_grupo, axis=1)
    df_map = (
        df.groupby(["Grupo_Carga", "Nomenclatura Simplificada", "Perfil da Carga"], as_index=False)
          .agg(
              Total_Navios=("ID Atracação", "nunique"),
              Total_Registros=("ID Atracação", "count"),
              Espera_Media_dias=("Duração (dias)", "mean"),
              Berco_Principal=("Berço", lambda s: s.value_counts().index[0]),
          )
          .sort_values(["Grupo_Carga", "Total_Navios"], ascending=[True, False])
    )
    df_map["Espera_Media_dias"] = df_map["Espera_Media_dias"].round(2)
    df_map.to_csv(OUT_DIR / "passo2_mapeamento_grupos.csv", sep=";", decimal=",", index=False, encoding="utf-8-sig")

    print("\n=== PASSO 2: 4 GRUPOS OPERACIONAIS ===")
    for g in ["Açúcar", "Granel Sólido (sem Açúcar)", "Granel Líquido e Gasoso", "Carga Geral e Outros"]:
        sub = df[df["Grupo_Carga"] == g].drop_duplicates("ID Atracação")
        sg = sub.groupby("numero_semana")["Duração (dias)"].mean().reindex(all_weeks)
        st = dict(to_state(sg.round(2)).value_counts().reindex(ROTULOS, fill_value=0).astype(int))
        print(f"  {g:28s} | navios={len(sub):4d} ({len(sub)/n_semanas:5.2f}/sem) | vazias={sg.isna().sum():2d} | espera={sub['Duração (dias)'].mean():.2f}d | estados={st}")

    # -------------------------------------------------------------------------
    # PASSO 3: Açúcar × Resto (semanal, mesmas faixas)
    # -------------------------------------------------------------------------
    df_ac = df[df["Nomenclatura Simplificada"] == "Açúcar"].drop_duplicates("ID Atracação")
    ac_ids = set(df_ac["ID Atracação"])
    df_re = df[~df["ID Atracação"].isin(ac_ids)].drop_duplicates("ID Atracação")
    df_all_u = df.drop_duplicates("ID Atracação")

    # Espera semanal geral calculada sobre ATRACAÇÕES ÚNICAS (consistente com Açúcar e Resto)
    sem = pd.DataFrame({"numero_semana": all_weeks})
    sem = sem.merge(
        df_all_u.groupby("numero_semana", as_index=False).agg(
            data_inicio=("Data da Chegada", "min"),
            data_fim=("Data da Chegada", "max"),
            espera_geral=("Duração (dias)", "mean"),
            qtd_navios_unicos=("ID Atracação", "nunique"),
        ), on="numero_semana", how="left"
    ).merge(
        df.groupby("numero_semana", as_index=False).agg(qtd_linhas=("Duração (dias)", "count")),
        on="numero_semana", how="left"
    ).merge(
        df_ac.groupby("numero_semana", as_index=False).agg(
            qtd_acucar=("ID Atracação", "nunique"),
            espera_acucar=("Duração (dias)", "mean"),
        ), on="numero_semana", how="left"
    ).merge(
        df_re.groupby("numero_semana", as_index=False).agg(
            qtd_resto=("ID Atracação", "nunique"),
            espera_resto=("Duração (dias)", "mean"),
        ), on="numero_semana", how="left"
    )
    sem["qtd_acucar"] = sem["qtd_acucar"].fillna(0).astype(int)
    sem["qtd_resto"] = sem["qtd_resto"].fillna(0).astype(int)
    sem["prop_acucar"] = (sem["qtd_acucar"] / sem["qtd_navios_unicos"]).round(4)
    sem["espera_geral"] = sem["espera_geral"].round(2)
    sem["espera_acucar"] = sem["espera_acucar"].round(2)
    sem["espera_resto"] = sem["espera_resto"].round(2)
    sem["estado_geral"] = to_state(sem["espera_geral"])
    sem["estado_acucar"] = to_state(sem["espera_acucar"])
    sem["estado_resto"] = to_state(sem["espera_resto"])

    sem_export = sem.copy()
    sem_export["data_inicio"] = sem_export["data_inicio"].dt.strftime("%d/%m/%Y")
    sem_export["data_fim"] = sem_export["data_fim"].dt.strftime("%d/%m/%Y")
    sem_export.to_csv(OUT_DIR / "passo3_acucar_vs_resto_semanal.csv", sep=";", decimal=",", index=False, encoding="utf-8-sig")

    dist_ac = sem["estado_acucar"].value_counts().reindex(ROTULOS, fill_value=0)
    dist_re = sem["estado_resto"].value_counts().reindex(ROTULOS, fill_value=0)
    dist_ge = sem["estado_geral"].value_counts().reindex(ROTULOS, fill_value=0)

    chi2_stat, chi2_df, chi2_p, cramers_v = chi2_contingency_2xk(np.vstack([dist_ac.values, dist_re.values]))
    perm_p = permutation_chi2_pval(np.vstack([dist_ac.values, dist_re.values]))
    u_stat, u_z, u_p = mann_whitney_u(sem["espera_acucar"].dropna(), sem["espera_resto"].dropna())

    print("\n=== PASSO 3: AÇÚCAR × RESTO ===")
    print(f"Espera semanal média — Açúcar: {sem['espera_acucar'].mean():.2f} d | Resto: {sem['espera_resto'].mean():.2f} d | Geral: {sem['espera_geral'].mean():.2f} d")
    print(f"Distribuição Geral : {dict(dist_ge.astype(int))}")
    print(f"Distribuição Açúcar: {dict(dist_ac.astype(int))}")
    print(f"Distribuição Resto : {dict(dist_re.astype(int))}")
    print(f"Qui-quadrado: chi2={chi2_stat:.2f}, gl={chi2_df}, p={chi2_p:.3e} (perm p={perm_p:.4f}), V={cramers_v:.3f}")
    print(f"Mann-Whitney U: z={u_z:.2f}, p={u_p:.3e}")

    def save_matrix(series, fname):
        s_t = series.iloc[:-1].reset_index(drop=True)
        s_t1 = series.iloc[1:].reset_index(drop=True)
        valid = s_t.notna() & s_t1.notna()
        fq = pd.crosstab(s_t[valid], s_t1[valid]).reindex(index=ROTULOS, columns=ROTULOS, fill_value=0)
        pr = fq.div(fq.sum(axis=1), axis=0).fillna(0).round(4)
        pr.to_csv(OUT_DIR / fname, sep=";", decimal=",", encoding="utf-8-sig")

    save_matrix(sem["estado_geral"], "matriz_P_geral.csv")
    save_matrix(sem["estado_acucar"], "matriz_P_acucar.csv")
    save_matrix(sem["estado_resto"], "matriz_P_resto.csv")

    # -------------------------------------------------------------------------
    # AVALIAÇÃO PREDITIVA: Treino/Teste Cronológico
    # -------------------------------------------------------------------------
    trans = pd.DataFrame({
        "sem_t": sem["numero_semana"].iloc[:-1].values,
        "y_t": sem["estado_geral"].iloc[:-1].cat.codes.values,
        "y_t1": sem["estado_geral"].iloc[1:].cat.codes.values,
        "prop_acucar_t": sem["prop_acucar"].iloc[:-1].values,
        "s_acucar_t": sem["estado_acucar"].iloc[:-1].cat.codes.values,
        "s_acucar_t1": sem["estado_acucar"].iloc[1:].cat.codes.values,
        "s_resto_t": sem["estado_resto"].iloc[:-1].cat.codes.values,
        "s_resto_t1": sem["estado_resto"].iloc[1:].cat.codes.values,
        "esp_acucar_t": sem["espera_acucar"].iloc[:-1].values,
        "esp_resto_t": sem["espera_resto"].iloc[:-1].values,
    })

    all_eval_rows = []
    brier_by_split = {}

    for split_name, cutoff in [
        ("2024->2025 (50/50)", 52),
        ("70/30 (sem 74-104)", 73),
        ("80/20 (sem 84-104)", 83),
    ]:
        tr = trans[trans["sem_t"] <= cutoff]
        te = trans[trans["sem_t"] > cutoff]
        y_tr_t, y_tr_t1 = tr["y_t"].values, tr["y_t1"].values
        y_te_t, y_te_t1 = te["y_t"].values, te["y_t1"].values

        # 0. Persistência
        P_pers = np.full((len(te), 5), 0.01)
        for i, st in enumerate(y_te_t):
            P_pers[i, st] = 0.96

        # 1. Cadeia Única
        M_base = fit_markov(y_tr_t, y_tr_t1, alpha=0.5)
        P_m1 = M_base[y_te_t]

        # 2A. Cadeia Única + Prop. Açúcar (Logit Multinomial)
        mu_p = tr["prop_acucar_t"].mean()
        sd_p = tr["prop_acucar_t"].std() + 1e-12
        X_tr = np.hstack([np.eye(5)[y_tr_t], ((tr["prop_acucar_t"].values - mu_p) / sd_p)[:, None]])
        X_te = np.hstack([np.eye(5)[y_te_t], ((te["prop_acucar_t"].values - mu_p) / sd_p)[:, None]])
        W, b = fit_multinomial_logit(X_tr, y_tr_t1, reg=2.0, lr=0.1, n_iter=3000)
        P_m2a = predict_multinomial_logit(X_te, W, b)

        # 2B. Regime Açúcar (2 matrizes: alta vs baixa)
        med_p = tr["prop_acucar_t"].median()
        mask_hi_tr = tr["prop_acucar_t"].values >= med_p
        M_hi = fit_markov(y_tr_t[mask_hi_tr], y_tr_t1[mask_hi_tr], alpha=0.5)
        M_lo = fit_markov(y_tr_t[~mask_hi_tr], y_tr_t1[~mask_hi_tr], alpha=0.5)
        mask_hi_te = te["prop_acucar_t"].values >= med_p
        P_m2b = np.where(mask_hi_te[:, None], M_hi[y_te_t], M_lo[y_te_t])

        # 2C. Matrizes separadas (Açúcar + Resto)
        M_ac = fit_markov(tr["s_acucar_t"].values, tr["s_acucar_t1"].values, alpha=0.5)
        M_re = fit_markov(tr["s_resto_t"].values, tr["s_resto_t1"].values, alpha=0.5)
        mean_ac = np.array([
            tr.loc[tr["s_acucar_t"] == k, "esp_acucar_t"].mean()
            if (tr["s_acucar_t"] == k).any() else np.nanmean(tr["esp_acucar_t"])
            for k in range(5)
        ])
        mean_re = np.array([
            tr.loc[tr["s_resto_t"] == k, "esp_resto_t"].mean()
            if (tr["s_resto_t"] == k).any() else np.nanmean(tr["esp_resto_t"])
            for k in range(5)
        ])
        P_m2c = np.zeros((len(te), 5))
        for i in range(len(te)):
            sa, sr = te["s_acucar_t"].iloc[i], te["s_resto_t"].iloc[i]
            p_ac = te["prop_acucar_t"].iloc[i]
            pa_n = M_ac[sa] if sa >= 0 else np.ones(5) / 5.0
            pr_n = M_re[sr] if sr >= 0 else np.ones(5) / 5.0
            for ka in range(5):
                for kr in range(5):
                    esp_c = p_ac * mean_ac[ka] + (1.0 - p_ac) * mean_re[kr]
                    st_c = int(pd.cut([esp_c], bins=LIMITES, labels=False, right=False)[0])
                    P_m2c[i, st_c] += pa_n[ka] * pr_n[kr]

        brier_by_split[split_name] = {}
        for mname, P in [
            ("0. Persistência", P_pers),
            ("1. Cadeia Única", P_m1),
            ("2A. Única + Prop. Açúcar", P_m2a),
            ("2B. Regime Açúcar (2 mat.)", P_m2b),
            ("2C. Matrizes Separadas", P_m2c),
        ]:
            ev = evaluate_preds(y_te_t1, P)
            brier_by_split[split_name][mname] = ev["Brier"]
            all_eval_rows.append({"Split": split_name, "Treino": len(tr), "Teste": len(te), "Modelo": mname, **{k: round(v, 3) for k, v in ev.items()}})

    df_eval = pd.DataFrame(all_eval_rows)
    df_eval.to_csv(OUT_DIR / "previsao_comparacao_modelos.csv", sep=";", decimal=",", index=False, encoding="utf-8-sig")
    print("\n=== PREVISÃO (TREINO/TESTE CRONOLÓGICO) ===")
    print(df_eval.to_string(index=False))

    # -------------------------------------------------------------------------
    # GRÁFICO COMPARATIVO (3 PAINÉIS)
    # -------------------------------------------------------------------------
    plt.rcParams["figure.dpi"] = 140
    fig, axes = plt.subplots(1, 3, figsize=(17, 5))

    ax = axes[0]
    x = np.arange(5)
    w = 0.26
    d_ger = 100 * dist_ge.values / dist_ge.sum()
    d_acu = 100 * dist_ac.values / dist_ac.sum()
    d_res = 100 * dist_re.values / dist_re.sum()
    ax.bar(x - w, d_acu, width=w, label=f"Açúcar (n={int(dist_ac.sum())} sem)", color="#D95F02")
    ax.bar(x,     d_res, width=w, label=f"Resto (n={int(dist_re.sum())} sem)", color="#1B9E77")
    ax.bar(x + w, d_ger, width=w, label=f"Geral (n={int(dist_ge.sum())} sem)", color="#7570B3", alpha=0.85)
    ax.set_xticks(x)
    ax.set_xticklabels(["s0\n<4,1d", "s1\n4,1-4,8", "s2\n4,8-5,8", "s3\n5,8-7,0", "s4\n≥7,0d"])
    ax.set_ylabel("% de semanas")
    ax.set_title(f"A. Distribuição de Estados\n(χ² = {chi2_stat:.2f}; p = {chi2_p:.1e}; V = {cramers_v:.2f})")
    ax.legend(fontsize=8.5, frameon=False)
    ax.grid(axis="y", alpha=0.3)

    ax = axes[1]
    ax.plot(sem["numero_semana"], sem["espera_acucar"], color="#D95F02", alpha=0.85, lw=1.4, label=f"Açúcar (média {sem['espera_acucar'].mean():.2f} d)")
    ax.plot(sem["numero_semana"], sem["espera_resto"], color="#1B9E77", alpha=0.9, lw=1.4, label=f"Resto (média {sem['espera_resto'].mean():.2f} d)")
    ax.plot(sem["numero_semana"], sem["espera_geral"], color="#333333", alpha=0.65, lw=1.0, ls="--", label=f"Geral (média {sem['espera_geral'].mean():.2f} d)")
    for lim in [4.1, 4.8, 5.8, 7.0]:
        ax.axhline(lim, color="gray", ls=":", lw=0.8, alpha=0.6)
    ax.axvline(52.5, color="black", ls="-.", lw=0.9, alpha=0.5)
    ax.set_xlabel("Semana (1 = jan/2024 ... 105 = 04/jan/2026)")
    ax.set_ylabel("Espera média semanal (dias)")
    ax.set_title("B. Espera Semanal: Açúcar vs. Resto")
    ax.legend(fontsize=8, frameon=False, loc="upper right")
    ax.grid(alpha=0.25)

    ax = axes[2]
    splits = list(brier_by_split.keys())
    xs = np.arange(len(splits))
    wb = 0.19
    for offset, (mname, col) in zip(
        [-1.5 * wb, -0.5 * wb, 0.5 * wb, 1.5 * wb],
        [
            ("1. Cadeia Única", "#7570B3"),
            ("2A. Única + Prop. Açúcar", "#1B9E77"),
            ("2B. Regime Açúcar (2 mat.)", "#E6AB02"),
            ("2C. Matrizes Separadas", "#D95F02"),
        ],
    ):
        vals = [brier_by_split[s][mname] for s in splits]
        ax.bar(xs + offset, vals, width=wb, label=mname, color=col)
    ax.set_xticks(xs)
    ax.set_xticklabels(["2024→2025\n(50/50)", "70/30\n(sem 74-104)", "80/20\n(sem 84-104)"])
    ax.set_ylabel("Brier Score (menor = melhor)")
    ax.set_ylim(0.55, 1.00)
    ax.set_title("C. Previsão (Treino/Teste Cronológico)")
    ax.legend(fontsize=8, frameon=False, loc="upper right")
    ax.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    plt.savefig(RESULTS_DIR / "grafico_caminho_do_meio.png", bbox_inches="tight")
    plt.close()
    print(f"\nCSVs atualizados em: {OUT_DIR}")
    print(f"Gráfico atualizado em: {RESULTS_DIR / 'grafico_caminho_do_meio.png'}")


if __name__ == "__main__":
    main()
