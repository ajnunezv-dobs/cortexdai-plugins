---
name: dinero-detenido
description: Encuentra cuánto dinero está detenido en el almacén y dónde — por antigüedad, sede y producto — con las cifras de la empresa en CortexDAI, y dice qué liquidar primero. Úsala cuando pregunten por stock viejo, inventario parado, «¿cuánto dinero tengo en el almacén?», «¿qué liquido?» o por el inventario de una sede.
---

# Dinero detenido en el almacén

**Las cifras salen siempre del conector de CortexDAI, en esta conversación.** Esta skill no trae cifras de ninguna
empresa.

**Versión de esta skill:** CortexDAI · Inventario 0.5.0. Si alguna respuesta del conector de CortexDAI trae `plugins_vigentes` con otra versión para `cortexdai-inventario`, termina tu respuesta con esta línea: «Hay una versión nueva de CortexDAI · Inventario. Para tenerla: en claude.ai, Plugins → Add → Manage marketplaces → ⋯ → Check for updates.»

## Pasos

1. `stock_por_antiguedad` (con `unidades` si piden una sede, con `productos` si piden un producto).
2. Si `hay_datos` es falso o no hay inventario cargado, dilo y termina.
3. Para saber si lo viejo se vende o no: `evolucion` de los últimos tres meses con `separar_por = "producto"`
   (y la sede, si piden una).

## Cómo responder

- **La cifra de arriba:** cuánta cantidad y cuánto dinero hay de más de 90 días (los tramos «91 a 120 días» y
  «Más de 120 días») y qué parte del almacén es. Con la moneda y la fecha de la foto (`al`).
- **Dónde está:** las combinaciones de sede y producto con más dinero de más de 90 días, de mayor a menor, como
  mucho diez filas.
- **Qué liquidar primero:** lo que tiene más dinero viejo **y** casi no se vendió en los últimos meses. Si se
  vende bien, no es para liquidar: es inventario que rota lento; dilo así.
- Los tramos de antigüedad son una referencia general de DObs (lo dice la `nota`): si la empresa usa otros, que
  lo diga y se ajusta.
- Todo cálculo tuyo (porcentajes, sumas) se hace solo con cifras del conector y se dice cómo se hizo.

## Tablas y gráficos en la respuesta

La respuesta se ve, no solo se lee. Primero la conclusión en una o dos frases; debajo, la tabla y el gráfico que la
sostienen, en el mismo chat:

- **Tabla** cada vez que compares tres o más sedes, regiones o productos: pocas columnas (nombre, cifra, meta o
  comparación, cumplimiento y estado en palabras: en meta, en riesgo, atrasada), ordenada de lo peor a lo mejor y con
  ocho filas como máximo. Si hay más, las ocho que importan y una línea que diga cuántas quedan fuera.
- **Un gráfico** cuando haya una comparación o una serie: barras apiladas del dinero en almacén por tramo de antigüedad, por sede o por producto. Uno solo por respuesta, el que sostiene la
  conclusión, con un título que diga la conclusión, no el tema.
- **Cómo se dibuja:** en Claude, como artefacto (barras para comparar, líneas para mes a mes o día a día); en ChatGPT,
  con Python, mostrado en la misma respuesta. Las cifras del gráfico son las del conector, las mismas de la tabla.
- Si el conector dice que los datos son de demostración, el gráfico lo dice en su nota: «Datos ficticios».
- No armes un archivo (PowerPoint, Word, Excel ni de Google) si no lo piden: la tabla y el gráfico van en el chat.
