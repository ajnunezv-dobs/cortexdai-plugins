"""Arma una presentación de PowerPoint (16:9) con la marca de DObs a partir de un archivo JSON.

    python scripts/crear_presentacion.py contenido.json salida.pptx

La marca vive aquí y solo aquí: colores, tipografías, logotipo y dónde va cada cosa. Quien escribe el
contenido no elige nada de eso. Para otra empresa se cambia el bloque MARCA y los dos logotipos de
`recursos/`; el resto no se toca.

El JSON:

    {"antetitulo": "Comité comercial", "titulo": "...", "subtitulo": "...",
     "aviso": "Datos ficticios · demostración de CortexDAI",
     "diapositivas": [
       {"tipo": "cifras",  "titulo": "...", "cifras": [{"valor": "10,000", "rotulo": "...", "destacada": true}], "nota": "..."},
       {"tipo": "vinetas", "titulo": "...", "vinetas": ["...", "..."], "nota": "..."},
       {"tipo": "tabla",   "titulo": "...", "columnas": ["Sede", "Meta"], "filas": [["Sede A", "10,000", {"estado": "rojo", "texto": "Atrasada"}]], "nota": "..."},
       {"tipo": "grafico", "forma": "barras", "titulo": "...", "categorias": ["Sede A", "Sede B"],
        "series": [{"nombre": "Vendido", "valores": [90, 70]}, {"nombre": "Meta", "valores": [100, 100]}],
        "estados": ["verde", "rojo"], "formato": "0", "lectura": ["...", "..."], "nota": "..."},
       {"tipo": "frase",   "texto": "...", "fuente": "..."},
       {"tipo": "cierre",  "titulo": "...", "vinetas": ["..."]}]}

Gráficos (`tipo: grafico`), gráficos de PowerPoint de verdad: se pueden editar y llevan los colores de la marca.
  forma «barras»    barras horizontales, una por categoría (sedes, productos): la mejor para comparar contra la meta.
                    Con una sola serie y `estados` (verde/ambar/rojo/sin_dato por categoría), cada barra lleva su color.
                    Con una serie «Meta» (o «Esperado»), la meta va en gris al lado de lo vendido.
  forma «columnas»  columnas verticales, para pocos periodos (meses, semanas).
  forma «linea»     la evolución mes a mes; una serie «Meta» va en gris punteado.
  forma «apiladas»  barras apiladas: cuánto de cada parte hay en cada categoría (el inventario por tramo de antigüedad
                    en cada sede). Las series van de la más sana a la más vieja: la última sale en rojo.
  forma «anillo»    cómo se reparte un total (una sola serie, hasta 6 partes).
  `formato`: cómo se escriben los valores: "0" (enteros), "0.0" (un decimal), "0 %"/"0.0 %" (porcentajes ya
  multiplicados por 100, p. ej. 86.7), "S/ #,##0" (soles), "#,##0" (miles). Por omisión, "#,##0".
  `lectura`: hasta 3 frases cortas que se leen al lado del gráfico (qué mirar). Opcional; sin ella el gráfico va ancho.

Topes (lo que pasa de aquí no cabe y el programa se niega, en vez de entregar una lámina que se desborda):
4 cifras, 5 viñetas, 8 filas y 6 columnas por lámina; en un gráfico, 16 categorías, 4 series y 3 frases de lectura.
"""
import json
import os
import re
import sys

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION, XL_MARKER_STYLE, XL_TICK_LABEL_POSITION
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

AQUI = os.path.dirname(os.path.abspath(__file__))
RECURSOS = os.path.join(AQUI, "..", "recursos")

# --------------------------------------------------------------------------- la marca de DObs
MARCA = {
    "tinta": "071832", "papel": "FFFFFF", "pistacho": "B3CC5C", "pistacho_texto": "55672A",
    "gris": "52627A", "gris_claro": "A3AFC2", "linea": "DFE4EB", "linea_oscura": "1C3355",
    "ambar": "D99A1F", "rojo": "A32B2B", "sin_dato": "8B9397",
    # Archivo y JetBrains Mono son las del manual; estas son sus sustitutas, que sí están en toda PC con Office.
    "titulos": "Segoe UI", "texto": "Segoe UI", "cifras": "Consolas",
    "logo_sobre_oscuro": "dobs-logotipo-papel.png", "logo_sobre_claro": "dobs-logotipo-tinta.png",
    # Sobre pistacho el logotipo va entero en tinta (manual de marca): a color, la «D» se pierde.
    "logo_sobre_acento": "dobs-logotipo-mono.png",
    "firma": "CortexDAI",
}
ESTADOS = {"verde": "pistacho", "ambar": "ambar", "rojo": "rojo", "sin_dato": "sin_dato"}
ANCHO, ALTO, MARGEN = 13.333, 7.5, 0.9
TOPES = {"cifras": 4, "vinetas": 5, "filas": 8, "columnas": 6, "categorias": 16, "series": 4, "lectura": 3}
FORMAS = {"barras": XL_CHART_TYPE.BAR_CLUSTERED, "columnas": XL_CHART_TYPE.COLUMN_CLUSTERED, "linea": XL_CHART_TYPE.LINE_MARKERS,
          "apiladas": XL_CHART_TYPE.BAR_STACKED, "anillo": XL_CHART_TYPE.DOUGHNUT}


def color(nombre):
    return RGBColor.from_string(MARCA[nombre])


def texto(lamina, x, y, ancho, alto, contenido, tamano, tinta="tinta", fuente="texto", negrita=False,
          alinear=PP_ALIGN.LEFT, ancla=MSO_ANCHOR.TOP, interlineado=1.1, una_linea=False):
    caja = lamina.shapes.add_textbox(Inches(x), Inches(y), Inches(ancho), Inches(alto))
    marco = caja.text_frame
    marco.word_wrap = not una_linea
    marco.vertical_anchor = ancla
    for lado in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(marco, lado, 0)
    for i, linea in enumerate(contenido if isinstance(contenido, list) else [contenido]):
        parrafo = marco.paragraphs[0] if i == 0 else marco.add_paragraph()
        parrafo.alignment = alinear
        parrafo.line_spacing = interlineado
        tramo = parrafo.add_run()
        tramo.text = str(linea)
        tramo.font.size, tramo.font.bold, tramo.font.name = Pt(tamano), negrita, MARCA[fuente]
        tramo.font.color.rgb = color(tinta)
    return caja


def forma(lamina, tipo, x, y, ancho, alto, relleno):
    f = lamina.shapes.add_shape(tipo, Inches(x), Inches(y), Inches(ancho), Inches(alto))
    f.fill.solid()
    f.fill.fore_color.rgb = color(relleno)
    f.line.fill.background()
    f.shadow.inherit = False
    return f


def nueva(pres, fondo="papel"):
    lamina = pres.slides.add_slide(pres.slide_layouts[6])
    relleno = lamina.background.fill
    relleno.solid()
    relleno.fore_color.rgb = color(fondo)
    return lamina


def pie(lamina, numero, aviso, fondo="papel"):
    """Logotipo y firma a la izquierda, el aviso al centro y el número a la derecha: en TODAS las láminas."""
    oscuro = fondo == "tinta"
    logo = MARCA["logo_sobre_oscuro" if oscuro else "logo_sobre_acento" if fondo == "pistacho" else "logo_sobre_claro"]
    alto_logo = 0.3
    foto = lamina.shapes.add_picture(os.path.join(RECURSOS, logo), Inches(MARGEN), Inches(ALTO - 0.72), height=Inches(alto_logo))
    # Un logotipo ancho (el que ya trae el nombre de la empresa) no puede pisar el aviso: se achica hasta caber, y la
    # firma, que repetiría el nombre, no se escribe.
    ancho_max = 3.6 - MARGEN - 0.2
    if foto.width > Inches(ancho_max):
        proporcion = Inches(ancho_max) / foto.width
        foto.width, foto.height = int(foto.width * proporcion), int(foto.height * proporcion)
        foto.top = int(Inches(ALTO - 0.57) - foto.height / 2)
    tenue = "gris_claro" if oscuro else ("tinta" if fondo == "pistacho" else "gris")
    # Solo un símbolo casi cuadrado (sin el nombre escrito) lleva la firma al lado: un logotipo de más del doble de ancho
    # que de alto ya trae el nombre (el de Lubal, de 3 a 1, mostraba «lubal s.a.c.  Lubal»).
    if foto.width < 2 * foto.height:
        texto(lamina, MARGEN + 1.1, ALTO - 0.68, 1.6, 0.3, MARCA["firma"], 11, tenue, "titulos", negrita=True, ancla=MSO_ANCHOR.MIDDLE)
    texto(lamina, 3.6, ALTO - 0.68, ANCHO - 7.2, 0.3, aviso, 10, tenue, "cifras", alinear=PP_ALIGN.CENTER, ancla=MSO_ANCHOR.MIDDLE)
    texto(lamina, ANCHO - MARGEN - 1, ALTO - 0.68, 1, 0.3, f"{numero:02d}", 10, tenue, "cifras", alinear=PP_ALIGN.RIGHT, ancla=MSO_ANCHOR.MIDDLE)


def titulo_de_lamina(lamina, d, tinta="tinta"):
    texto(lamina, MARGEN, 0.75, ANCHO - 2 * MARGEN, 1.3, d["titulo"], 30, tinta, "titulos", negrita=True, interlineado=1.0)


def nota(lamina, d, y=6.05):
    if d.get("nota"):
        texto(lamina, MARGEN, y, ANCHO - 2 * MARGEN, 0.6, d["nota"], 12, "gris")


# --------------------------------------------------------------------------- tipos de lámina
def portada(pres, c):
    lamina = nueva(pres, "tinta")
    lamina.shapes.add_picture(os.path.join(RECURSOS, MARCA["logo_sobre_oscuro"]), Inches(MARGEN), Inches(0.8), height=Inches(0.62))
    if c.get("antetitulo"):
        texto(lamina, MARGEN, 2.5, ANCHO - 2 * MARGEN, 0.4, c["antetitulo"].upper(), 12, "pistacho", "cifras")
    texto(lamina, MARGEN, 2.95, ANCHO - 2 * MARGEN, 2.2, c["titulo"], 44, "papel", "titulos", negrita=True, interlineado=1.0)
    if c.get("subtitulo"):
        texto(lamina, MARGEN, 5.2, 9.5, 1.0, c["subtitulo"], 18, "gris_claro")
    texto(lamina, MARGEN, ALTO - 0.68, ANCHO - 2 * MARGEN, 0.3, c["aviso"], 10, "gris_claro", "cifras", ancla=MSO_ANCHOR.MIDDLE)


def cifras(pres, d, numero, aviso):
    lamina = nueva(pres)
    titulo_de_lamina(lamina, d)
    lista = d["cifras"]
    ancho = (ANCHO - 2 * MARGEN) / len(lista)
    # La cifra nunca se parte en dos renglones: se achica hasta caber en su columna (0.56 = ancho de un carácter
    # de Consolas). Todas las cifras de la lámina van del mismo tamaño: el de la más larga.
    mas_larga = max(len(str(c["valor"])) for c in lista)
    tamano = int(min(54, (ancho - 0.45) * 72 / (0.56 * mas_larga)))
    for i, cifra in enumerate(lista):
        x = MARGEN + i * ancho
        valor = str(cifra["valor"])
        if cifra.get("destacada"):
            # El pistacho no se lee como texto sobre blanco: el destacado es una barra, y la cifra sigue en tinta.
            forma(lamina, MSO_SHAPE.RECTANGLE, x, 2.55, 0.9, 0.09, "pistacho")
        texto(lamina, x, 2.8, ancho - 0.3, 1.2, valor, tamano, "tinta", "cifras", negrita=True, ancla=MSO_ANCHOR.BOTTOM, una_linea=True)
        texto(lamina, x, 4.15, ancho - 0.4, 1.6, cifra["rotulo"], 14, "gris", interlineado=1.2)
    nota(lamina, d)
    pie(lamina, numero, aviso)


def vinetas(pres, d, numero, aviso, fondo="papel"):
    lamina = nueva(pres, fondo)
    oscuro = fondo == "tinta"
    titulo_de_lamina(lamina, d, "papel" if oscuro else "tinta")
    y = 2.35
    for linea in d["vinetas"]:
        forma(lamina, MSO_SHAPE.OVAL, MARGEN, y + 0.13, 0.13, 0.13, "pistacho" if oscuro else "tinta")
        texto(lamina, MARGEN + 0.4, y, ANCHO - 2 * MARGEN - 0.4, 0.7, linea, 18, "papel" if oscuro else "tinta", interlineado=1.15)
        y += 0.72 if len(str(linea)) <= 95 else 0.98
    if not oscuro:
        nota(lamina, d)
    pie(lamina, numero, aviso, fondo)


def es_numero(celda):
    return bool(re.fullmatch(r"[−\-+]?[\d.,\s]+\s?(%|pp|USD|d|días|cajas)?", str(celda).strip()))


def tabla(pres, d, numero, aviso):
    lamina = nueva(pres)
    titulo_de_lamina(lamina, d)
    columnas, filas = d["columnas"], d["filas"]
    ancho_total = ANCHO - 2 * MARGEN
    primera = ancho_total * (0.3 if len(columnas) > 3 else 0.4)
    resto = (ancho_total - primera) / max(len(columnas) - 1, 1)
    equis = [MARGEN] + [MARGEN + primera + i * resto for i in range(len(columnas) - 1)]
    anchos = [primera] + [resto] * (len(columnas) - 1)
    a_la_derecha = [all(es_numero(f[i]) for f in filas if not isinstance(f[i], dict)) and
                    not any(isinstance(f[i], dict) for f in filas) for i in range(len(columnas))]
    y, alto_fila = 2.2, min(0.46, 3.6 / max(len(filas), 1))
    for i, rotulo in enumerate(columnas):
        texto(lamina, equis[i], y, anchos[i] - 0.35, 0.3, str(rotulo).upper(), 10, "gris", "cifras",
              alinear=PP_ALIGN.RIGHT if a_la_derecha[i] else PP_ALIGN.LEFT, ancla=MSO_ANCHOR.MIDDLE)
    y += 0.36
    forma(lamina, MSO_SHAPE.RECTANGLE, MARGEN, y, ancho_total, 0.02, "tinta")
    for fila in filas:
        for i, celda in enumerate(fila):
            x = equis[i]
            if isinstance(celda, dict):
                forma(lamina, MSO_SHAPE.OVAL, x, y + alto_fila / 2 - 0.07, 0.14, 0.14, ESTADOS.get(celda.get("estado"), "sin_dato"))
                texto(lamina, x + 0.25, y, anchos[i] - 0.4, alto_fila, celda.get("texto", ""), 14, "tinta", ancla=MSO_ANCHOR.MIDDLE)
            else:
                texto(lamina, x, y, anchos[i] - 0.35, alto_fila, celda, 14, "tinta", "cifras" if a_la_derecha[i] else "texto",
                      negrita=(i == 0), alinear=PP_ALIGN.RIGHT if a_la_derecha[i] else PP_ALIGN.LEFT, ancla=MSO_ANCHOR.MIDDLE)
        y += alto_fila
        forma(lamina, MSO_SHAPE.RECTANGLE, MARGEN, y, ancho_total, 0.01, "linea")
    nota(lamina, d, y=max(y + 0.2, 6.05) if y < 6.0 else 6.25)
    pie(lamina, numero, aviso)


def formato_excel(formato):
    """«S/ #,##0» o «0.0 %» como los entiende PowerPoint: el texto fijo va entre comillas. El % no multiplica."""
    f = str(formato or "#,##0")
    f = re.sub(r"^(S/|US\$|\$)\s?", lambda m: f'"{m.group(1)} "', f)
    return re.sub(r"\s?%$", '" %"', f)


def es_meta(nombre):
    return bool(re.match(r"(meta|esperado|objetivo|plan)", str(nombre).strip(), re.I))


def colores_de_series(forma_, series):
    if forma_ == "apiladas":
        escala = {1: ["pistacho"], 2: ["pistacho", "rojo"], 3: ["pistacho", "ambar", "rojo"],
                  4: ["pistacho", "gris_claro", "ambar", "rojo"]}
        return escala[len(series)]
    propios = iter(["pistacho", "tinta", "ambar", "gris"])
    return ["gris_claro" if es_meta(s["nombre"]) else next(propios) for s in series]


def estilo_ejes(grafico, tamano):
    for eje in (grafico.category_axis, grafico.value_axis):
        eje.tick_labels.font.size = Pt(tamano)
        eje.tick_labels.font.name = MARCA["texto"]
        eje.tick_labels.font.color.rgb = color("gris")
        eje.format.line.color.rgb = color("linea")
    grafico.value_axis.has_major_gridlines = True
    grafico.value_axis.major_gridlines.format.line.color.rgb = color("linea")
    grafico.value_axis.format.line.fill.background()


def grafico(pres, d, numero, aviso):
    lamina = nueva(pres)
    titulo_de_lamina(lamina, d)
    forma_ = d["forma"]
    datos = CategoryChartData()
    datos.categories = [str(c) for c in d["categorias"]]
    for s in d["series"]:
        datos.add_series(str(s["nombre"]), [None if v is None else float(v) for v in s["valores"]])
    lectura = d.get("lectura") or []
    ancho = ANCHO - 2 * MARGEN - (3.3 if lectura else 0)
    alto = 3.85 if d.get("nota") else 4.15
    marco = lamina.shapes.add_chart(FORMAS[forma_], Inches(MARGEN - 0.1), Inches(2.0), Inches(ancho), Inches(alto), datos)
    g = marco.chart
    g.font.name, g.font.size = MARCA["texto"], Pt(11)
    muchas = len(d["categorias"]) > 8
    tamano = 10 if muchas else 12
    formato = formato_excel(d.get("formato"))
    colores = colores_de_series(forma_, d["series"])
    varias = len(d["series"]) > 1
    g.has_title = False              # el título de la lámina ya dice qué es; el del gráfico repetiría la serie
    g.has_legend = varias or forma_ == "anillo"
    if g.has_legend:
        g.legend.position = XL_LEGEND_POSITION.BOTTOM if forma_ != "anillo" else XL_LEGEND_POSITION.RIGHT
        g.legend.include_in_layout = False
        g.legend.font.size, g.legend.font.name = Pt(11), MARCA["texto"]
        g.legend.font.color.rgb = color("gris")
    plot = g.plots[0]
    if forma_ == "anillo":
        paleta = ["pistacho", "tinta", "gris_claro", "ambar", "rojo", "gris"]
        estados = d.get("estados") or []
        for i, punto in enumerate(plot.series[0].points):
            punto.format.fill.solid()
            punto.format.fill.fore_color.rgb = color(ESTADOS.get(estados[i], "sin_dato") if estados else paleta[i % len(paleta)])
        plot.has_data_labels = True
        plot.data_labels.show_percentage, plot.data_labels.show_value = True, False
        plot.data_labels.number_format, plot.data_labels.number_format_is_linked = "0%", False
        plot.data_labels.font.size, plot.data_labels.font.bold = Pt(12), True
        plot.data_labels.font.color.rgb = color("papel")
    else:
        estilo_ejes(g, tamano)
        g.value_axis.tick_labels.number_format, g.value_axis.tick_labels.number_format_is_linked = formato, False
        if forma_ in ("barras", "apiladas"):
            g.category_axis.reverse_order = True        # la primera categoría arriba, como se escribió
        # Todas las categorías con su nombre (PowerPoint salta una de cada dos cuando son muchas), y el nombre siempre
        # al borde, no encima de una barra negativa.
        eje = g.category_axis._element
        salto = OxmlElement("c:tickLblSkip")
        salto.set("val", "1")
        antes = eje.find(qn("c:lblOffset"))
        if antes is None:
            antes = eje.find(qn("c:lblAlgn"))
        if antes is not None:
            antes.addnext(salto)             # el orden de los elementos importa: fuera de lugar, PowerPoint lo «repara»
        else:
            nomulti = eje.find(qn("c:noMultiLvlLbl"))
            (nomulti.addprevious(salto) if nomulti is not None else eje.append(salto))
        g.category_axis.tick_label_position = XL_TICK_LABEL_POSITION.LOW
        if forma_ in ("barras", "columnas"):
            # Con la cifra sobre cada barra, la escala del eje sobra.
            g.value_axis.tick_label_position = XL_TICK_LABEL_POSITION.NONE
        if forma_ in ("barras", "columnas", "apiladas"):
            plot.gap_width = 60 if forma_ != "apiladas" else 45
            if forma_ != "apiladas":
                plot.overlap = -10 if varias else 0
        for s, nombre in zip(plot.series, colores):
            if forma_ == "linea":
                s.format.line.color.rgb = color(nombre)
                s.format.line.width = Pt(2.75 if nombre != "gris_claro" else 2)
                s.smooth = False
                if nombre == "gris_claro":
                    s.format.line.dash_style = MSO_LINE_DASH_STYLE.DASH
                    s.marker.style = XL_MARKER_STYLE.NONE
                else:
                    s.marker.format.fill.solid()
                    s.marker.format.fill.fore_color.rgb = color(nombre)
                    s.marker.format.line.color.rgb = color(nombre)
            else:
                s.invert_if_negative = False         # si no, una barra negativa sale en blanco
                s.format.fill.solid()
                s.format.fill.fore_color.rgb = color(nombre)
        # Con una sola serie de barras, el color de cada barra puede decir su estado (en meta, en riesgo, atrasada).
        if d.get("estados") and not varias and forma_ in ("barras", "columnas"):
            for punto, estado in zip(plot.series[0].points, d["estados"]):
                punto.format.fill.solid()
                punto.format.fill.fore_color.rgb = color(ESTADOS.get(estado, "sin_dato"))
        # Las cifras sobre las barras; en la línea, solo en la serie propia y si hay pocos puntos.
        if forma_ != "apiladas":
            for s, nombre in zip(plot.series, colores):
                if forma_ == "linea" and (nombre == "gris_claro" or len(d["categorias"]) > 14):
                    continue
                s.data_labels.show_value = True
                s.data_labels.number_format, s.data_labels.number_format_is_linked = formato, False
                s.data_labels.font.size = Pt(tamano - 1)
                s.data_labels.font.color.rgb = color("gris" if nombre == "gris_claro" else "tinta")
                s.data_labels.position = XL_LABEL_POSITION.ABOVE if forma_ == "linea" else XL_LABEL_POSITION.OUTSIDE_END
    if lectura:
        x, y = MARGEN + ancho + 0.3, 2.25
        for linea in lectura:
            forma(lamina, MSO_SHAPE.RECTANGLE, x, y + 0.05, 0.07, 0.62, "pistacho")
            texto(lamina, x + 0.25, y, 2.75, 1.1, linea, 15, "tinta", interlineado=1.15)
            y += 1.25
    nota(lamina, d, y=6.0)
    pie(lamina, numero, aviso)


def frase(pres, d, numero, aviso):
    lamina = nueva(pres, "pistacho")
    texto(lamina, MARGEN, 1.6, 10.2, 3.4, d["texto"], 36, "tinta", "titulos", negrita=True, ancla=MSO_ANCHOR.MIDDLE, interlineado=1.1)
    if d.get("fuente"):
        texto(lamina, MARGEN, 5.3, 10, 0.4, d["fuente"], 12, "tinta", "cifras")
    pie(lamina, numero, aviso, "pistacho")


def cierre(pres, d, numero, aviso):
    vinetas(pres, d, numero, aviso, fondo="tinta")


TIPOS = {"cifras": cifras, "vinetas": vinetas, "tabla": tabla, "grafico": grafico, "frase": frase, "cierre": cierre}


# --------------------------------------------------------------------------- revisión y armado
def revisar(c):
    """Devuelve la lista de problemas del contenido. Vacía = se puede armar."""
    p = []
    for campo in ("titulo", "aviso", "diapositivas"):
        if not c.get(campo):
            p.append(f"falta «{campo}»")
    for n, d in enumerate(c.get("diapositivas") or [], start=2):
        tipo = d.get("tipo")
        if tipo not in TIPOS:
            p.append(f"lámina {n}: tipo «{tipo}» no existe (hay: {', '.join(TIPOS)})")
            continue
        if tipo != "frase" and not d.get("titulo"):
            p.append(f"lámina {n}: falta el título")
        if tipo == "frase" and not d.get("texto"):
            p.append(f"lámina {n}: falta el texto de la frase")
        if tipo == "cifras" and not 1 <= len(d.get("cifras") or []) <= TOPES["cifras"]:
            p.append(f"lámina {n}: van de 1 a {TOPES['cifras']} cifras")
        if tipo in ("vinetas", "cierre") and not 1 <= len(d.get("vinetas") or []) <= TOPES["vinetas"]:
            p.append(f"lámina {n}: van de 1 a {TOPES['vinetas']} viñetas")
        if tipo == "tabla":
            columnas, filas = d.get("columnas") or [], d.get("filas") or []
            if not 2 <= len(columnas) <= TOPES["columnas"]:
                p.append(f"lámina {n}: van de 2 a {TOPES['columnas']} columnas")
            if not 1 <= len(filas) <= TOPES["filas"]:
                p.append(f"lámina {n}: van de 1 a {TOPES['filas']} filas; parte la tabla en dos láminas")
            if any(len(f) != len(columnas) for f in filas):
                p.append(f"lámina {n}: hay filas con distinto número de celdas que columnas")
        if tipo == "grafico":
            categorias, series = d.get("categorias") or [], d.get("series") or []
            if d.get("forma") not in FORMAS:
                p.append(f"lámina {n}: forma de gráfico «{d.get('forma')}» no existe (hay: {', '.join(FORMAS)})")
            if not 2 <= len(categorias) <= TOPES["categorias"]:
                p.append(f"lámina {n}: el gráfico va con 2 a {TOPES['categorias']} categorías; agrupa o parte en dos láminas")
            if not 1 <= len(series) <= TOPES["series"]:
                p.append(f"lámina {n}: el gráfico va con 1 a {TOPES['series']} series")
            if d.get("forma") == "anillo" and (len(series) != 1 or len(categorias) > 6):
                p.append(f"lámina {n}: el anillo lleva una sola serie y hasta 6 partes")
            for s in series:
                valores = s.get("valores") or []
                if not s.get("nombre") or len(valores) != len(categorias):
                    p.append(f"lámina {n}: la serie «{s.get('nombre')}» necesita nombre y un valor por categoría")
                elif any(v is not None and not isinstance(v, (int, float)) for v in valores):
                    p.append(f"lámina {n}: los valores de «{s['nombre']}» van como número (86.7), no como texto («86.7 %»)")
            if d.get("estados") and any(e not in ESTADOS for e in d["estados"]):
                p.append(f"lámina {n}: los estados son {', '.join(ESTADOS)}")
            if d.get("estados") and len(d["estados"]) != len(categorias):
                p.append(f"lámina {n}: va un estado por categoría")
            if len(d.get("lectura") or []) > TOPES["lectura"]:
                p.append(f"lámina {n}: hasta {TOPES['lectura']} frases de lectura")
            if any(len(str(x)) > 110 for x in d.get("lectura") or []):
                p.append(f"lámina {n}: cada frase de lectura, de menos de 110 caracteres")
        if len(str(d.get("titulo") or "")) > 90:
            p.append(f"lámina {n}: el título pasa de 90 caracteres")
    return p


def armar(c, salida):
    problemas = revisar(c)
    if problemas:
        raise SystemExit("No se armó la presentación:\n  · " + "\n  · ".join(problemas))
    pres = Presentation()
    pres.slide_width, pres.slide_height = Inches(ANCHO), Inches(ALTO)
    portada(pres, c)
    for numero, d in enumerate(c["diapositivas"], start=2):
        TIPOS[d["tipo"]](pres, d, numero, c["aviso"])
    pres.save(salida)
    return len(pres.slides)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Uso: python scripts/crear_presentacion.py contenido.json salida.pptx")
    with open(sys.argv[1], encoding="utf-8") as f:
        contenido = json.load(f)
    print(f"Listo: {armar(contenido, sys.argv[2])} láminas en {sys.argv[2]}")
