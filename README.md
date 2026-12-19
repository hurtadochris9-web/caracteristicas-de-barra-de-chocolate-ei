# Características de barra de chocolate - EI

Trabajo de curso en Python que analiza qué características de una barra de chocolate —porcentaje de cacao, ingredientes, origen del grano, país del fabricante, año de evaluación y notas de cata— se asocian con su calificación (`rating`).

- **Página publicada (GitHub Pages):** https://hurtadochris9-web.github.io/caracteristicas-de-barra-de-chocolate-ei/
- **Fuente de datos:** [Kaggle — Chocolate Bar 2020](https://www.kaggle.com/datasets/soroushghaderi/chocolate-bar-2020?resource=download) (2.224 barras evaluadas entre 2006 y 2020).
- **Alcance v1:** estadística descriptiva, correlaciones y pruebas no paramétricas de comparación entre grupos (sin modelos predictivos) y gráficos estáticos en PNG.

## Principales hallazgos (ejecución real en Python)

- **Distribución global (`n = 2224`):** media `3,199`, mediana `3,25`, desviación estándar `0,434`, rango `1,0–4,0` (se conserva 1 registro documentado con `rating = 2,6`).
- **Porcentaje de cacao:** correlación negativa débil pero significativa (`Spearman ρ = -0,101`, `p < 0,0001`); el tramo de `70%` obtiene la media más alta (`3,27`).
- **Ingredientes:** la cantidad de ingredientes muestra correlación negativa débil (`ρ = -0,070`). En comparaciones con/sin ingrediente (Mann-Whitney U, Holm-Bonferroni), la vainilla (`-0,197`), el edulcorante sin azúcar (`-0,209`) y la lecitina (`-0,074`) se asocian con ratings menores, mientras que el azúcar (`+0,212`) se asocia con ratings mayores (suelen ser excluyentes).
- **Geografía (`n ≥ 20`):** entre los `23` orígenes de grano no hay diferencias significativas (`Kruskal-Wallis p = 0,977`), mientras que entre los `20` países de fabricantes sí (`p = 0,001`, `ε² = 0,013`).
- **Notas de cata (`n ≥ 20`):** `29` de `59` descriptores muestran diferencias significativas tras Holm-Bonferroni (altas: `complex`, `cherry`, `smooth`, `creamy`; bajas: `off notes`, `burnt`, `rubber`, `pungent`).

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
