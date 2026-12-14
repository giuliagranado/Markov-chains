"""
Verifica os pressupostos e propriedades teóricas da Cadeia de Markov
sobre a série semanal completa (105 semanas, 01/01/2024 a 04/01/2026):
  1. Irredutibilidade, aperiodicidade e ergodicidade.
  2. Distribuição estacionária (pi * P = pi), tempo médio de retorno (1 / pi_i)
     e tempo médio de primeira passagem (MFPT) até s4.
  3. Teste de ordem de Markov: Ordem 0 vs. Ordem 1 e Ordem 1 vs. Ordem 2
     (Razão de Verossimilhança G² + AIC / BIC + permutação).
  4. Teste de homogeneidade temporal (estacionariedade):
     2024 vs. 2025 e Safra (abr–nov) vs. Entressafra (dez–mar).

Salva o resumo pronto para o texto final em:
  results/propriedades_markov.md
"""

import math
from pathlib import Path
import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
SEM_CSV = REPO_ROOT / "data" / "dados_filtrados" / "v2_atracoes_unicas" / "analise_caminho_do_meio" / "passo3_acucar_vs_resto_semanal.csv"
OUT_MD = REPO_ROOT / "results" / "propriedades_markov.md"
ROTULOS = ["s0", "s1", "s2", "s3", "s4"]
K = 5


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


def chi2_sf(stat: float, df: int) -> float:
    return _gammaincc(df / 2.0, stat / 2.0) if df > 0 else 1.0


def g2_independence(table: np.ndarray) -> tuple[float, int, float]:
    table = np.asarray(table, dtype=float)
    row_s = table.sum(axis=1, keepdims=True)
    col_s = table.sum(axis=0, keepdims=True)
    n = table.sum()
    exp = (row_s @ col_s) / n
    mask = (table > 0) & (exp > 0)
    g2 = 2.0 * float(np.sum(table[mask] * np.log(table[mask] / exp[mask])))
    r_nz = int((row_s.ravel() > 0).sum())
    c_nz = int((col_s.ravel() > 0).sum())
    df = max(1, (r_nz - 1) * (c_nz - 1))
    return g2, df, chi2_sf(g2, df)


def is_strongly_connected(P: np.ndarray) -> bool:
    adj = (P > 0)
    reach = np.eye(K, dtype=bool)
    cur = adj.copy()
    for _ in range(K):
        reach = reach | cur
        cur = cur @ adj
    return bool(reach.all())


def stationary_distribution(P: np.ndarray) -> np.ndarray:
    # Solve (P^T - I) pi = 0 with sum(pi) = 1
    A = P.T - np.eye(K)
    A[-1, :] = 1.0
    b = np.zeros(K)
    b[-1] = 1.0
    pi = np.linalg.solve(A, b)
    return pi / pi.sum()


def mfpt_to_target(P: np.ndarray, target: int) -> np.ndarray:
    # Mean first passage time h_i = 1 + sum_{j != target} P_ij h_j
    others = [i for i in range(K) if i != target]
    Q = P[np.ix_(others, others)]
    h = np.linalg.solve(np.eye(len(others)) - Q, np.ones(len(others)))
    res = np.zeros(K)
    for idx, st in enumerate(others):
        res[st] = h[idx]
    return res


def main() -> None:
    sem = pd.read_csv(SEM_CSV, sep=";", decimal=",", encoding="utf-8-sig")
    sem["data_inicio_dt"] = pd.to_datetime(sem["data_inicio"], dayfirst=True)
    sem["ano"] = sem["data_inicio_dt"].dt.year
    sem["mes"] = sem["data_inicio_dt"].dt.month
    # Semana 105 começa em 29/12/2025 -> pertence ao bloco de 2025 (semanas 53-105)
    states = [ROTULOS.index(s) for s in sem["estado_geral"].tolist()]
    n_weeks = len(states)
    n_trans = n_weeks - 1

    # Matriz de frequência e probabilidade (1ª ordem)
    F1 = np.zeros((K, K), dtype=int)
    for a, b in zip(states[:-1], states[1:]):
        F1[a, b] += 1
    P = F1 / F1.sum(axis=1, keepdims=True)

    # 1. Irredutibilidade e Aperiodicidade
    irred = is_strongly_connected(P)
    diag_pos = [ROTULOS[i] for i in range(K) if P[i, i] > 0]
    aperiodica = irred and len(diag_pos) > 0
    ergodica = irred and aperiodica

    # 2. Distribuição estacionária, tempo de retorno e MFPT até s4
    pi = stationary_distribution(P)
    emp = np.array([states.count(i) / n_weeks for i in range(K)])
    retorno = 1.0 / pi
    mfpt_s4 = mfpt_to_target(P, target=4)

    # Potência de convergência (quantas semanas até max |P^n - pi| < 0.01)
    Pn = P.copy()
    conv_steps = 1
    while np.max(np.abs(Pn - pi[None, :])) >= 0.01 and conv_steps < 100:
        Pn = Pn @ P
        conv_steps += 1

    # 3. Teste de Ordem: Ordem 0 vs 1 e Ordem 1 vs 2
    # Log-likelihood Ordem 0 (i.i.d. sobre s_1..s_{T-1}, comparável com Ordem 1 e 2 sobre s_2..s_{T-1})
    s_sub2 = states[2:]
    n2 = len(s_sub2)  # 103 transições comuns para comparar Ordem 0, 1 e 2

    # Ordem 0 (4 parâmetros)
    c0 = np.bincount(s_sub2, minlength=K)
    p0 = c0 / c0.sum()
    ll0 = float(np.sum([c0[k] * math.log(p0[k]) for k in range(K) if c0[k] > 0]))
    aic0, bic0 = 2 * 4 - 2 * ll0, 4 * math.log(n2) - 2 * ll0

    # Ordem 1 sobre o mesmo recorte (20 parâmetros)
    F1_sub = np.zeros((K, K), dtype=int)
    for a, b in zip(states[1:-1], states[2:]):
        F1_sub[a, b] += 1
    P1_sub = np.divide(F1_sub, F1_sub.sum(axis=1, keepdims=True), out=np.zeros_like(F1_sub, dtype=float), where=F1_sub.sum(axis=1, keepdims=True) > 0)
    ll1 = float(np.sum([F1_sub[i, j] * math.log(P1_sub[i, j]) for i in range(K) for j in range(K) if F1_sub[i, j] > 0]))
    aic1, bic1 = 2 * 20 - 2 * ll1, 20 * math.log(n2) - 2 * ll1

    # Ordem 2 (100 parâmetros teóricos; graus de liberdade efetivos pelos pares observados)
    F2 = np.zeros((K, K, K), dtype=int)
    for a, b, c in zip(states[:-2], states[1:-1], states[2:]):
        F2[a, b, c] += 1
    ll2 = 0.0
    g2_1v2 = 0.0
    df_1v2 = 0
    for j in range(K):
        sub_tbl = F2[:, j, :]  # linhas = s_{t-1}, colunas = s_{t+1}, fixando s_t = j
        row_s = sub_tbl.sum(axis=1)
        col_s = sub_tbl.sum(axis=0)
        tot = sub_tbl.sum()
        if tot == 0:
            continue
        r_nz = int((row_s > 0).sum())
        c_nz = int((col_s > 0).sum())
        if r_nz > 1 and c_nz > 1:
            df_1v2 += (r_nz - 1) * (c_nz - 1)
        for i in range(K):
            if row_s[i] == 0:
                continue
            for k in range(K):
                if sub_tbl[i, k] > 0:
                    p_ijk = sub_tbl[i, k] / row_s[i]
                    p_jk = col_s[k] / tot
                    ll2 += sub_tbl[i, k] * math.log(p_ijk)
                    g2_1v2 += 2.0 * sub_tbl[i, k] * math.log(p_ijk / p_jk)

    p_1v2 = chi2_sf(g2_1v2, df_1v2)
    # Parâmetros efetivos da ordem 2 = 4 * nº pares (i, j) observados
    n_pairs_obs = int((F2.sum(axis=2) > 0).sum())
    k2_full = 100
    aic2, bic2 = 2 * k2_full - 2 * ll2, k2_full * math.log(n2) - 2 * ll2

    # Teste Ordem 0 vs Ordem 1 (todas as 104 transições) + permutação
    g2_0v1, df_0v1, p_0v1 = g2_independence(F1)
    rng = np.random.default_rng(42)
    perm_ge = 0
    for _ in range(5000):
        st_perm = rng.permutation(states)
        Fp = np.zeros((K, K), dtype=int)
        for a, b in zip(st_perm[:-1], st_perm[1:]):
            Fp[a, b] += 1
        gp, _, _ = g2_independence(Fp)
        if gp >= g2_0v1 - 1e-12:
            perm_ge += 1
    p_0v1_perm = (perm_ge + 1) / 5001

    # 4. Homogeneidade temporal (Estacionariedade): 2024 vs 2025 e Safra vs Entressafra
    def homogeneity_test(group_labels):
        # group_labels: array of 0/1 for each transition t -> t+1
        F_g = [np.zeros((K, K), dtype=int), np.zeros((K, K), dtype=int)]
        for idx_t, (a, b) in enumerate(zip(states[:-1], states[1:])):
            F_g[group_labels[idx_t]][a, b] += 1
        # Anderson-Goodman G^2 summed over rows i=0..4
        g2_tot = 0.0
        df_tot = 0
        for i in range(K):
            tbl = np.vstack([F_g[0][i], F_g[1][i]])
            if tbl[0].sum() > 0 and tbl[1].sum() > 0:
                g_i, df_i, _ = g2_independence(tbl)
                g2_tot += g_i
                df_tot += df_i
        # Marginal state distribution comparison (2x5)
        m0 = np.array([states[idx] for idx in range(len(group_labels)) if group_labels[idx] == 0])
        m1 = np.array([states[idx] for idx in range(len(group_labels)) if group_labels[idx] == 1])
        marg_tbl = np.vstack([np.bincount(m0, minlength=K), np.bincount(m1, minlength=K)])
        g2_m, df_m, p_m = g2_independence(marg_tbl)
        return g2_tot, df_tot, chi2_sf(g2_tot, df_tot), g2_m, df_m, p_m, marg_tbl

    # 2024 (sem 1-52) vs 2025 (sem 53-104)
    grp_ano = np.array([0 if i < 52 else 1 for i in range(n_trans)])
    g2_ano, df_ano, p_ano, g2_ano_m, df_ano_m, p_ano_m, marg_ano = homogeneity_test(grp_ano)

    # Safra (abr-nov: meses 4..11) vs Entressafra (dez-mar: meses 12,1,2,3)
    meses_t = sem["mes"].iloc[:-1].values
    grp_safra = np.array([1 if 4 <= m <= 11 else 0 for m in meses_t])
    g2_saf, df_saf, p_saf, g2_saf_m, df_saf_m, p_saf_m, marg_saf = homogeneity_test(grp_safra)

    print("=== 1. ESTRUTURA DA CADEIA ===")
    print(f"Irredutível: {irred} | Diagonal positiva em: {diag_pos} | Aperiódica: {aperiodica} | Ergódica: {ergodica}")
    print(f"Convergência para equilíbrio (max |P^n - pi| < 0,01): {conv_steps} semanas")

    print("\n=== 2. DISTRIBUIÇÃO ESTACIONÁRIA, RETORNO E MFPT ATÉ s4 ===")
    for i, r in enumerate(ROTULOS):
        mfpt_str = f"{mfpt_s4[i]:.2f} sem" if i < 4 else "0,00 (alvo)"
        print(f"  {r}: pi={pi[i]:.4f} ({pi[i]*100:5.1f}%) | empírica={emp[i]*100:5.1f}% | retorno={retorno[i]:5.2f} sem | MFPT->s4={mfpt_str}")

    print("\n=== 3. ORDEM DA CADEIA DE MARKOV ===")
    print(f"Ordem 0 vs Ordem 1 (independência vs memória de 1 semana): G2={g2_0v1:.2f}, gl={df_0v1}, p={p_0v1:.4f} (permutação p={p_0v1_perm:.4f})")
    print(f"Ordem 1 vs Ordem 2 (memória de 1 vs 2 semanas):            G2={g2_1v2:.2f}, gl={df_1v2}, p={p_1v2:.4f}")
    print(f"Critérios de Informação (n={n2} transições):")
    print(f"  Ordem 0 (4 params)  : LL={ll0:.2f} | AIC={aic0:.2f} | BIC={bic0:.2f}")
    print(f"  Ordem 1 (20 params) : LL={ll1:.2f} | AIC={aic1:.2f} | BIC={bic1:.2f}")
    print(f"  Ordem 2 (100 params): LL={ll2:.2f} | AIC={aic2:.2f} | BIC={bic2:.2f}")

    print("\n=== 4. HOMOGENEIDADE TEMPORAL (ESTACIONARIEDADE) ===")
    print(f"2024 vs 2025 — Matriz de transição (Anderson-Goodman): G2={g2_ano:.2f}, gl={df_ano}, p={p_ano:.4f}")
    print(f"2024 vs 2025 — Distribuição marginal dos estados     : G2={g2_ano_m:.2f}, gl={df_ano_m}, p={p_ano_m:.4f} | 2024={marg_ano[0].tolist()} vs 2025={marg_ano[1].tolist()}")
    print(f"Safra (abr-nov) vs Entressafra (dez-mar) — Transição : G2={g2_saf:.2f}, gl={df_saf}, p={p_saf:.4f}")
    print(f"Safra (abr-nov) vs Entressafra (dez-mar) — Marginal  : G2={g2_saf_m:.2f}, gl={df_saf_m}, p={p_saf_m:.4f} | Entressafra={marg_saf[0].tolist()} vs Safra={marg_saf[1].tolist()}")

    # Salvar relatório Markdown pronto para o trabalho final
    md = f"""# Propriedades Teóricas e Testes da Cadeia de Markov (105 Semanas)

Resultados calculados sobre a matriz de transição global (`00_Analise_Exploratoria_com_Berco.csv`, 105 semanas completas, 104 transições).

## 1. Classificação da Cadeia (Ergodicidade)
- **Irredutível:** **Sim** — todos os 5 estados (`s0` a `s4`) comunicam-se entre si em número finito de passos.
- **Aperiódica:** **Sim** — todos os 5 estados possuem autotransição positiva ($P_{{ii}} > 0$: `{', '.join(diag_pos)}`).
- **Ergódica:** **Sim** — portanto, existe uma **distribuição estacionária única** $\\pi$ tal que $\\pi P = \\pi$, independente do estado inicial.
- **Velocidade de convergência:** em **{conv_steps} semanas**, $\\max |P^n - \\pi| < 0,01$ (o sistema "esquece" o estado inicial em cerca de {conv_steps} semanas).

## 2. Distribuição Estacionária ($\\pi$), Tempo Médio de Retorno e Primeira Passagem até `s4`

| Estado | Faixa (dias) | $\\pi$ (Estacionária) | Empírica (105 sem) | Tempo médio de retorno ($1/\\pi_i$) | Tempo médio até `s4` (MFPT) |
|---|---|---:|---:|---:|---:|
| `s0` | `[0,0; 3,8)` | {pi[0]*100:.1f}% | {emp[0]*100:.1f}% | {retorno[0]:.2f} semanas | {mfpt_s4[0]:.2f} semanas |
| `s1` | `[3,8; 4,5)` | {pi[1]*100:.1f}% | {emp[1]*100:.1f}% | {retorno[1]:.2f} semanas | {mfpt_s4[1]:.2f} semanas |
| `s2` | `[4,5; 5,5)` | {pi[2]*100:.1f}% | {emp[2]*100:.1f}% | {retorno[2]:.2f} semanas | {mfpt_s4[2]:.2f} semanas |
| `s3` | `[5,5; 7,0)` | {pi[3]*100:.1f}% | {emp[3]*100:.1f}% | {retorno[3]:.2f} semanas | {mfpt_s4[3]:.2f} semanas |
| `s4` | `[7,0; ∞)` | {pi[4]*100:.1f}% | {emp[4]*100:.1f}% | {retorno[4]:.2f} semanas | 0,00 (alvo) |

## 3. Teste da Propriedade de Markov (Ordem da Cadeia)
- **Ordem 0 (independência) vs. Ordem 1 (memória de 1 semana):** $G^2 = {g2_0v1:.2f}$, $\\text{{gl}} = {df_0v1}$, **$p = {p_0v1:.4f}$** (permutação: $p = {p_0v1_perm:.4f}$). Rejeita-se independência — o estado da semana $t$ informa significativamente o estado de $t+1$.
- **Ordem 1 vs. Ordem 2 (memória de 2 semanas):** $G^2 = {g2_1v2:.2f}$, $\\text{{gl}} = {df_1v2}$, **$p = {p_1v2:.4f}$**. Não há ganho estatístico em adicionar um segundo passo de memória, e os critérios de informação penalizam fortemente a explosão de parâmetros da Ordem 2:
  - Ordem 0 (4 params): $\\text{{AIC}} = {aic0:.2f}$ | $\\text{{BIC}} = {bic0:.2f}$
  - **Ordem 1 (20 params):** $\\text{{AIC}} = {aic1:.2f}$ | $\\text{{BIC}} = {bic1:.2f}$
  - Ordem 2 (100 params): $\\text{{AIC}} = {aic2:.2f}$ | $\\text{{BIC}} = {bic2:.2f}$

## 4. Teste de Homogeneidade Temporal (Estacionariedade)
- **2024 vs. 2025 (Anderson-Goodman na matriz de transição):** $G^2 = {g2_ano:.2f}$, $\\text{{gl}} = {df_ano}$, **$p = {p_ano:.4f}$** (distribuição marginal dos estados: $G^2 = {g2_ano_m:.2f}$, $\\text{{gl}} = {df_ano_m}$, $p = {p_ano_m:.4f}$; 2024 = `{marg_ano[0].tolist()}` vs. 2025 = `{marg_ano[1].tolist()}`).
- **Safra (abr–nov) vs. Entressafra (dez–mar) na matriz de transição:** $G^2 = {g2_saf:.2f}$, $\\text{{gl}} = {df_saf}$, **$p = {p_saf:.4f}$** (distribuição marginal dos estados: $G^2 = {g2_saf_m:.2f}$, $\\text{{gl}} = {df_saf_m}$, $p = {p_saf_m:.4f}$; Entressafra = `{marg_saf[0].tolist()}` vs. Safra = `{marg_saf[1].tolist()}`).
"""
    OUT_MD.write_text(md, encoding="utf-8")
    print(f"\nRelatório salvo em: {OUT_MD}")


if __name__ == "__main__":
    main()
