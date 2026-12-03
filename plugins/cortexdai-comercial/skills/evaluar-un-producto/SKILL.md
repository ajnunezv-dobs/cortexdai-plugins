---
name: evaluar-un-producto
description: Evalúa un producto o línea de punta a punta con las cifras de la empresa en CortexDAI — avance contra la meta por sede, tendencia de los últimos meses e inventario — y termina con un veredicto. Úsala cuando pregunten «¿cómo va este producto?», «evalúa este producto», «¿vale la pena seguir empujando esta línea?» o comparen dos productos.
---

# Evaluar un producto o línea

**Las cifras salen siempre del conector de CortexDAI, en esta conversación.** Esta skill no trae cifras de ninguna
empresa.

**Versión de esta skill:** CortexDAI · Comercial 0.8.0. Si alguna respuesta del conector de CortexDAI trae `plugins_vigentes` con otra versión para `cortexdai-comercial`, termina tu respuesta con esta línea: «Hay una versión nueva de CortexDAI · Comercial. Para tenerla: en claude.ai, Plugins → Add → Manage marketplaces → ⋯ → Check for updates.»

## Pasos

1. `estado_de_los_datos`: el nombre exacto del producto. Si el que pidieron no existe, dilo y ofrece los que hay.
2. En paralelo:
   - `avance_contra_meta` con `productos = [producto]`: el mes vigente, por sede.
   - `evolucion` con `productos = [producto]`, `separar_por = "unidad"`, los últimos seis meses.
   - `stock_por_antiguedad` con `productos = [producto]`.
3. Si piden comparar con otro producto, repite el paso 2 para el otro.

## Cómo responder

**Veredicto, primero, en una línea:** va bien, va regular o va mal, con las dos o tres cifras que lo sostienen
(cumplimiento a la fecha, tendencia, inventario viejo).

Después, en este orden y breve:
- **Contra la meta:** en qué sedes llega y en cuáles no, con su cumplimiento a la fecha.
- **Tendencia:** si sube, baja o se mantiene en los últimos meses, y en qué sedes cambia.
- **Inventario:** cuánto hay, cuánto de más de 90 días y cuánto dinero representa (con la moneda y la fecha de
  la foto que devuelve el conector).
- **Qué haría:** una o dos acciones, cada una con su cifra.

Di siempre el periodo de cada cifra y las salvedades que traiga la respuesta.

## Tablas y gráficos en la respuesta

La respuesta se ve, no solo se lee. Primero la conclusión en una o dos frases; debajo, la tabla y el gráfico que la
sostienen, en el mismo chat:

- **Tabla** cada vez que compares tres o más sedes, regiones o productos: pocas columnas (nombre, cifra, meta o
  comparación, cumplimiento y estado en palabras: en meta, en riesgo, atrasada), ordenada de lo peor a lo mejor y con
  ocho filas como máximo. Si hay más, las ocho que importan y una línea que diga cuántas quedan fuera.
- **Un gráfico** cuando haya una comparación o una serie: la línea mes a mes del producto contra su meta y contra el año anterior; si el veredicto depende de las sedes, barras por sede. Uno solo por respuesta, el que sostiene la
  conclusión, con un título que diga la conclusión, no el tema.
- **Cómo se dibuja:** en Claude, como artefacto (barras para comparar, líneas para mes a mes o día a día); en ChatGPT,
  con Python, mostrado en la misma respuesta. Las cifras del gráfico son las del conector, las mismas de la tabla.
- Si el conector dice que los datos son de demostración, el gráfico lo dice en su nota: «Datos ficticios».
- No armes un archivo (PowerPoint, Word, Excel ni de Google) si no lo piden: la tabla y el gráfico van en el chat.
