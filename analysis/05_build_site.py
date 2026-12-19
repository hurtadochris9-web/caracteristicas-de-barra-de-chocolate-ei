"""Etapa 5: Construye docs/index.html y README.md usando exclusivamente outputs/."""

from __future__ import annotations

import html
import json
import shutil
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
TABLES = ROOT / "outputs" / "tables"
FIGS = ROOT / "outputs" / "figures"
DOCS = ROOT / "docs"
DOCS_ASSETS = DOCS / "assets"
DOCS_ASSETS.mkdir(parents=True, exist_ok=True)

GITHUB_USER = "hurtadochris9-web"
REPO_SLUG = "caracteristicas-de-barra-de-chocolate-ei"
REPO_URL = f"https://github.com/{GITHUB_USER}/{REPO_SLUG}"
PAGES_URL = f"https://{GITHUB_USER}.github.io/{REPO_SLUG}/"


def fmt_num(val: float, dec: int = 3) -> str:
    return f"{val:.{dec}f}".replace(".", ",")


def fmt_p(p: float) -> str:
    if p < 0.0001:
        return "&lt; 0,0001"
    if p < 0.001:
        return f"{p:.4f}".replace(".", ",")
    return f"{p:.3f}".replace(".", ",")


def fmt_p_eq(p: float) -> str:
    if p < 0.0001:
        return "p &lt; 0,0001"
    if p < 0.001:
        return f"p = {p:.4f}".replace(".", ",")
    return f"p = {p:.3f}".replace(".", ",")


def fmt_p_md(p: float) -> str:
    if p < 0.0001:
        return "p < 0,0001"
    if p < 0.001:
        return f"p = {p:.4f}".replace(".", ",")
    return f"p = {p:.3f}".replace(".", ",")


def build_ingredient_rows(df: pd.DataFrame) -> str:
    rows = []
    for _, r in df.sort_values("diff_mean").iterrows():
        sig = "Sí" if r["significant_holm_005"] else "No"
        badge_cls = "badge-pos" if r["significant_holm_005"] and r["diff_mean"] > 0 else ("badge-neg" if r["significant_holm_005"] else "badge-ns")
        rows.append(
            f"""<tr>
              <td>{html.escape(str(r['ingredient_label']))}</td>
              <td class="num">{int(r['n_present'])} ({fmt_num(r['pct_present'], 1)}%)</td>
              <td class="num">{fmt_num(r['mean_present'], 3)}</td>
              <td class="num">{fmt_num(r['mean_absent'], 3)}</td>
              <td class="num"><strong>{fmt_num(r['diff_mean'], 3) if r['diff_mean'] < 0 else '+' + fmt_num(r['diff_mean'], 3)}</strong></td>
              <td class="num">{fmt_num(r['rank_biserial'], 3)}</td>
              <td class="num">{fmt_p(r['p_holm'])}</td>
              <td class="center"><span class="badge {badge_cls}">{sig}</span></td>
            </tr>"""
        )
    return "\n".join(rows)


def build_cocoa_rows(df: pd.DataFrame) -> str:
    rows = []
    for _, r in df.iterrows():
        rows.append(
            f"""<tr>
              <td>{html.escape(str(r['cocoa_bin']))}</td>
              <td class="num">{int(r['n'])}</td>
              <td class="num">{fmt_num(r['mean'], 3)}</td>
              <td class="num">{fmt_num(r['median'], 2)}</td>
              <td class="num">{fmt_num(r['std'], 3)}</td>
              <td class="num">{fmt_num(r['q1'], 2)} – {fmt_num(r['q3'], 2)}</td>
            </tr>"""
        )
    return "\n".join(rows)


def build_geo_rows(df: pd.DataFrame, col_name: str, extra_blend: pd.Series | None = None) -> str:
    rows = []
    for _, r in df.sort_values("mean", ascending=False).iterrows():
        diff = r["diff_from_global_mean"]
        diff_s = fmt_num(diff, 3) if diff < 0 else "+" + fmt_num(diff, 3)
        rows.append(
            f"""<tr>
              <td>{html.escape(str(r[col_name]))}</td>
              <td class="num">{int(r['n'])}</td>
              <td class="num">{fmt_num(r['mean'], 3)}</td>
              <td class="num">{fmt_num(r['median'], 2)}</td>
              <td class="num">{diff_s}</td>
            </tr>"""
        )
    if extra_blend is not None:
        diff = extra_blend["diff_from_global_mean"]
        diff_s = fmt_num(diff, 3) if diff < 0 else "+" + fmt_num(diff, 3)
        rows.append(
            f"""<tr class="blend-row">
              <td>Blend / mezcla (aparte)</td>
              <td class="num">{int(extra_blend['n'])}</td>
              <td class="num">{fmt_num(extra_blend['mean'], 3)}</td>
              <td class="num">{fmt_num(extra_blend['median'], 2)}</td>
              <td class="num">{diff_s}</td>
            </tr>"""
        )
    return "\n".join(rows)


def build_taste_rows(df: pd.DataFrame) -> str:
    rows = []
    for _, r in df.iterrows():
        diff = r["diff_from_global_mean"]
        diff_s = fmt_num(diff, 3) if diff < 0 else "+" + fmt_num(diff, 3)
        sig = "Sí" if r["significant_holm_005"] else "No"
        badge_cls = "badge-pos" if r["significant_holm_005"] and diff > 0 else ("badge-neg" if r["significant_holm_005"] else "badge-ns")
        rows.append(
            f"""<tr>
              <td><code>{html.escape(str(r['taste']))}</code></td>
              <td class="num">{int(r['n_present'])}</td>
              <td class="num">{fmt_num(r['mean_present'], 3)}</td>
              <td class="num">{diff_s}</td>
              <td class="num">{fmt_p(r['p_holm'])}</td>
              <td class="center"><span class="badge {badge_cls}">{sig}</span></td>
            </tr>"""
        )
    return "\n".join(rows)


def main() -> None:
    # Copy PNG figures into docs/assets/ so GitHub Pages serves from docs/ cleanly
    for png in sorted(FIGS.glob("*.png")):
        shutil.copy2(png, DOCS_ASSETS / png.name)

    with open(TABLES / "cleaning_report.json", encoding="utf-8") as f:
        clean = json.load(f)
    with open(TABLES / "analysis_summary.json", encoding="utf-8") as f:
        s = json.load(f)

    cocoa_df = pd.read_csv(TABLES / "q2_rating_by_cocoa_bin.csv")
    ing_df = pd.read_csv(TABLES / "q2_ingredient_tests.csv")
    origins_n20 = pd.read_csv(TABLES / "q3_bean_origins_n20.csv")
    origins_all = pd.read_csv(TABLES / "q3_bean_origins_all.csv")
    blend_row = origins_all[origins_all["country_of_bean_origin"] == "Blend"].iloc[0]
    locs_n20 = pd.read_csv(TABLES / "q3_company_locations_n20.csv")
    tastes_n20 = pd.read_csv(TABLES / "q4_taste_notes_n20.csv")
    top8 = tastes_n20.head(8)
    bot8 = tastes_n20.tail(8)

    g = s["global_rating"]
    ing_map_diff = {r["ingredient_col"]: r["diff_mean"] for _, r in ing_df.iterrows()}
    cocoa_70_mean = float(cocoa_df.loc[cocoa_df["cocoa_bin"] == "70%", "mean"].iloc[0])
    usa_n = int(locs_n20.loc[locs_n20["company_location"] == "USA", "n"].iloc[0])
    def fmt_signed(val: float) -> str:
        return fmt_num(val, 3) if val < 0 else "+" + fmt_num(val, 3)
    page = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Características de barra de chocolate - EI</title>
  <style>
    :root {{
      --cocoa-dark: #2E1A12;
      --cocoa-mid: #5C3A28;
      --caramel: #B87A4B;
      --cream: #FAF7F2;
      --card: #FFFFFF;
      --border: #E3DAD0;
      --text: #31231C;
      --muted: #6C5D54;
      --pos: #2C6E63;
      --pos-bg: #E6F2F0;
      --neg: #B24337;
      --neg-bg: #F9E9E7;
      --ns-bg: #EFECE8;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      background: var(--cream);
      color: var(--text);
      line-height: 1.6;
    }}
    header {{
      background: linear-gradient(135deg, #2E1A12 0%, #523222 100%);
      color: #FAF7F2;
      padding: 3.2rem 1.5rem 2.6rem;
      border-bottom: 4px solid var(--caramel);
    }}
    .container {{
      max-width: 1100px;
      margin: 0 auto;
      padding: 0 1.25rem;
    }}
    .eyebrow {{
      font-size: 0.78rem;
      letter-spacing: 0.12em;
      text-transform: uppercase;
      color: #E7C3A3;
      font-weight: 600;
      margin-bottom: 0.6rem;
    }}
    header h1 {{
      margin: 0 0 0.75rem;
      font-size: clamp(1.8rem, 3.6vw, 2.55rem);
      line-height: 1.18;
    }}
    header p.lead {{
      margin: 0;
      max-width: 780px;
      color: #EFE5DA;
      font-size: 1.04rem;
    }}
    nav.toc {{
      background: #FFFFFF;
      border-bottom: 1px solid var(--border);
      position: sticky;
      top: 0;
      z-index: 10;
    }}
    nav.toc .container {{
      display: flex;
      gap: 1.1rem;
      overflow-x: auto;
      padding: 0.72rem 1.25rem;
    }}
    nav.toc a {{
      color: var(--cocoa-mid);
      text-decoration: none;
      font-size: 0.88rem;
      font-weight: 600;
      white-space: nowrap;
    }}
    nav.toc a:hover {{ color: var(--caramel); }}
    main {{ padding: 2rem 0 3.5rem; }}
    section {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 1.75rem 1.85rem;
      margin-bottom: 1.6rem;
      box-shadow: 0 2px 10px rgba(46, 26, 18, 0.04);
    }}
    h2 {{
      margin: 0 0 0.35rem;
      color: var(--cocoa-dark);
      font-size: 1.38rem;
      border-left: 4px solid var(--caramel);
      padding-left: 0.7rem;
    }}
    h3 {{
      margin: 1.35rem 0 0.5rem;
      color: var(--cocoa-mid);
      font-size: 1.05rem;
    }}
    .sec-sub {{
      margin: 0 0 1.2rem;
      color: var(--muted);
      font-size: 0.94rem;
    }}
    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(185px, 1fr));
      gap: 0.9rem;
      margin-top: 1rem;
    }}
    .kpi {{
      background: var(--cream);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 0.95rem 1.05rem;
    }}
    .kpi .label {{
      font-size: 0.78rem;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--muted);
      font-weight: 600;
    }}
    .kpi .value {{
      font-size: 1.55rem;
      font-weight: 700;
      color: var(--cocoa-dark);
      margin: 0.15rem 0;
    }}
    .kpi .hint {{
      font-size: 0.82rem;
      color: var(--muted);
    }}
    .findings {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
      gap: 0.9rem;
      margin-top: 1.1rem;
    }}
    .finding-card {{
      border: 1px solid var(--border);
      border-top: 3px solid var(--cocoa-mid);
      border-radius: 8px;
      padding: 0.9rem 1rem;
      background: #FFFDFA;
      font-size: 0.92rem;
    }}
    figure {{
      margin: 1.15rem 0 1.25rem;
      text-align: center;
    }}
    figure img {{
      width: 100%;
      height: auto;
      border-radius: 8px;
      border: 1px solid var(--border);
      background: #FAF8F5;
    }}
    figcaption {{
      margin-top: 0.45rem;
      font-size: 0.84rem;
      color: var(--muted);
    }}
    .table-wrap {{
      overflow-x: auto;
      margin: 0.9rem 0;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 0.89rem;
    }}
    th, td {{
      padding: 0.55rem 0.65rem;
      border-bottom: 1px solid var(--border);
      text-align: left;
    }}
    th {{
      background: #F4EEE6;
      color: var(--cocoa-dark);
      font-weight: 700;
      font-size: 0.82rem;
      text-transform: uppercase;
      letter-spacing: 0.03em;
    }}
    td.num, th.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
    td.center, th.center {{ text-align: center; }}
    tr.blend-row td {{ background: #F7F3EE; font-style: italic; }}
    .badge {{
      display: inline-block;
      padding: 0.12rem 0.5rem;
      border-radius: 999px;
      font-size: 0.76rem;
      font-weight: 700;
    }}
    .badge-pos {{ background: var(--pos-bg); color: var(--pos); }}
    .badge-neg {{ background: var(--neg-bg); color: var(--neg); }}
    .badge-ns {{ background: var(--ns-bg); color: var(--muted); }}
    .two-col {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
      gap: 1.25rem;
    }}
    .callout {{
      background: #F7F1E8;
      border-left: 4px solid var(--caramel);
      padding: 0.85rem 1rem;
      border-radius: 6px;
      font-size: 0.92rem;
      margin-top: 0.9rem;
    }}
    ul.clean-list {{ padding-left: 1.2rem; margin: 0.4rem 0; }}
    ul.clean-list li {{ margin-bottom: 0.35rem; }}
    code {{
      background: #F2ECE4;
      padding: 0.1rem 0.32rem;
      border-radius: 4px;
      font-size: 0.86em;
    }}
    footer {{
      background: var(--cocoa-dark);
      color: #DDD0C3;
      padding: 1.8rem 1.25rem;
      font-size: 0.86rem;
      text-align: center;
    }}
    footer a {{ color: #E7C3A3; }}
  </style>
</head>
<body>
  <header>
    <div class="container">
      <div class="eyebrow">Trabajo de curso · Ciencia de datos (Python)</div>
      <h1>Características de barra de chocolate - EI</h1>
      <p class="lead">
        ¿Qué características de una barra de chocolate —porcentaje de cacao, ingredientes, origen del grano, país del fabricante, año de evaluación y notas de cata— se asocian con su calificación (<code>rating</code>)?
      </p>
    </div>
  </header>

  <nav class="toc">
    <div class="container">
      <a href="#resumen">Resumen</a>
      <a href="#calidad">Datos y limpieza</a>
      <a href="#p1">1. Distribución y años</a>
      <a href="#p2">2. Cacao e ingredientes</a>
      <a href="#p3">3. Geografía</a>
      <a href="#p4">4. Notas de cata</a>
      <a href="#limitaciones">Limitaciones</a>
    </div>
  </nav>

  <main class="container">
    <section id="resumen">
      <h2>Resumen ejecutivo</h2>
      <p class="sec-sub">
        Análisis v1 basado exclusivamente en estadística descriptiva, correlaciones y pruebas de comparación no paramétricas (sin modelos predictivos). Todas las cifras y gráficos estáticos fueron generados por código reproducible en Python.
      </p>
      <div class="kpi-grid">
        <div class="kpi">
          <div class="label">Barras evaluadas</div>
          <div class="value">{s['n_total']:,}</div>
          <div class="hint">Periodo 2006–2020 · 0 duplicados</div>
        </div>
        <div class="kpi">
          <div class="label">Calificación media</div>
          <div class="value">{fmt_num(g['mean'], 3)}</div>
          <div class="hint">Mediana {fmt_num(g['median'], 2)} · DE {fmt_num(g['std'], 3)}</div>
        </div>
        <div class="kpi">
          <div class="label">Rango cacao (%)</div>
          <div class="value">42% – 100%</div>
          <div class="hint">Mediana {fmt_num(s['q2_cocoa']['cocoa_median'], 1)}% · Media {fmt_num(s['q2_cocoa']['cocoa_mean'], 2)}%</div>
        </div>
        <div class="kpi">
          <div class="label">Notas significativas</div>
          <div class="value">{s['q4_tastes']['significant_tastes_holm_005']} / {s['q4_tastes']['eligible_tastes_n20']}</div>
          <div class="hint">Descriptores con n ≥ 20 (p<sub>Holm</sub> &lt; 0,05)</div>
        </div>
      </div>

      <div class="findings">
        <div class="finding-card">
          <strong>% de cacao e ingredientes importan (efecto moderado-pequeño):</strong>
          barras alrededor de 70% promedian más alto; mayor número de ingredientes y la presencia de <em>vainilla</em>, <em>edulcorante sin azúcar</em> o <em>lecitina</em> se asocian con calificaciones más bajas.
        </div>
        <div class="finding-card">
          <strong>El país de origen por sí solo no diferencia el rating:</strong>
          entre los {s['q3_bean_origin']['k_groups']} orígenes con n ≥ 20 no hay diferencias significativas (Kruskal-Wallis {fmt_p_eq(s['q3_bean_origin']['kruskal_p'])}).
        </div>
        <div class="finding-card">
          <strong>El país del fabricante sí muestra diferencias:</strong>
          entre los {s['q3_company_location']['k_groups']} países con n ≥ 20, Kruskal-Wallis {fmt_p_eq(s['q3_company_location']['kruskal_p'])} (ε² = {fmt_num(s['q3_company_location']['kruskal_eps2'], 3)}).
        </div>
        <div class="finding-card">
          <strong>Las notas de cata son la señal descriptiva más clara:</strong>
          términos como <code>complex</code>, <code>creamy</code> o <code>cherry</code> acompañan ratings altos; <code>off notes</code>, <code>burnt</code> o <code>rubber</code> acompañan los más bajos.
        </div>
      </div>
    </section>

    <section id="calidad">
      <h2>Datos y limpieza</h2>
      <p class="sec-sub">
        Fuente: <a href="https://www.kaggle.com/datasets/soroushghaderi/chocolate-bar-2020?resource=download" target="_blank" rel="noopener">Kaggle — Chocolate Bar 2020</a>. Los datos crudos en <code>data/raw/chocolate.csv</code> permanecen sin modificar.
      </p>
      <div class="two-col">
        <div>
          <h3>Auditoría inicial y validación</h3>
          <ul class="clean-list">
            <li>Filas antes / después de limpiar: <strong>{clean['rows_before']:,} → {clean['rows_after']:,}</strong> ({clean['rows_removed']} eliminadas).</li>
            <li>Columna de índice sin nombre eliminada en <code>chocolate_clean.csv</code> ({clean['cols_before']} columnas crudas → 20 variables de análisis + columnas de trazabilidad).</li>
            <li>Duplicados exactos y por clave compuesta: <strong>{clean['exact_duplicates_after']}</strong> y <strong>{clean['key_duplicates_after']}</strong>. Se hallaron 4 barras evaluadas en años/referencias distintas (8 filas), conservadas por ser reseñas legítimas distintas.</li>
            <li>Vacíos únicamente en notas de cata opcionales: <code>second_taste</code> (77), <code>third_taste</code> (620) y <code>fourth_taste</code> (1.982). No se imputaron.</li>
            <li>Discrepancias entre <code>counts_of_ingredients</code> y las 7 banderas binarias: <strong>{clean['ingredient_count_mismatch_after']}</strong>.</li>
          </ul>
        </div>
        <div>
          <h3>Correcciones y estandarizaciones aplicadas</h3>
          <ul class="clean-list">
            <li><strong>Error de tipeo en columna <code>vanilla</code>:</strong> mapeo explícito de <code>have_vanila</code> / <code>have_not_vanila</code> a binario <code>1/0</code>.</li>
            <li><strong>Orígenes del grano:</strong> {clean['bean_origin_unique_before']} → {clean['bean_origin_unique_after']} categorías ({clean['bean_origin_rows_standardized']} filas estandarizadas), incluyendo <code>Bolvia → Bolivia</code> ({clean['bolvia_fixed_rows']} fila), <code>Sulawesi/Sumatra → Indonesia</code>, <code>Tobago/Trinidad → Trinidad &amp; Tobago</code> y <code>Principe/Sao tome → Sao Tome &amp; Principe</code>.</li>
            <li><strong>Ubicación del fabricante:</strong> {clean['company_location_unique_before']} → {clean['company_location_unique_after']} categorías ({clean['company_location_rows_standardized']} filas estandarizadas), unificando <code>U.S.A → USA</code> y <code>U.k./Scotland/Wales → UK</code>.</li>
            <li><strong>Notas de cata:</strong> {clean['taste_mentions_normalized']} menciones normalizadas con diccionario conservador de errores y variantes (p. ej. <code>smokey/smoke → smoky</code>, <code>choco/chocolaty/chocolatey → chocolate</code>, <code>sliglty dry → slightly dry</code>).</li>
            <li><strong>Valor atípico conservado:</strong> 1 fila con <code>rating = 2,6</code> (Definite, 2018) fuera de la escala de pasos de 0,25; se mantuvo documentada sin alterar.</li>
          </ul>
        </div>
      </div>
    </section>

    <section id="p1">
      <h2>1. Distribución de calificaciones y evolución temporal (2006–2020)</h2>
      <p class="sec-sub">
        La mayoría de las barras se concentra entre 3,00 y 3,50 puntos. Aunque existen diferencias globales entre años (Kruskal-Wallis {fmt_p_eq(s['q1_year']['kruskal_p'])}, ε² = {fmt_num(s['q1_year']['kruskal_eps2'], 3)}), no hay una tendencia monotónica clara en el tiempo (Spearman ρ = {fmt_num(s['q1_year']['spearman_rho'], 3)}, {fmt_p_eq(s['q1_year']['spearman_p'])}).
      </p>
      <figure>
        <img src="assets/01_rating_distribution.png" alt="Distribución de las calificaciones de barras de chocolate" />
        <figcaption>Figura 1. Histograma de calificaciones en escala 1–4 (n = 2.224).</figcaption>
      </figure>
      <figure>
        <img src="assets/02_rating_by_year.png" alt="Evolución anual de la calificación y volumen de reseñas" />
        <figcaption>Figura 2. Mediana, media y rango intercuartílico por año junto al conteo de reseñas.</figcaption>
      </figure>
    </section>

    <section id="p2">
      <h2>2. Porcentaje de cacao e ingredientes</h2>
      <p class="sec-sub">
        El porcentaje de cacao presenta una correlación negativa débil pero significativa (Spearman ρ = {fmt_num(s['q2_cocoa']['spearman_rho'], 3)}, {fmt_p_eq(s['q2_cocoa']['spearman_p'])}); por tramos, el punto máximo está en 70% y las colas (&le;60% y 80–100%) obtienen las medias más bajas.
      </p>
      <figure>
        <img src="assets/03_rating_by_cocoa.png" alt="Calificación según tramo de porcentaje de cacao" />
        <figcaption>Figura 3. Distribución de calificaciones por tramos de porcentaje de cacao (n = 2.224).</figcaption>
      </figure>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Tramo % cacao</th>
              <th class="num">n</th>
              <th class="num">Media</th>
              <th class="num">Mediana</th>
              <th class="num">DE</th>
              <th class="num">Q1 – Q3</th>
            </tr>
          </thead>
          <tbody>
            {build_cocoa_rows(cocoa_df)}
          </tbody>
        </table>
      </div>

      <h3>Cantidad y presencia de ingredientes</h3>
      <p class="sec-sub">
        La columna <code>beans</code> es constante (presente en las 2.224 filas) y se excluye de las comparaciones binarias. La tabla muestra pruebas Mann-Whitney U con ajuste Holm-Bonferroni para los 6 ingredientes restantes.
      </p>
      <figure>
        <img src="assets/04_rating_by_ingredients.png" alt="Relación entre ingredientes y calificación del chocolate" />
        <figcaption>Figura 4. Calificación media por número de ingredientes y diferencia con/sin cada ingrediente.</figcaption>
      </figure>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Ingrediente</th>
              <th class="num">Presente n (%)</th>
              <th class="num">Media con</th>
              <th class="num">Media sin</th>
              <th class="num">Dif. media</th>
              <th class="num">r rank-biserial</th>
              <th class="num">p<sub>Holm</sub></th>
              <th class="center">Sig. (0,05)</th>
            </tr>
          </thead>
          <tbody>
            {build_ingredient_rows(ing_df)}
          </tbody>
        </table>
      </div>
      <div class="callout">
        <strong>Nota metodológica:</strong> la presencia de <em>azúcar</em> y de <em>edulcorante sin azúcar</em> suelen ser excluyentes entre sí, por lo que sus diferencias aparecen casi simétricas en magnitud y signo opuesto.
      </div>
    </section>

    <section id="p3">
      <h2>3. Origen del grano y país del fabricante (n ≥ 20)</h2>
      <p class="sec-sub">
        Para evitar conclusiones inestables por muestras muy pequeñas, solo se comparan categorías con al menos 20 barras evaluadas. <code>Blend</code> (mezclas, n = {s['q3_bean_origin']['blend_vs_single']['n_blend']}) se analiza por separado frente al origen único (Mann-Whitney {fmt_p_eq(s['q3_bean_origin']['blend_vs_single']['p_value'])}).
      </p>
      <figure>
        <img src="assets/05_rating_geography.png" alt="Calificación media según origen del grano y ubicación del fabricante" />
        <figcaption>Figura 5. Comparación de medias frente a la media global ({fmt_num(g['mean'], 3)}) para orígenes y países con n ≥ 20.</figcaption>
      </figure>
      <div class="two-col">
        <div>
          <h3>Origen del grano (KW {fmt_p_eq(s['q3_bean_origin']['kruskal_p'])})</h3>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>País / origen</th>
                  <th class="num">n</th>
                  <th class="num">Media</th>
                  <th class="num">Mediana</th>
                  <th class="num">vs. global</th>
                </tr>
              </thead>
              <tbody>
                {build_geo_rows(origins_n20, "country_of_bean_origin", blend_row)}
              </tbody>
            </table>
          </div>
        </div>
        <div>
          <h3>País del fabricante (KW {fmt_p_eq(s['q3_company_location']['kruskal_p'])})</h3>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>País</th>
                  <th class="num">n</th>
                  <th class="num">Media</th>
                  <th class="num">Mediana</th>
                  <th class="num">vs. global</th>
                </tr>
              </thead>
              <tbody>
                {build_geo_rows(locs_n20, "company_location")}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </section>

    <section id="p4">
      <h2>4. Notas de cata asociadas a calificaciones altas y bajas</h2>
      <p class="sec-sub">
        De {s['q4_tastes']['unique_normalized_tastes']} descriptores únicos normalizados, {s['q4_tastes']['eligible_tastes_n20']} aparecieron en al menos 20 barras. {s['q4_tastes']['significant_tastes_holm_005']} mostraron diferencias estadísticamente significativas frente a barras sin esa nota (Mann-Whitney U, ajuste Holm-Bonferroni). Además, el número de notas registradas se correlaciona muy débilmente en sentido negativo con <code>rating</code> (Spearman ρ = {fmt_num(s['q4_tastes']['taste_count_spearman_rho'], 3)}, {fmt_p_eq(s['q4_tastes']['taste_count_spearman_p'])}).
      </p>
      <figure>
        <img src="assets/06_taste_notes_divergence.png" alt="Notas de cata más asociadas a calificaciones altas y bajas" />
        <figcaption>Figura 6. Top 12 y bottom 12 descriptores de cata (n ≥ 20) ordenados por diferencia respecto a la media global.</figcaption>
      </figure>
      <div class="two-col">
        <div>
          <h3>8 notas asociadas a ratings más altos</h3>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Nota</th>
                  <th class="num">n</th>
                  <th class="num">Media</th>
                  <th class="num">vs. global</th>
                  <th class="num">p<sub>Holm</sub></th>
                  <th class="center">Sig.</th>
                </tr>
              </thead>
              <tbody>
                {build_taste_rows(top8)}
              </tbody>
            </table>
          </div>
        </div>
        <div>
          <h3>8 notas asociadas a ratings más bajos</h3>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Nota</th>
                  <th class="num">n</th>
                  <th class="num">Media</th>
                  <th class="num">vs. global</th>
                  <th class="num">p<sub>Holm</sub></th>
                  <th class="center">Sig.</th>
                </tr>
              </thead>
              <tbody>
                {build_taste_rows(bot8.sort_values("diff_from_global_mean"))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </section>

    <section id="limitaciones">
      <h2>Limitaciones y alcance futuro (v2)</h2>
      <ul class="clean-list">
        <li><strong>Asociación ≠ causalidad:</strong> este estudio compara grupos y mide correlaciones; no demuestra que añadir o quitar un ingrediente o cambiar el país fabricante cause una mejora en la calificación.</li>
        <li><strong>Sesgo de evaluación y muestra:</strong> las reseñas corresponden a un periodo (2006–2020) y a un panel concreto; los fabricantes de EE. UU. representan una proporción elevada ({usa_n} de {s['n_total']:,} barras).</li>
        <li><strong>Variables omitidas:</strong> no se dispone de precio, método de fermentación/tueste, variedad genética del cacao ni preferencias de consumidores masivos.</li>
        <li><strong>Próximos pasos (v2):</strong> modelos multivariantes explicativos/predictivos para evaluar el efecto conjunto de las variables y análisis de texto más profundo sobre las notas de cata y nombres de finca.</li>
      </ul>
    </section>
  </main>

  <footer>
    <div class="container">
      Repositorio: <a href="{REPO_URL}" target="_blank" rel="noopener">{REPO_SLUG}</a> ·
      Fuente de datos: <a href="https://www.kaggle.com/datasets/soroushghaderi/chocolate-bar-2020?resource=download" target="_blank" rel="noopener">Kaggle — Chocolate Bar 2020</a><br />
      Todos los cálculos y gráficos estáticos PNG fueron generados con Python (<code>pandas</code>, <code>numpy</code>, <code>scipy</code>, <code>matplotlib</code>, <code>seaborn</code>).
    </div>
  </footer>
</body>
</html>
"""

    (DOCS / "index.html").write_text(page, encoding="utf-8")

    readme = f"""# Características de barra de chocolate - EI

Trabajo de curso en Python que analiza qué características de una barra de chocolate —porcentaje de cacao, ingredientes, origen del grano, país del fabricante, año de evaluación y notas de cata— se asocian con su calificación (`rating`).

- **Página publicada (GitHub Pages):** {PAGES_URL}
- **Fuente de datos:** [Kaggle — Chocolate Bar 2020](https://www.kaggle.com/datasets/soroushghaderi/chocolate-bar-2020?resource=download) (2.224 barras evaluadas entre 2006 y 2020).
- **Alcance v1:** estadística descriptiva, correlaciones y pruebas no paramétricas de comparación entre grupos (sin modelos predictivos) y gráficos estáticos en PNG.

## Principales hallazgos (ejecución real en Python)

- **Distribución global (`n = {s['n_total']}`):** media `{fmt_num(g['mean'], 3)}`, mediana `{fmt_num(g['median'], 2)}`, desviación estándar `{fmt_num(g['std'], 3)}`, rango `1,0–4,0` (se conserva 1 registro documentado con `rating = 2,6`).
- **Porcentaje de cacao:** correlación negativa débil pero significativa (`Spearman ρ = {fmt_num(s['q2_cocoa']['spearman_rho'], 3)}`, `{fmt_p_md(s['q2_cocoa']['spearman_p'])}`); el tramo de `70%` obtiene la media más alta (`{fmt_num(cocoa_70_mean, 2)}`).
- **Ingredientes:** la cantidad de ingredientes muestra correlación negativa débil (`ρ = {fmt_num(s['q2_ingredient_count']['spearman_rho'], 3)}`). En comparaciones con/sin ingrediente (Mann-Whitney U, Holm-Bonferroni), la vainilla (`{fmt_signed(ing_map_diff['vanilla'])}`), el edulcorante sin azúcar (`{fmt_signed(ing_map_diff['sweetener_without_sugar'])}`) y la lecitina (`{fmt_signed(ing_map_diff['lecithin'])}`) se asocian con ratings menores, mientras que el azúcar (`{fmt_signed(ing_map_diff['sugar'])}`) se asocia con ratings mayores (suelen ser excluyentes).
- **Geografía (`n ≥ 20`):** entre los `{s['q3_bean_origin']['k_groups']}` orígenes de grano no hay diferencias significativas (`Kruskal-Wallis {fmt_p_md(s['q3_bean_origin']['kruskal_p'])}`), mientras que entre los `{s['q3_company_location']['k_groups']}` países de fabricantes sí (`{fmt_p_md(s['q3_company_location']['kruskal_p'])}`, `ε² = {fmt_num(s['q3_company_location']['kruskal_eps2'], 3)}`).
- **Notas de cata (`n ≥ 20`):** `{s['q4_tastes']['significant_tastes_holm_005']}` de `{s['q4_tastes']['eligible_tastes_n20']}` descriptores muestran diferencias significativas tras Holm-Bonferroni (altas: `complex`, `cherry`, `smooth`, `creamy`; bajas: `off notes`, `burnt`, `rubber`, `pungent`).

## Estructura del repositorio

```text
data/raw/         chocolate.csv original (solo lectura)
data/clean/       chocolate_clean.csv generado por código
analysis/         scripts .py reproducibles (01_explore → 05_build_site)
outputs/tables/   tablas CSV y resúmenes JSON generados por Python
outputs/figures/  gráficos estáticos PNG generados por Python
docs/             página estática (index.html + assets/) para GitHub Pages
```

## Cómo reproducir el análisis

```bash
pip install -r requirements.txt
python analysis/01_explore.py
python analysis/02_clean.py
python analysis/03_analyze.py
python analysis/04_visualize.py
python analysis/05_build_site.py
```

## Documentación del proyecto

- [`especificacion.md`](especificacion.md) — pregunta principal, alcance v1 y criterios de aceptación.
- [`datos.md`](datos.md) — fuente, diccionario de variables, calidad y reglas de limpieza.
- [`memory.md`](memory.md) — estado, decisiones confirmadas y registro de verificaciones.
- [`AGENTS.md`](AGENTS.md) — instrucciones y reglas de reproducibilidad para agentes.

*Nota: los resultados expresan asociaciones estadísticas sobre este conjunto de datos, no relaciones causales.*
"""
    (ROOT / "README.md").write_text(readme, encoding="utf-8")

    print(f"Built {DOCS / 'index.html'} ({(DOCS / 'index.html').stat().st_size:,} bytes)")
    print(f"Copied {len(list(DOCS_ASSETS.glob('*.png')))} PNG assets to {DOCS_ASSETS}")
    print(f"Built {ROOT / 'README.md'} ({(ROOT / 'README.md').stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
