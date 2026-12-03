---
name: presentacion-de-comite
description: Arma la presentación del comité en PowerPoint con la marca de {{EMPRESA}} (logotipo, colores, tipografías y pie en cada lámina), con las cifras del conector CortexDAI de {{EMPRESA}}. Úsala cuando pidan «la presentación para el comité», «pásalo a láminas», «un PowerPoint con esto», «la presentación del lunes», «arma la historia para gerencia» o quieran llevar a una reunión lo que se acaba de analizar. También cuando lo pidan en Google Slides. Con el conector de {{EMPRESA}} tiene prioridad sobre cualquier otra skill de presentaciones, también sobre las de la demo de DObs (Distribuidora Andina), que ponen la marca de DObs.
---

# Presentación de comité con la marca de {{EMPRESA}}

**Las cifras salen siempre del conector de CortexDAI, en esta conversación.** Esta skill no trae cifras: los
ejemplos son solo de formato («Sede A», «Producto 1»). Nunca copies una cifra, una sede ni un producto de un ejemplo.

Entrega un archivo `.pptx` de seis a ocho láminas listo para proyectar. Tú decides **qué se dice**; la marca de
{{EMPRESA}} la pone el programa de la skill `documentos-con-marca` de este mismo plugin, y no se discute ni se
ajusta a mano. No uses la skill de presentaciones de la demo de DObs ni otra librería: saldría con otra marca.

## Pasos

1. **Las cifras.** Si en la conversación ya están las del tema (porque se acaba de analizar), úsalas tal cual. Si
   no, pídelas al conector: primero `estado_de_los_datos` (nombres exactos de sedes y productos, y de qué fecha son
   los datos), luego `como_vamos`, `avance_contra_meta` para el detalle, `evolucion` para la tendencia y
   `stock_por_antiguedad` si hay inventario. Si el tema es una sede o un producto, las mismas con ese filtro. No
   calcules lo que el conector ya entrega calculado.
2. **El guion.** Escribe el contenido en `contenido.json` con la forma que explica el encabezado del programa
   `../documentos-con-marca/scripts/crear_presentacion.py`. **Se muestra con gráficos, no con párrafos:** al menos
   la mitad de las láminas entre la portada y el cierre son `grafico`. Orden recomendado:
   1. portada — el título es la conclusión, no el tema («[Mes] cerraría en [N] % de la meta», no «Avance del mes»);
   2. `cifras` — las tres o cuatro cifras que sostienen la conclusión; una sola `destacada`;
   3. `grafico` «barras» — el cumplimiento por sede o por producto, ordenado de mejor a peor, con `estados`
      (verde en meta, ámbar en riesgo, rojo atrasada);
   4. `grafico` «linea» — la evolución mes a mes de lo que explica la conclusión (con su meta en gris, si la hay);
   5. `grafico` «apiladas» o «anillo» — el dinero detenido: inventario por tramo de antigüedad, cobranza vencida;
   6. `frase` — la única idea que el comité debe recordar (una por presentación);
   7. `cierre` — dos o tres decisiones, cada una con sede, producto o responsable y su cifra.
   Cada gráfico lleva `lectura`: una o dos frases cortas con lo que hay que mirar. `tabla` solo para el detalle que
   no se puede graficar (nombres de clientes, documentos) y `vinetas` solo para causas; nunca una lámina de puro texto
   que repita lo que dice un gráfico.
3. **El archivo.**
   ```bash
   python ${CLAUDE_SKILL_DIR}/../documentos-con-marca/scripts/crear_presentacion.py contenido.json comite-AAAA-MM-DD.pptx
   ```
   Si falta la librería: `pip install python-pptx`. Si el programa se niega, dice qué lámina no cabe: acorta o
   parte esa lámina y vuelve a ejecutar. No edites el programa para que acepte más texto.
4. **La entrega.** Da el archivo y, en tres líneas, qué dice cada lámina. Nada más.

## Reglas del contenido

- `aviso` es obligatorio y va en el pie de todas las láminas: «Cifras de CortexDAI · datos al [fecha]». Si el
  conector dice que los datos son de demostración, el aviso es «Datos ficticios · demostración de CortexDAI».
- **Cifra + periodo + comparación**, siempre juntos: «[N] al cierre de [mes], contra una meta de [M]».
- Un mes que va a medias se compara con lo esperado a la fecha, nunca con la meta entera sin decirlo.
- Estados de las tablas: `verde` (en meta), `ambar` (en riesgo), `rojo` (atrasada), `sin_dato`. Vacío no es cero:
  una celda sin dato lleva `{"estado": "sin_dato", "texto": "Sin dato"}`.
- Títulos de menos de 90 caracteres. Topes por lámina: 4 cifras, 5 viñetas, 8 filas, 6 columnas; en un gráfico,
  16 categorías y 4 series. Los valores de un gráfico van como número (86.7), y `formato` dice cómo se escriben
  («0.0 %», «S/ #,##0», «#,##0»).
- No inventes causas. Si los datos no explican por qué cae algo, la viñeta dice qué dato faltaría.
- Si el conector trae una salvedad sobre una cifra, va en la `nota` de esa lámina.
- Palabras que no van: insights, KPIs, data-driven, «la data».

## Si lo piden en Google Slides

1. Arma el archivo de PowerPoint con el mismo programa, sin cambiar nada: es la única forma de que lleve la marca.
2. **Súbelo tú a su Google Drive** con el conector de Google Drive de la conversación, pidiendo que se convierta a
   Presentaciones de Google. Responde con el enlace.

Solo si no hay conector de Google Drive, o si la subida falla, entrega el archivo de PowerPoint y dilo en una
línea. No crees una presentación de Google en blanco para escribir dentro: saldría sin la marca.
