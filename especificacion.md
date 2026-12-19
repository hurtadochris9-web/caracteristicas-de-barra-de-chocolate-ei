# Especificación del proyecto

**Nombre del proyecto / repositorio:** Características de barra de chocolate - EI *(slug sugerido en GitHub: `caracteristicas-de-barra-de-chocolate-ei`)*

## 1. Pregunta principal

**¿Qué características de una barra de chocolate —porcentaje de cacao, ingredientes, origen del grano, país del fabricante, año de evaluación y notas de cata— se asocian con su calificación (`rating`)?**

## 2. Usuario y decisión que apoya

- **Audiencia:** Docentes y evaluadores de un **trabajo de curso** de ciencia de datos (y cualquier lector interesado en visualizar el análisis en la web).
- **Decisión / propósito:** Presentar un estudio reproducible y riguroso que identifique qué variables disponibles muestran diferencias o asociaciones estadísticamente relevantes con la calificación del chocolate, dejando explícitas la calidad de los datos y sus limitaciones.

## 3. Alcance inicial (v1)

- **Lenguaje y librerías:** Python (`pandas`, `numpy`, `scipy`, `matplotlib`, `seaborn`).
- **Visualizaciones:** **Solo gráficos estáticos** en PNG (guardados en `outputs/`), acompañados de tablas resumen en CSV/JSON generadas por código.
- **Análisis:** **Solo estadística descriptiva, correlaciones y pruebas de comparación entre grupos** (sin modelos predictivos).
- **Publicación:** Página web estática en `docs/index.html` desplegada en **GitHub Pages** dentro de un repositorio nuevo en GitHub llamado `Características de barra de chocolate - EI`.

### Qué queda para después (v2)

- Modelos predictivos o explicativos multivariantes (regresión lineal múltiple, árboles, random forest, etc.).
- Procesamiento de lenguaje natural (NLP) avanzado sobre descripciones de texto libre o `specific_bean_origin_or_bar_name`.
- Gráficos interactivos (Plotly, Altair, etc.) o filtros dinámicos avanzados.
- Cruce con fuentes externas (clima, precios de cacao, certificaciones, volumen de producción).

## 4. Flujo de trabajo

`obtener → limpiar → analizar → visualizar → publicar`

| Etapa | Entrada | Proceso (Python) | Salida |
| --- | --- | --- | --- |
| **Obtener** | `chocolate.csv` en la raíz del proyecto | Copiar sin modificar a `data/raw/chocolate.csv` y documentar fuente, fecha y hash/tamaño. | `data/raw/chocolate.csv` |
| **Limpiar** | `data/raw/chocolate.csv` | Auditoría de tipos, nulos, duplicados (exactos y parciales), valores fuera de rango, errores de tipeo (`have_vanila`, `Bolvia`, notas de cata) e inconsistencias de país/mayúsculas. | `data/clean/chocolate_clean.csv` y reporte de limpieza en `outputs/` |
| **Analizar** | `data/clean/chocolate_clean.csv` | Estadística descriptiva global y por grupo, correlaciones (Pearson/Spearman) y pruebas de comparación (Mann-Whitney U / Kruskal-Wallis) con tamaño de efecto y `n`. | Tablas CSV/JSON en `outputs/tables/` |
| **Visualizar** | Datos limpios y tablas de `outputs/tables/` | Generación reproducible de gráficos estáticos PNG con título, ejes, unidades, `n` y fuente. | Gráficos PNG en `outputs/figures/` |
| **Publicar** | `outputs/figures/` y `outputs/tables/` | Construcción de `docs/index.html` (solo con resultados generados en `outputs/`), subida al repositorio nuevo en GitHub y despliegue en GitHub Pages. | URL pública activa en GitHub Pages |

## 5. Preguntas de análisis (v1)

| # | Pregunta de análisis | Cálculo estadístico | Tabla / Gráfico estático (PNG) |
| --- | --- | --- | --- |
| 1 | ¿Cómo se distribuye `rating` y cómo ha variado entre 2006 y 2020? | Media, mediana, IQR, desviación estándar, mínimo, máximo, conteo por año y correlación de Spearman entre `review_date` y `rating`. | Histograma de `rating` + gráfico temporal anual (mediana/media con banda IQR y `n` por año) + tabla descriptiva. |
| 2 | ¿Qué relación tienen el porcentaje de cacao, la cantidad de ingredientes y la presencia de cada ingrediente con `rating`? | Correlación (Pearson y Spearman) de `cocoa_percent` y `counts_of_ingredients` con `rating`; comparación con/sin cada ingrediente activo (Mann-Whitney U, diferencia de medianas/medias, valor *p* y `n`; se excluye `beans` por ser constante). | Dispersión/boxplot de `rating` por tramos de % de cacao + gráfico de comparación de `rating` con/sin cada ingrediente + tabla estadística. |
| 3 | ¿Existen diferencias en `rating` según el origen del grano o la ubicación del fabricante? | Prueba global de Kruskal-Wallis y resumen (media, mediana, IQR, `n`) para grupos con muestra suficiente (umbral inicial `n ≥ 20`; `Blend` analizado por separado). | Gráfico de barras/intervalos o boxplots para orígenes y países con `n ≥ 20` + tabla completa ordenada. |
| 4 | ¿Qué notas de cata (`first_taste`–`fourth_taste`) aparecen asociadas a calificaciones altas o bajas? | Normalización básica de texto, frecuencia por descriptor, `rating` medio/mediano y comparación frente al promedio global (para descriptores con `n ≥ 20`). | Gráfico divergente (barras o lollipop) de notas asociadas a calificaciones más altas y más bajas + tabla de frecuencias y promedios. |

## 6. Supuestos y limitaciones

- Las calificaciones provienen de reseñas recopiladas (2006–2020); reflejan evaluación sensorial del periodo y panel de origen, no preferencia universal de consumidores.
- **Asociación ≠ causalidad**: las pruebas de comparación y correlaciones no demuestran que un ingrediente, país o nota *cause* una mejor calificación.
- La ausencia de texto en `second_taste`, `third_taste` y `fourth_taste` indica menos descriptores reportados, no errores de captura.
- Varios países y orígenes tienen muestras muy pequeñas (`n = 1` a `5`), por lo que requieren umbral mínimo para comparaciones robustas.
- El dataset incluye una columna `beans` constante (`have_bean` en las 2.224 filas), sin poder explicativo.
- El archivo original contiene errores de tipeo e inconsistencias (`have_vanila`, `Bolvia`, `Blend`, regiones/países mezclados, errores en notas de cata) que deben normalizarse de forma documentada sin ocultar el dato crudo.

## 7. Criterios de aceptación

| Etapa | Comprobación | Resultado esperado | Estado |
| --- | --- | --- | --- |
| Obtener | Copia íntegra en `data/raw/chocolate.csv` | Mismas 2.224 filas, 21 columnas y tamaño (481.118 bytes) que el archivo original; sin ediciones manuales. | Hecho (SHA-256 idéntico, 481.118 bytes) |
| Limpiar | Conteo antes y después de limpiar | Registro exacto de filas antes (`2.224`) y después; justificación si se elimina o corrige alguna fila. | Hecho (`2.224 → 2.224`, 0 eliminadas) |
| Limpiar | Duplicados | 0 duplicados exactos y revisión documentada de duplicados parciales por clave elegida. | Hecho (0 exactos, 0 clave, 4 pares legítimos en reseñas distintas) |
| Limpiar | Rangos válidos y correcciones | `rating` en [1,0; 4,0], `cocoa_percent` en (0; 100], `review_date` en [2006; 2020], `have_vanila` y `Bolvia` normalizados, inconsistencias de país/región y valor `rating = 2.6` documentados. | Hecho (`outputs/tables/cleaning_report.json`) |
| Analizar | Tablas estadísticas por pregunta | Las 4 preguntas cuentan con CSV/JSON en `outputs/tables/` incluyendo `n`, estadístico, valor *p* (cuando aplique) y breve interpretación verificada. | Hecho (`analysis/03_analyze.py` → `outputs/tables/`) |
| Visualizar | Calidad de gráficos estáticos | Cada gráfico PNG en `outputs/figures/` tiene título, ejes con unidades, tamaño muestral (`n`), leyenda (si aplica) y fuente. | Hecho (6 PNG generados e inspeccionados visualmente) |
| Publicar | Página web estática | `docs/index.html` carga solo resultados generados en `outputs/`, sin cifras inventadas ni gráficos rotos. | Hecho (`docs/index.html` + `docs/assets/*.png`) |
| Publicar | GitHub y GitHub Pages | Repositorio nuevo creado (`Características de barra de chocolate - EI`) y URL pública de GitHub Pages verificada por separado del repositorio. | Pendiente (`gh auth login` requerido) |
