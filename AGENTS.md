# Instrucciones para agentes (`AGENTS.md`)

Proyecto de curso en Python para analizar qué características de una barra de chocolate se asocian con su calificación (`rating`) y publicar gráficos estáticos en GitHub Pages.

## Contexto y lectura obligatoria

Antes de proponer cambios o escribir código, lee:
1. `especificacion.md` (pregunta, alcance v1, preguntas de análisis y criterios de aceptación).
2. `datos.md` (fuente, diccionario de variables, problemas de calidad y reglas de limpieza).
3. `memory.md` (estado actual, decisiones confirmadas y próximo paso).

## Stack y estructura del repositorio

- **Lenguaje y librerías:** Python (`pandas`, `numpy`, `scipy`, `matplotlib`, `seaborn`).
- **Gráficos:** solo estáticos en PNG (no añadir Plotly ni librerías interactivas salvo cambio explícito de alcance).
- **Alcance estadístico v1:** solo estadística descriptiva, correlaciones y pruebas de comparación entre grupos (sin modelos predictivos).
- **Estructura esperada:**
  - `data/raw/` — datos originales (`chocolate.csv`), solo lectura.
  - `data/clean/` — datos limpios generados por código (`chocolate_clean.csv`).
  - `analysis/` — scripts `.py` (auditoría, limpieza, análisis estadístico y generación de gráficos).
  - `outputs/` — tablas (`CSV`/`JSON`) y gráficos estáticos (`PNG`) generados por código.
  - `docs/` — página estática (`index.html`) para GitHub Pages.
  - `README.md` y `requirements.txt`.

## Reglas de trabajo

- **No inventes datos, cifras, valores *p* ni resultados.** Todo número publicado o citado debe venir de la ejecución real de Python sobre los datos.
- **No modifiques `data/raw/`.** Cualquier transformación se escribe en `data/clean/` o `outputs/` mediante scripts reproducibles.
- **Todo cálculo se hace en Python.** La página en `docs/` solo muestra tablas y gráficos generados previamente en `outputs/`.
- **Propón un plan antes de cambiar el alcance** (por ejemplo, si se quisiera añadir modelos predictivos o cambiar de gráficos estáticos a interactivos).
- **Avanza una etapa por vez y verifica cada etapa** contra los criterios de aceptación de `especificacion.md`, registrando los resultados reales y lo pendiente en `memory.md`.
- **Calidad de gráficos:** cada PNG debe tener título descriptivo, ejes con unidades, `n` (tamaño muestral) cuando aplique, y mención de la fuente (Kaggle / *Chocolate Bar 2020*).
- **GitHub y despliegue:** el repositorio nuevo se titula `Características de barra de chocolate - EI`; verifica por separado que el repositorio tenga el código y que la URL pública de GitHub Pages cargue correctamente.
- **Privacidad y seguridad:** no subas credenciales, tokens ni archivos temporales innecesarios.
