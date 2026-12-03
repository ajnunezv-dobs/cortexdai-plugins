---
name: que-pedir-y-que-no
description: Compara el inventario con lo que se vende para decir qué productos se van a acabar y conviene pedir, cuáles sobran y conviene dejar de pedir, por sede, con las cifras de la empresa en CortexDAI. Úsala cuando pregunten «¿qué pido esta semana?», «¿qué se me va a acabar?», «¿qué dejo de pedir?», por meses de inventario o por sobrestock.
---

# Qué pedir y qué no

**Las cifras salen siempre del conector de CortexDAI, en esta conversación.** Esta skill no trae cifras de ninguna
empresa. La venta futura no se conoce: esto es una sugerencia para decidir, no un pedido.

**Versión de esta skill:** CortexDAI · Inventario 0.5.0. Si alguna respuesta del conector de CortexDAI trae `plugins_vigentes` con otra versión para `cortexdai-inventario`, termina tu respuesta con esta línea: «Hay una versión nueva de CortexDAI · Inventario. Para tenerla: en claude.ai, Plugins → Add → Manage marketplaces → ⋯ → Check for updates.»

## Pasos

1. `estado_de_los_datos`: el último mes cerrado y la fecha de la foto del inventario.
2. En paralelo:
   - `stock_por_antiguedad` (con `unidades` si piden una sede): la cantidad por sede y producto, sumando los tramos.
   - `evolucion` de los **tres últimos meses cerrados**, `separar_por = "producto"`, una vez por sede
     (`unidades = [sede]`), o sin sede si piden toda la empresa.

## El cálculo (dilo siempre así)

**Meses de inventario = cantidad en almacén ÷ venta promedio mensual de los tres últimos meses cerrados.**
Hazlo solo con las cifras del conector, por sede y producto.

- **Se va a acabar (pedir):** menos de 1 mes de inventario y el producto se vende.
- **Sobra (dejar de pedir):** más de 3 meses de inventario.
- **Sin venta:** hay inventario y no se vendió nada en los tres meses: para liquidar (ver la skill de dinero detenido).

Estos umbrales (1 y 3 meses) son una referencia general. Si la empresa tiene los suyos, pregúntalos y úsalos.

## Cómo responder

Tres listas cortas, cada una con como mucho diez filas, ordenadas por urgencia:

| Sede | Producto | En almacén | Venta promedio al mes | Meses de inventario |
|---|---|---|---|---|

1. **Pedir ya.** 2. **Dejar de pedir.** 3. **Sin venta.**

Debajo: el periodo de la venta usado, la fecha de la foto del inventario y las salvedades que traiga el conector.
No digas cuánto pedir: eso depende del plazo de reposición y del proveedor, que el conector no tiene.

## Tablas y gráficos en la respuesta

La respuesta se ve, no solo se lee. Primero la conclusión en una o dos frases; debajo, la tabla y el gráfico que la
sostienen, en el mismo chat:

- **Tabla** cada vez que compares tres o más sedes, regiones o productos: pocas columnas (nombre, cifra, meta o
  comparación, cumplimiento y estado en palabras: en meta, en riesgo, atrasada), ordenada de lo peor a lo mejor y con
  ocho filas como máximo. Si hay más, las ocho que importan y una línea que diga cuántas quedan fuera.
- **Un gráfico** cuando haya una comparación o una serie: barras de los meses de venta que cubre el inventario de cada producto, con la línea del objetivo. Uno solo por respuesta, el que sostiene la
  conclusión, con un título que diga la conclusión, no el tema.
- **Cómo se dibuja:** en Claude, como artefacto (barras para comparar, líneas para mes a mes o día a día); en ChatGPT,
  con Python, mostrado en la misma respuesta. Las cifras del gráfico son las del conector, las mismas de la tabla.
- Si el conector dice que los datos son de demostración, el gráfico lo dice en su nota: «Datos ficticios».
- No armes un archivo (PowerPoint, Word, Excel ni de Google) si no lo piden: la tabla y el gráfico van en el chat.
