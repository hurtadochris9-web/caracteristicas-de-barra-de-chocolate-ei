# Memoria del proyecto (`memory.md`)

**Última actualización:** 2026-12-19

## Estado actual

- **Fase:** Etapas **Obtener**, **Limpiar**, **Analizar**, **Visualizar** y construcción local de **Publicar** (`docs/index.html`, `README.md`) completadas y verificadas.
- **Pendiente:** Autenticar GitHub CLI (`gh auth login`) en la cuenta `hurtadochris9-web`, configurar identidad de Git, hacer commit/push al repositorio nuevo (`caracteristicas-de-barra-de-chocolate-ei`), habilitar GitHub Pages desde `docs/` y verificar la URL pública.

## Decisiones confirmadas

- **Propósito / audiencia:** Trabajo de curso.
- **Pregunta principal:** ¿Qué características de una barra de chocolate (porcentaje de cacao, ingredientes, origen del grano, país del fabricante, año y notas de cata) se asocian con su calificación (`rating`)?
- **Alcance estadístico v1:** Solo estadística descriptiva, correlaciones y pruebas de comparación entre grupos (sin modelos predictivos).
- **Lenguaje y librerías:** Python (`pandas`, `numpy`, `scipy`, `matplotlib`, `seaborn`).
- **Tipo de gráficos:** Solo gráficos estáticos (PNG).
- **Fuente:** Kaggle — *Chocolate Bar 2020*: https://www.kaggle.com/datasets/soroushghaderi/chocolate-bar-2020?resource=download
- **Cuenta GitHub destino:** `hurtadochris9-web` (confirmada en captura de pantalla).
- **Repositorio destino (nuevo):** `Características de barra de chocolate - EI` → slug `caracteristicas-de-barra-de-chocolate-ei` (`https://github.com/hurtadochris9-web/caracteristicas-de-barra-de-chocolate-ei`).
- **Despliegue:** GitHub Pages sirviendo `docs/` (`https://hurtadochris9-web.github.io/caracteristicas-de-barra-de-chocolate-ei/`).

## Comprobaciones ejecutadas

| Etapa | Comprobación | Resultado esperado | Estado |
| --- | --- | --- | --- |
| Inspección inicial | Conteo de filas y columnas de `chocolate.csv` (PowerShell) | Conocer tamaño y estructura real | Hecho: `2.224` filas, `21` columnas (primera sin encabezado). |
| Inspección inicial | Rango temporal y variables numéricas | Validar cobertura y rangos | Hecho: `review_date` 2006–2020; `cocoa_percent` 42–100; `rating` 1.0–4.0 (media `3.199`, 1 fila en `2.6`); `counts_of_ingredients` 1–6. |
| Inspección inicial | Vacíos, duplicados exactos y consistencia de ingredientes | Detectar problemas tempranos | Hecho: vacíos solo en `second_taste` (77), `third_taste` (620), `fourth_taste` (1.982); `0` duplicados exactos y `0` por clave compuesta; `0` discrepancias en `counts_of_ingredients`; `beans` constante (`have_bean`). |
| Inspección inicial | Revisión de errores de tipeo visibles | Identificar reglas de limpieza | Hecho: `have_vanila`/`have_not_vanila`, `Bolvia` (1) vs `Bolivia` (71), `Blend` (140), inconsistencias de país/región y capitalización, y typos en notas de cata (`sliglty dry`, `sublte strawberry`, `alkalyzed notes`, etc.). |
| Entorno local | Disponibilidad de Python, Git y GitHub CLI | Herramientas listas para ejecutar scripts y subir a GitHub | Hecho: **Python 3.14.11** (`C:\Users\USER\AppData\Local\Python\pythoncore-3.14-64\python.exe`) con `pandas 3.1.2`, `numpy 2.5.5`, `scipy 1.18.1`, `matplotlib 3.11.2` y `seaborn 0.13.2` verificados; **Git 2.56.1.windows.2** (`C:\Program Files\Git\cmd\git.exe`) y **GitHub CLI 2.108.0** (`C:\Program Files\GitHub CLI\gh.exe`) instalados y verificados. *(Pendiente: configurar `git config` / `gh auth login` al momento de publicar.)* |
| Obtener | Copiar `chocolate.csv` a `data/raw/chocolate.csv` y verificar integridad | Estructura creada y datos crudos protegidos | Hecho: SHA-256 idéntico (`481.118` bytes); `requirements.txt` y `.gitignore` creados; `analysis/01_explore.py` ejecutado (`2.224` filas, `21` cols crudas, `0` duplicados exactos/clave, `4` pares en reseñas distintas, `rating = 2.6` identificado: Definite 2018). |
| Limpiar | Script Python de limpieza y validación completa | `data/clean/chocolate_clean.csv` y reporte antes/después | Hecho: `analysis/02_clean.py` → `2.224` filas, `30` cols; `company_location` 66→63 (`1.159` filas estandarizadas); `country_of_bean_origin` 62→56 (`418` filas estandarizadas, `Bolvia` corregido); `274` notas normalizadas; `0` discrepancias de ingredientes. |
| Analizar | Script Python con descriptivos y pruebas de las 4 preguntas | Tablas en `outputs/tables/` | Hecho: `analysis/03_analyze.py` → media `3.1986`, mediana `3.25`; cacao `ρ = -0.1005` (`p < 0.0001`); orígenes `n ≥ 20` KW `p = 0.9773` (no sig.); fabricantes `n ≥ 20` KW `p = 0.0010` (`ε² = 0.0127`); `29/59` notas sig. (Holm). |
| Visualizar | Script Python de gráficos estáticos PNG | Gráficos en `outputs/figures/` | Hecho: `analysis/04_visualize.py` → 6 PNG en `outputs/figures/` revisados visualmente (corregidos `wspace` en gráfico 04 y `n = 33` dinámico para 2020 en gráfico 02). |
| Publicar (local) | Construcción de `docs/index.html` y `README.md` | Solo resultados reales de `outputs/` | Hecho: `analysis/05_build_site.py` generó `docs/index.html` (`40.440` bytes), copió 6 PNG a `docs/assets/` y escribió `README.md`. |
| Publicar (remoto) | Repo en GitHub y URL de Pages | Despliegue accesible y verificado | Pendiente: requiere `gh auth login` (actualmente no autenticado) y `git config user.name/user.email`. |

## Preguntas abiertas / prerrequisitos

1. **Autenticación GitHub:** Iniciar sesión con `gh auth login` (cuenta `hurtadochris9-web`) y configurar `user.name` / `user.email` en Git.
2. **Licencia del dataset:** Verificar en la página de Kaggle qué licencia aplica antes de dejar `data/raw/chocolate.csv` en un repositorio público.
3. **Agrupación geográfica aplicada (revisable):** En `analysis/02_clean.py` se agruparon `Scotland`/`Wales` → `UK`, `Sulawesi`/`Sumatra` → `Indonesia`, `Tobago` → `Trinidad & Tobago`, `Principe`/`Sao tome` → `Sao Tome & Principe`, y `Dr congo` → `DR Congo` (se conservan las columnas `*_raw` en `chocolate_clean.csv`). Confirmar si se desea algún ajuste.

## Próximo paso concreto

1. El usuario completa `gh auth login` (en una terminal local o desde aquí si autoriza el flujo del navegador) e indica si el repositorio será público o privado (GitHub Pages en plan gratuito requiere repositorio **público**).
2. Inicializar commit, crear `hurtadochris9-web/caracteristicas-de-barra-de-chocolate-ei`, hacer `git push -u origin main`, activar GitHub Pages (rama `main`, carpeta `/docs`) y verificar por separado el repo y la URL pública.

## Registro de IA

| Fecha | Qué se pidió | Qué se hizo / cambió | Cómo se comprobó |
| --- | --- | --- | --- |
| 2026-12-19 | Plantear propuesta de proyecto de ciencia de datos con `chocolate.csv` (`/inicia-tu-proyecto-datos`) | Se inspeccionó `chocolate.csv` con `read_file` y PowerShell (sin modificarlo) y se propuso alcance v1 con 4 preguntas de análisis, stack Python y GitHub Pages. | Conteos y rangos verificados directamente desde el archivo local (`2.224` filas, 2006–2020, 0 duplicados exactos, typos y valores vacíos listados). |
| 2026-12-19 | Confirmar audiencia (trabajo de curso), alcance (solo descriptiva + pruebas de comparación), fuente (Kaggle), nombre del repo y gráficos estáticos | Se crearon `especificacion.md`, `datos.md`, `AGENTS.md`, `CLAUDE.md` y `memory.md` reflejando las decisiones exactas y dejando el estado pendiente de implementación. | Revisión cruzada de los 5 archivos contra las decisiones confirmadas y contra el perfil real del CSV. |
| 2026-12-19 | Ubicar Python y Git en el equipo | Se localizó Python 3.14.11 (`C:\Users\USER\AppData\Local\Python\pythoncore-3.14-64\python.exe`) con `pandas 3.1.2`, `numpy 2.5.5` y `matplotlib 3.11.2`; faltan `scipy` y `seaborn`. Se confirmó que `git` y `gh` no están instalados. Se actualizó `memory.md`. | Ejecución verificada de `py --list`, `python --version`, `pip list` y búsqueda en `PATH`, rutas estándar y registro de desinstalación. |
| 2026-12-19 | Instalar lo faltante (`scipy`, `seaborn`, Git, GitHub CLI) | Se instalaron `scipy 1.18.1`, `seaborn 0.13.2`, `Git 2.56.1.windows.2` y `gh 2.108.0` (via `pip` y `winget`). Se actualizó `memory.md`. | Verificación exitosa de `git --version`, `gh --version` e importación de `pandas`, `numpy`, `scipy`, `matplotlib` y `seaborn` en Python 3.14.11. |
| 2026-12-19 | Publicar en la cuenta GitHub `hurtadochris9-web` | Se ejecutó todo el pipeline reproducible en Python (`01_explore.py` → `05_build_site.py`): datos crudos copiados, dataset limpio, tablas estadísticas, 6 gráficos PNG (inspeccionados y pulidos), `docs/index.html` y `README.md`. Se preparó `.gitignore` y `requirements.txt`. | SHA-256 idéntico en `data/raw/`, 0 discrepancias, inspección visual de los 6 PNG (se corrigió `n = 26 → 33` en nota de 2020 y solapamiento en gráfico 04). Pendiente `gh auth login` para subir y activar Pages. |
