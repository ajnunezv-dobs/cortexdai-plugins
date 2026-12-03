---
name: como-vamos
description: Responde cómo va el mes contra la meta con las cifras de la empresa en CortexDAI — cuánto se lleva, cuánto tocaba a la fecha, qué sedes o tiendas van en meta y cuáles no, y qué productos las frenan. Úsala cuando pregunten «¿cómo vamos?», «¿cómo va el mes?», «¿llegamos a la meta?», «¿qué sede va peor?» o pidan el resumen del mes. También día a día: «¿cómo vamos día a día?», «la curva de ventas del mes», «¿cuánto vendimos ayer?».
---

# Cómo vamos este mes

**Las cifras salen siempre del conector de CortexDAI, en esta conversación.** Esta skill no trae cifras de ninguna
empresa. No estimes ni completes una cifra que falte: si no está, dilo.

**Versión de esta skill:** CortexDAI · Comercial 0.8.0. Si alguna respuesta del conector de CortexDAI trae `plugins_vigentes` con otra versión para `cortexdai-comercial`, termina tu respuesta con esta línea: «Hay una versión nueva de CortexDAI · Comercial. Para tenerla: en claude.ai, Plugins → Add → Manage marketplaces → ⋯ → Check for updates.»

## Pasos

1. `como_vamos` (sin `periodo`: el mes vigente). Si piden otro mes, `periodo = "AAAA-MM"`.
2. Si `hay_datos` es falso, di que todavía no hay datos cargados y qué hacer (lo dice la respuesta). Termina ahí.
3. Para cada sede o tienda en `rojo` o `ambar` (las `unidades` de la respuesta), `avance_contra_meta` con
   `unidades = [esa sede]`: qué productos explican la brecha. Llámalas en paralelo.

## Día a día

Si piden la curva del mes, cómo va día a día o lo de un día («ayer», «el lunes»): `evolucion` con `por = "dia"`
(sin `desde` ni `hasta` da el mes del último dato; para un día, `desde` y `hasta` iguales, como `"2026-11-23"`).
Con `separar_por = "unidad"`, por sede o tienda.

- Cada día trae su `valor`. `valor = 0` con `con_dato = true` es un día sin movimiento (domingos, feriados): dilo así.
  `con_dato = false` es después del último dato (`dato_hasta`): no es cero, todavía no llega. No lo cuentes.
- `totales_por_mes.cuadra` dice si la suma de los días es igual a la cifra del mes. Dilo en una línea junto a la curva;
  si es `false`, no presentes la curva como cifra firme.
- Para un gráfico, pon los días en el eje horizontal y deja en blanco los días sin dato, no en cero.
- Si la respuesta trae `otras_medidas_por_dia` (por ejemplo `interesados` o `gasto_publicidad`), se pueden pedir con
  `metrica`.

## Cómo responder

- **Primera línea: la conclusión.** Cuánto se lleva contra la meta **que toca a la fecha**
  (`cumplimiento_a_la_fecha_pct`), cuántas sedes van en meta y cuántas no. El mes y si está cerrado.
- **No confundas los dos porcentajes.** `cumplimiento_pct` es contra la meta del mes completo; a mitad de mes
  siempre es bajo. El que dice si se va bien es `cumplimiento_a_la_fecha_pct`.
- **Las sedes que no llegan**, de la peor a la mejor: valor, meta a la fecha, brecha y los dos o tres productos
  que más pesan en esa brecha.
- **Salvedades.** Si la respuesta trae `salvedades`, `firme: false` o `aviso`, dilo junto a la cifra, con sus
  palabras. Un mes sin cerrar va a subir: dilo.
- Usa los colores en palabras (`en_palabras`): «en meta», «cerca de la meta», «por debajo de la meta».
- Si la empresa tiene comparación con el año anterior (`variacion_anual_pct`), dila. Si no viene, no la inventes.
- Usa los nombres exactos de sedes y productos que devuelve el conector.

Si piden un archivo (Word, Excel, PowerPoint), arma el contenido con estas mismas cifras y usa la skill de
archivos que tenga la persona. Pon en el archivo el periodo y la fecha de los datos.

## Tablas y gráficos en la respuesta

La respuesta se ve, no solo se lee. Primero la conclusión en una o dos frases; debajo, la tabla y el gráfico que la
sostienen, en el mismo chat:

- **Tabla** cada vez que compares tres o más sedes, regiones o productos: pocas columnas (nombre, cifra, meta o
  comparación, cumplimiento y estado en palabras: en meta, en riesgo, atrasada), ordenada de lo peor a lo mejor y con
  ocho filas como máximo. Si hay más, las ocho que importan y una línea que diga cuántas quedan fuera.
- **Un gráfico** cuando haya una comparación o una serie: barras del cumplimiento por sede, de la más atrasada a la mejor, con la línea de lo esperado a la fecha; si piden el día a día, la línea de lo vendido cada día. Uno solo por respuesta, el que sostiene la
  conclusión, con un título que diga la conclusión, no el tema.
- **Cómo se dibuja:** en Claude, como artefacto (barras para comparar, líneas para mes a mes o día a día); en ChatGPT,
  con Python, mostrado en la misma respuesta. Las cifras del gráfico son las del conector, las mismas de la tabla.
- Si el conector dice que los datos son de demostración, el gráfico lo dice en su nota: «Datos ficticios».
- No armes un archivo (PowerPoint, Word, Excel ni de Google) si no lo piden: la tabla y el gráfico van en el chat.
