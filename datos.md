# Documentación de datos (`datos.md`)

## 1. Fuente y obtención

- **Fuente:** Kaggle — *Chocolate Bar 2020* (por `soroushghaderi`)
- **URL:** https://www.kaggle.com/datasets/soroushghaderi/chocolate-bar-2020?resource=download
- **Fecha de descarga observada:** `2026-12-19` (según fecha de modificación local de `chocolate.csv`, `481.118` bytes)
- **Licencia / términos de uso:** *Pendiente de verificar en la ficha de Kaggle antes de publicar `data/raw/chocolate.csv` en un repositorio público.*
- **Método de obtención:** Descarga directa desde Kaggle y colocación local en `chocolate.csv` (se copiará sin modificar a `data/raw/chocolate.csv` en la etapa de obtención).
- **Datos personales:** No contiene datos personales identificables (solo empresas fabricantes, países y evaluaciones de barras de chocolate).

## 2. Resumen dimensional (inspección inicial verificada)

- **Filas:** `2.224` registros (2.225 líneas incluyendo encabezado).
- **Columnas:** `21` (la primera columna es un índice numérico sin nombre de encabezado).
- **Periodo cubierto:** `2006` – `2020` (`review_date`).
- **Valores únicos clave:** `502` empresas (`company`), `66` ubicaciones (`company_location`), `62` orígenes (`country_of_bean_origin`).

## 3. Diccionario de variables

| Columna original | Tipo esperado | Significado | Unidad / valores observados |
| --- | --- | --- | --- |
| *(sin nombre / índice)* | Entero | Índice numérico de fila del CSV exportado. | `0` a `2223` |
| `ref` | Entero | Identificador de referencia de la reseña. | Entero (mayor = más reciente en general; verificar en Python) |
| `company` | Texto | Nombre del fabricante de la barra. | 502 valores únicos |
| `company_location` | Texto | País o ubicación del fabricante. | 66 valores únicos |
| `review_date` | Entero | Año en que se publicó la reseña. | `2006`–`2020` |
| `country_of_bean_origin` | Texto | País o categoría de origen del grano de cacao (incluye `Blend`). | 62 valores únicos |
| `specific_bean_origin_or_bar_name` | Texto | Región específica, finca, lote o nombre comercial de la barra. | Texto libre |
| `cocoa_percent` | Decimal | Porcentaje de cacao en la barra. | `42.0`–`100.0` (%) |
| `rating` | Decimal | Calificación de la barra de chocolate. | `1.0`–`4.0` (media observada `3.199`; casi todo en pasos de `0.25`) |
| `counts_of_ingredients` | Entero | Cantidad total de ingredientes declarados. | `1`–`6` ingredientes |
| `beans` | Categórica | Presencia de granos de cacao. | Solo `have_bean` (constante) |
| `cocoa_butter` | Categórica binaria | Presencia de manteca de cacao. | `have_cocoa_butter`, `have_not_cocoa_butter` |
| `vanilla` | Categórica binaria | Presencia de vainilla *(con error de tipeo original)*. | `have_vanila`, `have_not_vanila` |
| `lecithin` | Categórica binaria | Presencia de lecitina. | `have_lecithin`, `have_not_lecithin` |
| `salt` | Categórica binaria | Presencia de sal. | `have_salt`, `have_not_salt` |
| `sugar` | Categórica binaria | Presencia de azúcar. | `have_sugar`, `have_not_sugar` |
| `sweetener_without_sugar` | Categórica binaria | Presencia de edulcorante distinto al azúcar. | `have_sweetener_without_sugar`, `have_not_sweetener_without_sugar` |
| `first_taste` | Texto | Primera nota de cata registrada. | 0 vacíos |
| `second_taste` | Texto | Segunda nota de cata registrada. | 77 vacíos |
| `third_taste` | Texto | Tercera nota de cata registrada. | 620 vacíos |
| `fourth_taste` | Texto | Cuarta nota de cata registrada. | 1.982 vacíos |

## 4. Problemas de calidad detectados

Verificados directamente sobre `chocolate.csv` (inspección inicial previa a Python):

- **Valores vacíos:** solo en las columnas de notas de cata (`second_taste`: 77; `third_taste`: 620; `fourth_taste`: 1.982). Interpretación: barras con menos descriptores registrados, no datos corruptos.
- **Duplicados:** `0` duplicados exactos (sin contar índice) y `0` duplicados por clave `(ref, company, review_date, country_of_bean_origin, specific_bean_origin_or_bar_name, cocoa_percent, rating)`. *Pendiente en Python:* verificar duplicados parciales o con diferencias de mayúsculas/espacios.
- **Consistencia de ingredientes:** `0` discrepancias entre `counts_of_ingredients` y la suma de las 7 columnas binarias de ingredientes.
- **Columna constante:** `beans` toma únicamente el valor `have_bean` en las `2.224` filas.
- **Valor atípico en `rating`:** existe **1 fila con `rating = 2.6`**; el resto se ubica en incrementos de `0.25` (`1.0`, `1.5`, `1.75`, `2.0`, `2.25`, `2.5`, `2.75`, `3.0`, `3.25`, `3.5`, `3.75`, `4.0`). *Pendiente:* inspeccionar esa fila antes de decidir si se mantiene tal cual.
- **Errores de tipeo e inconsistencias detectados:**
  - `vanilla`: todo el dataset usa `have_vanila` / `have_not_vanila` (falta una `l`).
  - `country_of_bean_origin`: `Bolvia` (1 fila) vs `Bolivia` (71 filas); `Blend` (140 filas) mezclado con países; `Dr congo` (1) vs `Congo` (11); `Principe` (1) vs `Sao tome` (14) / `Sao tome & principe` (1); `Sulawesi` (1) y `Sumatra` (1) junto a `Indonesia` (17); `Tobago` (1) junto a `Trinidad` (38).
  - Formato/capitalización y países constituyentes: `U.S.A` en `company_location` (948) vs `U.s.a.` en `country_of_bean_origin` (28); `U.k.` (117) junto a `Scotland` (10) y `Wales` (1); `U.a.e.` (4); `Dominican republic`, `Costa rica`, `El salvador`, `New zealand`, `Papua new guinea`, `Puerto rico`, `Sao tome`, `South africa`, `South korea`, `Sri lanka`, `St. lucia`, `St.vincent-grenadines`, `Czech republic`, `Ivory coast`, `Sierra leone`, `Solomon islands`.
  - Notas de cata (`*_taste`): errores visibles en las primeras filas (`sliglty dry`, `sublte strawberry`, `alkalyzed notes`) y variantes ortográficas/sinónimos (`smokey`, `choco`, `chocolaty`, `chocolatey`). *Pendiente:* auditoría completa de frecuencias en Python.

## 5. Reglas de limpieza propuestas (para implementar en Python)

1. Eliminar la columna de índice sin nombre al generar `chocolate_clean.csv` (conservar el archivo crudo intacto en `data/raw/`).
2. Recortar espacios (`strip`) y normalizar mayúsculas/minúsculas en columnas de texto sin sobrescribir el dato original de `data/raw/`.
3. Convertir las 7 columnas binarias de ingredientes a `0`/`1` o booleano (`True`/`False`) y corregir el nombre/valor `vanila` → `vanilla`.
4. Corregir errores de tipeo claros y documentar cada mapeo en un diccionario explícito dentro del script de limpieza (p. ej. `Bolvia` → `Bolivia`, estandarizar `U.S.A` / `U.s.a.` → `USA`, `U.k.` → `UK`, etc.), **decidiendo y registrando** cómo tratar `Blend`, `Scotland`/`Wales`, `Dr congo`, `Sulawesi`/`Sumatra`, `Tobago` y `Principe`.
5. Mantener `rating = 2.6` documentado (sin redondear en silencio) salvo evidencia justificada en la revisión de la fila completa.
6. No imputar notas de cata vacías: conservar `NaN` o cadena vacía y contabilizar el número de notas por barra (derivando una columna opcional `taste_count`).
7. En notas de cata (`*_taste`), crear una versión normalizada (minúsculas, `strip`, corrección explícita solo de errores tipográficos/variantes frecuentes verificadas en Python) manteniendo trazabilidad al texto original.
8. Validar al final: tipos correctos, conteo de filas antes/después, 0 duplicados por clave, `counts_of_ingredients` consistente con las banderas binarias y rangos válidos de `cocoa_percent`, `review_date` y `rating`.
