#!/usr/bin/env python3
"""
Análise complementar do case com scikit-learn e matplotlib.

- matplotlib: gráficos do dashboard (status, faixa de preço, preço por grade).
- scikit-learn: IsolationForest para detectar preço fora do padrão e
  regressão linear para estimar o preço esperado por grade, comparando com o real.
A IA aqui só sinaliza; quem decide a exceção continua sendo a pessoa.
"""
from pathlib import Path
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import LinearRegression

BASE = Path(__file__).resolve().parents[1]
rows = list(csv.DictReader(open(BASE / "output/precos.csv", encoding="utf-8")))
priced = [r for r in rows if r["preco_brl"]]

# --- matplotlib: dashboard em imagens ---
status_counts = {}
for r in rows:
    status_counts[r["status"]] = status_counts.get(r["status"], 0) + 1
plt.figure(figsize=(7, 4))
plt.bar(status_counts.keys(), status_counts.values(), color="#1F4E5F")
plt.title("Itens por status")
plt.ylabel("Quantidade")
plt.tight_layout()
plt.savefig(BASE / "output/grafico-status.png", dpi=150)
plt.close()

grades = ["Grade 1", "Grade 2", "Grade 3", "Grade 4", "Couro"]
avg = []
for g in grades:
    vals = [float(r["preco_brl"]) for r in priced if r["variacao"].endswith(g)]
    avg.append(sum(vals) / len(vals) if vals else 0)
plt.figure(figsize=(7, 4))
plt.bar(grades, avg, color="#2E86AB")
plt.title("Preço médio por grade de tecido")
plt.ylabel("R$")
plt.tight_layout()
plt.savefig(BASE / "output/grafico-preco-por-grade.png", dpi=150)
plt.close()

# --- scikit-learn: detecção de outlier ---
# Feature: preço relativo à mediana do próprio produto (pega dígito faltante)
from statistics import median
by_code = {}
for r in priced:
    by_code.setdefault(r["codigo"], []).append(float(r["preco_brl"]))
X = [[float(r["preco_brl"]) / median(by_code[r["codigo"]])] for r in priced]
model = IsolationForest(contamination=0.03, random_state=42)
labels = model.fit_predict(X)
outliers = [r for r, lab in zip(priced, labels) if lab == -1]

# --- scikit-learn: regressão preço esperado por grade ---
grade_idx = {g: i for i, g in enumerate(grades)}
train = [(grade_idx[g], float(r["preco_brl"])) for r in priced for g in grades if r["variacao"].endswith(g)]
reg = LinearRegression().fit([[x] for x, _ in train], [y for _, y in train])

with open(BASE / "output/analise-ml.md", "w", encoding="utf-8") as fh:
    fh.write("# Análise com scikit-learn e matplotlib\n\n")
    fh.write(f"- Itens com preço analisados: {len(priced)}\n")
    fh.write(f"- Outliers sinalizados pelo IsolationForest: {len(outliers)}\n")
    for r in outliers:
        fh.write(f"  - {r['codigo']} {r['produto']} · {r['variacao']}: R$ {float(r['preco_brl']):,.2f} (status {r['status']})\n")
    fh.write(f"- Regressão linear preço × grade: cada grade acima soma em média R$ {reg.coef_[0]:,.2f} ao preço.\n")
    fh.write("- Gráficos: grafico-status.png e grafico-preco-por-grade.png\n")
print(f"{len(priced)} itens · {len(outliers)} outliers ML · gráficos gerados em output/")
