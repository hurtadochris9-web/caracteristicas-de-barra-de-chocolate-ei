"""Etapa 4: Generación de gráficos estáticos PNG en outputs/figures/."""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parent.parent
CLEAN_PATH = ROOT / "data" / "clean" / "chocolate_clean.csv"
TABLES_DIR = ROOT / "outputs" / "tables"
FIG_DIR = ROOT / "outputs" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# Cohesive editorial chocolate palette
COCOA_DARK = "#3B241A"
COCOA_MID = "#6F4E37"
CARAMEL = "#B87A4B"
POSITIVE = "#2C6E63"
NEGATIVE = "#B24337"
NEUTRAL = "#8C857E"
BG_COLOR = "#FAF8F5"
GRID_COLOR = "#E6DFD6"
SOURCE_TEXT = "Fuente: Kaggle — Chocolate Bar 2020 (2006–2020) | Análisis propio en Python"

sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams.update(
    {
        "figure.facecolor": BG_COLOR,
        "axes.facecolor": "#FFFFFF",
        "axes.edgecolor": "#D5CCC2",
        "axes.linewidth": 0.9,
        "axes.titlecolor": COCOA_DARK,
        "axes.labelcolor": COCOA_DARK,
        "xtick.color": "#4A3A31",
        "ytick.color": "#4A3A31",
        "grid.color": GRID_COLOR,
        "grid.linewidth": 0.8,
        "font.family": "DejaVu Sans",
        "savefig.dpi": 160,
        "savefig.facecolor": BG_COLOR,
        "savefig.bbox": "tight",
    }
)


def add_source(fig: plt.Figure, note: str = "") -> None:
    text = f"{SOURCE_TEXT} · {note}" if note else SOURCE_TEXT
    fig.text(0.01, -0.01, text, fontsize=8.5, color="#6B5E55", ha="left", va="top")


def fmt_p(p: float) -> str:
    if p < 0.001:
        return "p < 0,001"
    return f"p = {p:.3f}".replace(".", ",")


def plot_01_rating_distribution(df: pd.DataFrame, summary: dict) -> None:
    dist = pd.read_csv(TABLES_DIR / "q1_rating_distribution.csv")
    fig, ax = plt.subplots(figsize=(10, 5.6))

    x_labels = [f"{v:.2f}" if v not in (1.0, 2.0, 3.0, 4.0) else f"{v:.1f}" for v in dist["rating"]]
    # Highlight the non-quarter rating (2.6)
    colors = [CARAMEL if abs((v * 4) - round(v * 4)) > 1e-6 else COCOA_MID for v in dist["rating"]]
    bars = ax.bar(range(len(dist)), dist["count"], color=colors, edgecolor=COCOA_DARK, linewidth=0.5, width=0.72)

    for bar, cnt in zip(bars, dist["count"]):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 7,
            f"{cnt}",
            ha="center",
            va="bottom",
            fontsize=8.5,
            color=COCOA_DARK,
        )

    # Mean & median reference lines on categorical axis via interpolation
    vals = dist["rating"].to_numpy()
    mean_val = summary["global_rating"]["mean"]
    med_val = summary["global_rating"]["median"]
    mean_pos = float(np.interp(mean_val, vals, np.arange(len(vals))))
    med_pos = float(np.interp(med_val, vals, np.arange(len(vals))))
    ax.axvline(mean_pos, color=NEGATIVE, linestyle="--", linewidth=1.8, label=f"Media = {mean_val:.3f}")
    ax.axvline(med_pos, color=POSITIVE, linestyle="-.", linewidth=1.8, label=f"Mediana = {med_val:.2f}")

    ax.set_xticks(range(len(dist)))
    ax.set_xticklabels(x_labels, fontsize=9.5)
    ax.set_xlabel("Calificación de la barra (puntos, escala 1–4)")
    ax.set_ylabel("Número de barras evaluadas (conteo)")
    ax.set_ylim(0, dist["count"].max() * 1.15)
    ax.set_title(
        "Distribución de las calificaciones de barras de chocolate (n = 2.224)",
        fontsize=13.5,
        fontweight="bold",
        pad=22,
        loc="left",
    )
    ax.text(
        0.0,
        1.02,
        f"Media = {mean_val:.3f} · Mediana = {med_val:.2f} · DE = {summary['global_rating']['std']:.3f} · IQR = 3,00–3,50",
        transform=ax.transAxes,
        fontsize=9.5,
        color="#6B5E55",
    )
    ax.legend(frameon=True, facecolor="#FFFFFF", edgecolor="#D5CCC2", loc="upper left")
    sns.despine(ax=ax, top=True, right=True)
    add_source(fig, "Barra resaltada en caramelo: único registro con rating = 2,6 (fuera de pasos de 0,25).")
    fig.savefig(FIG_DIR / "01_rating_distribution.png")
    plt.close(fig)


def plot_02_rating_by_year(summary: dict) -> None:
    yearly = pd.read_csv(TABLES_DIR / "q1_rating_by_year.csv")
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(10.5, 6.8), sharex=True, gridspec_kw={"height_ratios": [2.2, 1.0], "hspace": 0.14}
    )

    years = yearly["review_date"]
    ax1.fill_between(years, yearly["q1"], yearly["q3"], color=CARAMEL, alpha=0.25, label="Rango intercuartílico (Q1–Q3)")
    ax1.plot(years, yearly["median"], marker="o", color=COCOA_DARK, linewidth=2.2, label="Mediana anual")
    ax1.plot(years, yearly["mean"], marker="s", linestyle="--", color=POSITIVE, linewidth=1.8, markersize=5, label="Media anual")
    ax1.axhline(summary["global_rating"]["mean"], color=NEUTRAL, linestyle=":", linewidth=1.2, label=f"Media global ({summary['global_rating']['mean']:.3f})")
    ax1.set_ylim(2.4, 3.85)
    ax1.set_ylabel("Calificación (puntos, escala 1–4)")
    ax1.legend(loc="lower right", ncol=2, frameon=True, facecolor="#FFFFFF", edgecolor="#D5CCC2", fontsize=8.8)

    rho = summary["q1_year"]["spearman_rho"]
    p_sp = fmt_p(summary["q1_year"]["spearman_p"])
    kw_p = fmt_p(summary["q1_year"]["kruskal_p"])
    ax1.set_title(
        "Evolución anual de la calificación y volumen de reseñas (2006–2020, n = 2.224)",
        fontsize=13.5,
        fontweight="bold",
        pad=24,
        loc="left",
    )
    ax1.text(
        0.0,
        1.03,
        f"Tendencia monotónica Spearman ρ = {rho:.3f} ({p_sp}) · Diferencias entre años Kruskal-Wallis: {kw_p} (ε² = {summary['q1_year']['kruskal_eps2']:.3f})",
        transform=ax1.transAxes,
        fontsize=9.2,
        color="#6B5E55",
    )

    bars = ax2.bar(years, yearly["n"], color=COCOA_MID, alpha=0.85, width=0.68)
    for bar, n_val in zip(bars, yearly["n"]):
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 4, f"{n_val}", ha="center", va="bottom", fontsize=7.8, color=COCOA_DARK)
    ax2.set_ylabel("Reseñas (n)")
    ax2.set_xlabel("Año de evaluación")
    ax2.set_xticks(years)
    ax2.set_xticklabels([str(y) for y in years], fontsize=9)
    ax2.set_ylim(0, yearly["n"].max() * 1.22)

    sns.despine(ax=ax1, top=True, right=True)
    sns.despine(ax=ax2, top=True, right=True)
    n_2020 = int(yearly.loc[yearly["review_date"] == 2020, "n"].iloc[0])
    add_source(fig, f"El año 2020 tiene menos reseñas (n = {n_2020}) por corte de recolección.")
    fig.savefig(FIG_DIR / "02_rating_by_year.png")
    plt.close(fig)


def plot_03_rating_by_cocoa(df: pd.DataFrame, summary: dict) -> None:
    bin_order = ["<=60%", "60.1–69.9%", "70%", "70.1–74.9%", "75–79.9%", "80–100%"]
    cocoa_bins = pd.read_csv(TABLES_DIR / "q2_rating_by_cocoa_bin.csv").set_index("cocoa_bin").reindex(bin_order)

    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    sns.boxplot(
        data=df,
        x="cocoa_bin",
        y="rating",
        order=bin_order,
        color="#E6D5C3",
        linewidth=1.1,
        fliersize=3.2,
        flierprops={"marker": "o", "markerfacecolor": NEUTRAL, "alpha": 0.45, "markeredgecolor": "none"},
        medianprops={"color": COCOA_DARK, "linewidth": 2.0},
        ax=ax,
    )

    # Overlay means as diamonds with labels
    xs = np.arange(len(bin_order))
    means = cocoa_bins["mean"].to_numpy()
    ns = cocoa_bins["n"].to_numpy()
    ax.plot(xs, means, color=NEGATIVE, marker="D", markersize=7, linewidth=1.6, label="Media por tramo", zorder=5)
    for x, m in zip(xs, means):
        ax.text(x + 0.08, m + 0.06, f"{m:.2f}", fontsize=8.3, color=NEGATIVE, fontweight="bold", ha="left")

    ax.axhline(summary["global_rating"]["mean"], color=POSITIVE, linestyle="--", linewidth=1.2, label=f"Media global ({summary['global_rating']['mean']:.3f})")
    ax.set_xticks(xs)
    ax.set_xticklabels([f"{b}\n(n = {int(n)})" for b, n in zip(bin_order, ns)], fontsize=9.2)
    ax.set_xlabel("Tramo de porcentaje de cacao (%)")
    ax.set_ylabel("Calificación (puntos, escala 1–4)")
    ax.set_ylim(0.85, 4.25)

    rho = summary["q2_cocoa"]["spearman_rho"]
    p_sp = fmt_p(summary["q2_cocoa"]["spearman_p"])
    kw_p = fmt_p(summary["q2_cocoa"]["kruskal_bins_p"])
    ax.set_title(
        "Calificación según tramo de porcentaje de cacao (n = 2.224)",
        fontsize=13.5,
        fontweight="bold",
        pad=22,
        loc="left",
    )
    ax.text(
        0.0,
        1.02,
        f"Correlación continua Spearman ρ = {rho:.3f} ({p_sp}) · Kruskal-Wallis entre tramos: {kw_p} (ε² = {summary['q2_cocoa']['kruskal_bins_eps2']:.3f})",
        transform=ax.transAxes,
        fontsize=9.2,
        color="#6B5E55",
    )
    ax.legend(loc="lower left", frameon=True, facecolor="#FFFFFF", edgecolor="#D5CCC2", fontsize=9)
    sns.despine(ax=ax, top=True, right=True)
    add_source(fig, "Mayor contenido de cacao (80–100%) muestra la media más baja.")
    fig.savefig(FIG_DIR / "03_rating_by_cocoa.png")
    plt.close(fig)


def plot_04_rating_by_ingredients(summary: dict) -> None:
    cnt_df = pd.read_csv(TABLES_DIR / "q2_rating_by_ingredient_count.csv")
    ing_df = pd.read_csv(TABLES_DIR / "q2_ingredient_tests.csv").sort_values("diff_mean")

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(14.2, 5.8), gridspec_kw={"width_ratios": [1.0, 1.3], "wspace": 0.62}
    )

    # Panel A: Count of ingredients
    x = np.arange(len(cnt_df))
    ax1.bar(x, cnt_df["mean"], color=COCOA_MID, edgecolor=COCOA_DARK, linewidth=0.6, width=0.62)
    ax1.axhline(summary["global_rating"]["mean"], color=POSITIVE, linestyle="--", linewidth=1.2)
    for xi, row in cnt_df.iterrows():
        ax1.text(xi, row["mean"] + 0.03, f"{row['mean']:.2f}", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=COCOA_DARK)
    ax1.set_xticks(x)
    ax1.set_xticklabels([f"{int(k)}\n(n={int(n)})" for k, n in zip(cnt_df["counts_of_ingredients"], cnt_df["n"])], fontsize=8.5)
    ax1.set_ylim(2.5, 3.55)
    ax1.set_xlabel("Cantidad total de ingredientes declarados")
    ax1.set_ylabel("Calificación media (puntos, escala 1–4)")
    ax1.set_title(
        "A. Media según n.º de ingredientes",
        fontsize=11.5,
        fontweight="bold",
        loc="left",
        pad=18,
    )
    rho = summary["q2_ingredient_count"]["spearman_rho"]
    p_ic = fmt_p(summary["q2_ingredient_count"]["spearman_p"])
    ax1.text(0.0, 1.01, f"Spearman ρ = {rho:.3f} ({p_ic})", transform=ax1.transAxes, fontsize=8.7, color="#6B5E55")

    # Panel B: Presence vs absence difference
    colors = []
    for _, row in ing_df.iterrows():
        if not row["significant_holm_005"]:
            colors.append(NEUTRAL)
        elif row["diff_mean"] > 0:
            colors.append(POSITIVE)
        else:
            colors.append(NEGATIVE)

    y_pos = np.arange(len(ing_df))
    ax2.barh(y_pos, ing_df["diff_mean"], color=colors, edgecolor=COCOA_DARK, linewidth=0.5, height=0.62)
    ax2.axvline(0, color=COCOA_DARK, linewidth=1.0)
    for yi, (_, row) in enumerate(ing_df.iterrows()):
        d = row["diff_mean"]
        offset = 0.008 if d >= 0 else -0.008
        ha = "left" if d >= 0 else "right"
        sig_mark = "*" if row["significant_holm_005"] else " (n.s.)"
        ax2.text(d + offset, yi, f"{d:+.3f}{sig_mark}", va="center", ha=ha, fontsize=8.6, color=COCOA_DARK)

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels([f"{lbl} (n={int(n)})" for lbl, n in zip(ing_df["ingredient_label"], ing_df["n_present"])], fontsize=9.2)
    ax2.set_xlim(-0.34, 0.34)
    ax2.set_xlabel("Diferencia en calificación media (con − sin ingrediente, puntos)")
    ax2.set_title(
        "B. Diferencia con/sin cada ingrediente",
        fontsize=11.5,
        fontweight="bold",
        loc="left",
        pad=18,
    )
    ax2.text(0.0, 1.01, "Mann-Whitney U · * p_Holm < 0,05 | n.s. = no significativo", transform=ax2.transAxes, fontsize=8.7, color="#6B5E55")

    fig.suptitle(
        "Relación entre ingredientes y calificación del chocolate (n = 2.224)",
        fontsize=14,
        fontweight="bold",
        x=0.04,
        y=1.04,
        ha="left",
        color=COCOA_DARK,
    )
    sns.despine(ax=ax1, top=True, right=True)
    sns.despine(ax=ax2, top=True, right=True)
    add_source(fig, "Columna 'beans' excluida del panel B por ser constante (presente en las 2.224 barras). Azúcar y edulcorante suelen ser excluyentes.")
    fig.savefig(FIG_DIR / "04_rating_by_ingredients.png")
    plt.close(fig)


def plot_05_rating_geography(summary: dict) -> None:
    origins = pd.read_csv(TABLES_DIR / "q3_bean_origins_n20.csv").sort_values("mean")
    origins_all = pd.read_csv(TABLES_DIR / "q3_bean_origins_all.csv")
    blend_row = origins_all[origins_all["country_of_bean_origin"] == "Blend"].iloc[0]
    # Add Blend at bottom separated visually
    locs = pd.read_csv(TABLES_DIR / "q3_company_locations_n20.csv").sort_values("mean")
    gmean = summary["global_rating"]["mean"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 8.2), gridspec_kw={"wspace": 0.42})

    # Panel A: Bean origins (n >= 20) + Blend
    o_labels = [f"{r['country_of_bean_origin']} (n={int(r['n'])})" for _, r in origins.iterrows()]
    o_means = origins["mean"].to_numpy()
    o_y = np.arange(len(origins))
    o_colors = [POSITIVE if m >= gmean else NEGATIVE for m in o_means]

    ax1.axvline(gmean, color=COCOA_DARK, linestyle="--", linewidth=1.2, label=f"Media global ({gmean:.3f})")
    ax1.hlines(o_y, gmean, o_means, color=o_colors, linewidth=1.8, alpha=0.7)
    ax1.scatter(o_means, o_y, color=o_colors, s=46, zorder=4)

    # Blend separated slightly below
    blend_y = -1.6
    ax1.axhline(-0.8, color="#D5CCC2", linestyle=":", linewidth=1.0)
    ax1.hlines(blend_y, gmean, blend_row["mean"], color=NEUTRAL, linewidth=1.8, alpha=0.8)
    ax1.scatter(blend_row["mean"], blend_y, color=NEUTRAL, s=54, marker="D", zorder=4)
    ax1.set_yticks(list(o_y) + [blend_y])
    ax1.set_yticklabels(o_labels + [f"Blend / mezcla (n={int(blend_row['n'])})"], fontsize=8.4)
    ax1.set_xlim(2.98, 3.44)
    ax1.set_xlabel("Calificación media (puntos, escala 1–4)")
    kw_op = fmt_p(summary["q3_bean_origin"]["kruskal_p"])
    ax1.set_title("A. Origen del grano (23 países, n ≥ 20)", fontsize=11.3, fontweight="bold", loc="left", pad=18)
    ax1.text(0.0, 1.008, f"Kruskal-Wallis (sin Blend): {kw_op} (sin dif. significativas)", transform=ax1.transAxes, fontsize=8.4, color="#6B5E55")

    # Panel B: Company locations (n >= 20)
    l_labels = [f"{r['company_location']} (n={int(r['n'])})" for _, r in locs.iterrows()]
    l_means = locs["mean"].to_numpy()
    l_y = np.arange(len(locs))
    l_colors = [POSITIVE if m >= gmean else NEGATIVE for m in l_means]

    ax2.axvline(gmean, color=COCOA_DARK, linestyle="--", linewidth=1.2, label=f"Media global ({gmean:.3f})")
    ax2.hlines(l_y, gmean, l_means, color=l_colors, linewidth=1.8, alpha=0.7)
    ax2.scatter(l_means, l_y, color=l_colors, s=46, zorder=4)
    ax2.set_yticks(l_y)
    ax2.set_yticklabels(l_labels, fontsize=8.4)
    ax2.set_xlim(2.98, 3.44)
    ax2.set_xlabel("Calificación media (puntos, escala 1–4)")
    kw_lp = fmt_p(summary["q3_company_location"]["kruskal_p"])
    ax2.set_title("B. País del fabricante (20 países, n ≥ 20)", fontsize=11.3, fontweight="bold", loc="left", pad=18)
    ax2.text(0.0, 1.008, f"Kruskal-Wallis: {kw_lp} (ε² = {summary['q3_company_location']['kruskal_eps2']:.3f})", transform=ax2.transAxes, fontsize=8.4, color="#6B5E55")

    fig.suptitle(
        "Calificación media según origen del grano y ubicación del fabricante (n ≥ 20)",
        fontsize=14,
        fontweight="bold",
        x=0.04,
        y=0.98,
        ha="left",
        color=COCOA_DARK,
    )
    sns.despine(ax=ax1, top=True, right=True)
    sns.despine(ax=ax2, top=True, right=True)
    p_blend_txt = fmt_p(summary["q3_bean_origin"]["blend_vs_single"]["p_value"])
    add_source(fig, f"Origen único vs. Blend: Mann-Whitney {p_blend_txt}. Países con n < 20 excluidos del gráfico (ver tablas CSV).")
    fig.savefig(FIG_DIR / "05_rating_geography.png")
    plt.close(fig)


def plot_06_taste_notes_divergence(summary: dict) -> None:
    tastes = pd.read_csv(TABLES_DIR / "q4_taste_notes_n20.csv")
    top12 = tastes.head(12)
    bot12 = tastes.tail(12)
    sub = pd.concat([bot12, top12], ignore_index=True).sort_values("diff_from_global_mean")

    fig, ax = plt.subplots(figsize=(11.2, 8.2))
    y = np.arange(len(sub))
    colors = []
    for _, row in sub.iterrows():
        if not row["significant_holm_005"]:
            colors.append(NEUTRAL)
        elif row["diff_from_global_mean"] > 0:
            colors.append(POSITIVE)
        else:
            colors.append(NEGATIVE)

    ax.axvline(0, color=COCOA_DARK, linewidth=1.1)
    ax.hlines(y, 0, sub["diff_from_global_mean"], color=colors, linewidth=2.4, alpha=0.85)
    ax.scatter(sub["diff_from_global_mean"], y, color=colors, s=55, zorder=4)

    for yi, (_, row) in enumerate(sub.iterrows()):
        d = row["diff_from_global_mean"]
        off = 0.015 if d >= 0 else -0.015
        ha = "left" if d >= 0 else "right"
        star = "*" if row["significant_holm_005"] else ""
        ax.text(d + off, yi, f"{d:+.2f}{star}  (m={row['mean_present']:.2f})", va="center", ha=ha, fontsize=8.0, color=COCOA_DARK)

    ax.set_yticks(y)
    ax.set_yticklabels([f"{r['taste']} (n={int(r['n_present'])})" for _, r in sub.iterrows()], fontsize=8.9)
    ax.set_xlim(-0.84, 0.56)
    ax.set_xlabel(f"Diferencia respecto a la media global ({summary['global_rating']['mean']:.3f} puntos)")
    ax.set_title(
        "Notas de cata más asociadas a calificaciones altas y bajas (top 12 / bottom 12, n ≥ 20)",
        fontsize=13.2,
        fontweight="bold",
        pad=22,
        loc="left",
    )
    ax.text(
        0.0,
        1.015,
        f"{summary['q4_tastes']['eligible_tastes_n20']} descriptores evaluados · {summary['q4_tastes']['significant_tastes_holm_005']} significativos (Mann-Whitney U, * p_Holm < 0,05) · Gris = no significativo",
        transform=ax.transAxes,
        fontsize=9.0,
        color="#6B5E55",
    )
    sns.despine(ax=ax, top=True, right=True)
    add_source(fig, "Descriptores normalizados en inglés original (ej. smokey/smoke → smoky; choco/chocolaty/chocolatey → chocolate).")
    fig.savefig(FIG_DIR / "06_taste_notes_divergence.png")
    plt.close(fig)


def main() -> None:
    df = pd.read_csv(CLEAN_PATH)
    with open(TABLES_DIR / "analysis_summary.json", encoding="utf-8") as f:
        summary = json.load(f)

    plot_01_rating_distribution(df, summary)
    plot_02_rating_by_year(summary)
    plot_03_rating_by_cocoa(df, summary)
    plot_04_rating_by_ingredients(summary)
    plot_05_rating_geography(summary)
    plot_06_taste_notes_divergence(summary)

    # List generated figures
    files = sorted(FIG_DIR.glob("*.png"))
    print(f"Generated {len(files)} PNG figures:")
    for fp in files:
        print(f"  - {fp.name} ({fp.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
