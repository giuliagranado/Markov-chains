import numpy as np
import pandas as pd

ARQUIVO = "permutacao.csv"
N_PERM = 10_000
SEMENTE = 3  # fixa o sorteio, para o resultado ser reproduzível

# ---------- 1. Leitura e preparação ----------
df = pd.read_csv(ARQUIVO, sep=None, engine="python", encoding="utf-8-sig")
df.columns = df.columns.str.strip()
df = df[["estado_anterior", "estado", "estado_proximo"]].dropna()
df = df.apply(lambda col: col.astype(str).str.strip().str.lower())

estados = sorted(set(df.values.ravel()))          # s0, s1, ..., s4
ind = {e: i for i, e in enumerate(estados)}
K = len(estados)

a = df["estado_anterior"].map(ind).to_numpy()     # anterior
b = df["estado"].map(ind).to_numpy()              # atual
c = df["estado_proximo"].map(ind).to_numpy()      # próximo
n = len(a)

print(f"Transicoes: {n} | Estados: {estados}")

# ---------- 2. Matriz P (fixa: não muda no embaralhamento) ----------
# nb_bc[b, c] = quantas vezes foi de b para c
nb_bc = np.zeros((K, K))
np.add.at(nb_bc, (b, c), 1)
linha = nb_bc.sum(axis=1, keepdims=True)
P = np.divide(nb_bc, linha, out=np.zeros_like(nb_bc), where=linha > 0)

# ---------- 3. Função T (estatística qui-quadrado) ----------
def calcula_T(a_, b_, c_):
    # O[a, b, c]: trincas observadas
    O = np.zeros((K, K, K))
    np.add.at(O, (a_, b_, c_), 1)
    # n_ab[a, b]: quantas vezes o par (anterior a, atual b) ocorreu
    n_ab = O.sum(axis=2)
    # E[a, b, c] = n(a, b) * P(c | b)
    E = n_ab[:, :, None] * P[None, :, :]
    mascara = E > 0
    return ((O - E) ** 2 / E)[mascara].sum()

T_obs = calcula_T(a, b, c)
print(f"T_obs = {T_obs:.4f}")

# ---------- 4. Permutação dentro de cada estado atual ----------
rng = np.random.default_rng(SEMENTE)
grupos = [np.where(b == g)[0] for g in range(K)]   # índices por estado atual

T_perm = np.empty(N_PERM)
for i in range(N_PERM):
    a_emb = a.copy()
    for idx in grupos:
        if len(idx) > 1:
            a_emb[idx] = rng.permutation(a[idx])   # embaralha só os anteriores do grupo
    T_perm[i] = calcula_T(a_emb, b, c)

# ---------- 5. p-valor ----------
maiores = np.sum(T_perm >= T_obs)
p_valor = (maiores + 1) / (N_PERM + 1)   # evita p = 0

print(f"Embaralhamentos usados: {N_PERM} | semente: {SEMENTE}")
print(f"Valores embaralhados >= T_obs: {maiores}")
print(f"p-valor = {p_valor:.4f}")
print("Conclusao:", "sem evidencia contra Markov de 1a ordem" if p_valor > 0.05
      else "evidencia de dependência do estado anterior (p < 0,05)")