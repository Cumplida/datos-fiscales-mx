#!/usr/bin/env python3
"""Genera docs/descargas/tablas-fiscales-2026-2027.xlsx desde los JSON de datos/ y calendario/.

Uso:  python3 herramientas/libro.py        (requiere openpyxl: pip install openpyxl)

Un libro sin macros ni fórmulas: valores, formatos de número, encabezados y la fuente al pie de cada hoja, para que
abra igual en Excel, LibreOffice y Google Sheets. La especificación de cada hoja (HOJAS) la usan también las pruebas
para comparar el libro contra los JSON.
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "docs" / "descargas" / "tablas-fiscales-2026-2027.xlsx"
AZUL = "1A2B4A"
FILA_ENCABEZADO = 4


def cargar(ruta: str) -> dict:
    return json.loads((RAIZ / ruta).read_text(encoding="utf-8"))


def _isr(tarifa: str, ejercicio: int, titulo: str) -> dict:
    return {
        "hoja": f"ISR {tarifa} {ejercicio}", "titulo": titulo, "archivo": "datos/tarifas-isr.json",
        "filtro": {"tarifa": tarifa, "ejercicio": ejercicio},
        "columnas": [("Límite inferior", "limite_inferior_mxn", "dinero"), ("Límite superior", "limite_superior_mxn", "dinero"),
                     ("Cuota fija", "cuota_fija_mxn", "dinero"),
                     ("% sobre el excedente del límite inferior", "tasa_excedente_pct", "pct")],
    }


HOJAS = [
    _isr("mensual", 2026, "Tarifa mensual del ISR 2026 (retenciones de sueldos y salarios)"),
    _isr("quincenal", 2026, "Tarifa quincenal del ISR 2026 (pagos por periodos de 15 días)"),
    _isr("decenal", 2026, "Tarifa decenal del ISR 2026 (pagos por periodos de 10 días)"),
    _isr("semanal", 2026, "Tarifa semanal del ISR 2026 (pagos por periodos de 7 días)"),
    _isr("diaria", 2026, "Tarifa diaria del ISR 2026"),
    _isr("anual", 2026, "Tarifa anual del ISR, ejercicio 2026 (declaración anual de 2027)"),
    _isr("anual", 2025, "Tarifa anual del ISR, ejercicio 2025 (declaración anual de 2026)"),
    {"hoja": "RESICO mensual", "titulo": "RESICO de personas físicas: tabla mensual 2026 y 2027",
     "archivo": "datos/tarifa-resico-personas-fisicas.json", "filtro": {"ejercicio": [2026, 2027]},
     "columnas": [("Ejercicio", "ejercicio", "entero"), ("Ingresos mensuales hasta", "ingresos_mensuales_hasta_mxn", "dinero"),
                  ("Tasa %", "tasa_pct", "pct")]},
    {"hoja": "RESICO anual", "titulo": "RESICO de personas físicas: tabla anual 2026 y 2027",
     "archivo": "datos/tarifa-resico-personas-fisicas-anual.json", "filtro": {},
     "columnas": [("Ejercicio", "ejercicio", "entero"), ("Ingresos anuales hasta", "ingresos_anuales_hasta_mxn", "dinero"),
                  ("Tasa %", "tasa_pct", "pct")]},
    {"hoja": "Subsidio al empleo", "titulo": "Subsidio para el empleo 2026", "archivo": "datos/subsidio-para-el-empleo.json",
     "filtro": {},
     "columnas": [("Desde", "vigente_desde", "fecha"), ("Hasta", "vigente_hasta", "fecha"),
                  ("% de la UMA mensual", "porcentaje_de_la_uma_mensual", "pct"), ("UMA mensual", "uma_mensual_mxn", "dinero"),
                  ("Subsidio mensual", "subsidio_mensual_mxn", "dinero"), ("Subsidio diario", "subsidio_diario_mxn", "dinero"),
                  ("Ingreso mensual máximo", "ingreso_mensual_maximo_mxn", "dinero")]},
    {"hoja": "UMA", "titulo": "Unidad de Medida y Actualización (UMA)", "archivo": "datos/uma.json", "filtro": {},
     "columnas": [("Año", "anio", "entero"), ("Vigente desde", "vigente_desde", "fecha"), ("Vigente hasta", "vigente_hasta", "fecha"),
                  ("Diario", "diario_mxn", "dinero"), ("Mensual", "mensual_mxn", "dinero"), ("Anual", "anual_mxn", "dinero")]},
    {"hoja": "Salarios mínimos", "titulo": "Salarios mínimos generales 2026", "archivo": "datos/salarios-minimos.json",
     "filtro": {},
     "columnas": [("Año", "anio", "entero"), ("Zona", "zona", "texto"), ("Diario", "diario_mxn", "dinero"),
                  ("Incremento %", "incremento_pct", "pct1")]},
    {"hoja": "Recargos", "titulo": "Tasas mensuales de recargos por ejercicio", "archivo": "datos/tasas-de-recargos.json",
     "filtro": {},
     "columnas": [("Ejercicio", "ejercicio", "entero"), ("Prórroga % mensual", "tasa_mensual_prorroga_pct", "pct"),
                  ("Mora % mensual", "tasa_mensual_mora_pct", "pct")]},
    {"hoja": "INPC", "titulo": "Índice Nacional de Precios al Consumidor (base 2Q julio 2018 = 100)",
     "archivo": "datos/inpc-mensual.json", "filtro": {}, "orden": "desc",
     "columnas": [("Mes", "mes", "texto"), ("INPC", "valor", "indice"), ("Publicado en el DOF", "fecha_de_publicacion", "fecha")]},
    {"hoja": "Cuotas IMSS", "titulo": "Cuotas obrero-patronales del IMSS y aportación al INFONAVIT, 2026 y 2027",
     "archivo": "datos/cuotas-imss.json", "filtro": {},
     "columnas": [("Ejercicio", "ejercicio", "entero"), ("Ramo", "ramo", "texto"), ("Concepto", "concepto", "texto"),
                  ("Base", "base", "texto"), ("Patrón %", "patron_pct", "pct3"), ("Trabajador %", "trabajador_pct", "pct3"),
                  ("Fundamento", "fundamento", "texto")]},
    {"hoja": "Tipo de cambio", "titulo": "Tipo de cambio peso-dólar publicado en el DOF (2025 y 2026)",
     "archivo": "datos/tipo-de-cambio-dof.json", "filtro": {}, "orden": "desc",
     "columnas": [("Fecha de publicación en el DOF", "fecha_dof", "fecha"), ("Pesos por dólar", "pesos_por_dolar", "tc")]},
    {"hoja": "Calendario 2027", "titulo": "Calendario fiscal 2027", "archivo": "calendario/calendario-fiscal-2027.json",
     "filtro": {},
     "columnas": [("Fecha", "fecha", "fecha"), ("Día", "dia_de_la_semana", "texto"), ("Obligación", "obligacion", "texto"),
                  ("Periodo", "periodo", "texto"), ("Régimen", "regimenes", "lista"), ("Fecha de ley", "fecha_de_ley", "fecha"),
                  ("Fundamento", "fundamento", "fundamento"), ("Sujeta a", "sujeta_a", "lista")]},
]

FORMATOS = {"dinero": "#,##0.00", "pct": "0.00", "pct1": "0.0", "pct3": "0.000", "indice": "0.000", "tc": "0.0000",
            "entero": "0", "fecha": "dd/mm/yyyy"}
ANCHOS = {"dinero": 18, "pct": 20, "pct1": 14, "pct3": 14, "indice": 12, "tc": 16, "entero": 11, "fecha": 14, "texto": 34,
          "lista": 36, "fundamento": 46}


def registros_de(spec: dict) -> list[dict]:
    doc = cargar(spec["archivo"])
    regs = []
    for r in doc["registros"]:
        ok = True
        for k, v in spec["filtro"].items():
            if isinstance(v, list):
                ok &= r.get(k) in v
            else:
                ok &= r.get(k) == v
        if ok:
            regs.append(r)
    if spec.get("orden") == "desc":
        regs = list(reversed(regs))
    return regs


def valor(r: dict, campo: str, tipo: str):
    v = r.get(campo)
    if v is None:
        return "En adelante" if campo == "limite_superior_mxn" else None
    if tipo in ("dinero", "pct", "pct1", "pct3", "indice", "tc"):
        return float(v)
    if tipo == "entero":
        return int(v)
    if tipo == "fecha":
        return dt.date.fromisoformat(v)
    if tipo == "lista":
        return ", ".join(v) or None
    if tipo == "fundamento":
        return "; ".join(x["referencia"] for x in v)
    return v


def fuente_de(spec: dict, doc: dict, regs: list[dict]) -> str:
    fuentes = []
    for r in regs:
        s = r.get("fuente") or doc.get("fuente")
        if s and s not in fuentes:
            fuentes.append(s)
    if spec["archivo"].startswith("calendario/"):
        return "Fechas calculadas con el CFF, artículo 12, y la librería dias-habiles-fiscales; fundamento en cada renglón."
    if spec["hoja"] == "Cuotas IMSS":
        return "Ley del Seguro Social y Ley del INFONAVIT; fundamento en cada renglón."
    if spec["hoja"] == "INPC":
        return "INEGI, publicado en el Diario Oficial de la Federación (nota del DOF de cada mes en el CSV)."
    return " · ".join(fuentes[:3])


def construir() -> pathlib.Path:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    lee = wb.active
    lee.title = "Léame"
    negrita = Font(name="Calibri", bold=True)
    titulo_f = Font(name="Calibri", bold=True, size=15, color=AZUL)
    gris = Font(name="Calibri", size=10, color="67645C")
    blanco = Font(name="Calibri", bold=True, color="FFFFFF")
    relleno = PatternFill("solid", fgColor=AZUL)
    franja = PatternFill("solid", fgColor="F3F1EC")
    linea = Border(bottom=Side(style="thin", color="DEDBD3"))
    envolver = Alignment(wrap_text=True, vertical="top")

    lee["A1"] = "Tablas fiscales de México 2026-2027"
    lee["A1"].font = titulo_f
    filas = [
        "Tarifas del ISR, RESICO, subsidio para el empleo, UMA, salarios mínimos, recargos, INPC, cuotas del IMSS, tipo "
        "de cambio y el calendario fiscal 2027, cada tabla con su fuente oficial al pie.",
        "",
        "Fecha de consulta de las fuentes: 1 de diciembre de 2026. Los valores van tal como se publicaron en el DOF.",
        "Datos abiertos (JSON y CSV) y cómo se verificó cada valor: https://github.com/Cumplida/datos-fiscales-mx",
        "Consulta en línea: https://cumplida.github.io/datos-fiscales-mx/",
        "Licencia CC BY 4.0: puede usarlo y compartirlo citando «Cumplida, datos-fiscales-mx» y la fuente oficial.",
        "Material de consulta; no constituye asesoría fiscal ni legal. Cumplida · cumplida.com",
        "",
        "Hojas",
    ]
    for i, t in enumerate(filas, start=2):
        lee.cell(row=i, column=1, value=t).alignment = Alignment(wrap_text=True, vertical="top")
    lee.cell(row=10, column=1).font = negrita
    fila = 11
    for spec in HOJAS:
        c = lee.cell(row=fila, column=1, value=f"{spec['hoja']}: {spec['titulo']}")
        c.hyperlink = f"#'{spec['hoja']}'!A1"
        c.font = Font(name="Calibri", color=AZUL, underline="single")
        fila += 1
    fila += 1
    lee.cell(row=fila, column=1, value="Por publicarse (no se incluyen hasta que salgan en el DOF)").font = negrita
    fila += 1
    for archivo in ["datos/tarifas-isr.json", "datos/uma.json", "datos/salarios-minimos.json",
                    "datos/subsidio-para-el-empleo.json"]:
        for p in cargar(archivo).get("por_publicarse", []):
            lee.cell(row=fila, column=1, value=f"{p['que']}: {p['donde']}. {p['cuando']}").alignment = envolver
            fila += 1
    lee.cell(row=fila, column=1, value=("Calendario 2027: todas las fechas del SAT quedan sujetas a la regla 2.1.6 de la "
                                        "RMF para 2027 (días inhábiles), y la DIOT además a la regla 4.5.1.")).alignment = envolver
    lee.column_dimensions["A"].width = 100
    for fila_lee in lee.iter_rows(min_row=2, max_row=lee.max_row):
        for c in fila_lee:
            if c.value and not c.hyperlink:
                c.alignment = envolver
    lee.page_setup.fitToWidth = 1
    lee.page_setup.fitToHeight = 0
    lee.sheet_properties.pageSetUpPr.fitToPage = True

    for spec in HOJAS:
        ws = wb.create_sheet(spec["hoja"])
        doc = cargar(spec["archivo"])
        regs = registros_de(spec)
        cols = spec["columnas"]
        ws["A1"] = spec["titulo"]
        ws["A1"].font = titulo_f
        ws["A1"].alignment = Alignment(wrap_text=True, vertical="top")
        ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max(len(cols), 2))
        ws.row_dimensions[1].height = 22 * (1 + len(spec["titulo"]) // max(int(sum(ANCHOS.get(x[2], 16) for x in cols) / 1.6), 30))
        ws["A2"] = doc.get("descripcion", "")
        ws["A2"].alignment = envolver
        ws["A2"].font = gris
        ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max(len(cols), 2))
        ws.row_dimensions[2].height = 14 * (1 + len(ws["A2"].value) // max(sum(ANCHOS.get(x[2], 16) for x in cols), 40))
        for j, (enc, _, tipo) in enumerate(cols, start=1):
            c = ws.cell(row=FILA_ENCABEZADO, column=j, value=enc)
            c.font = blanco
            c.fill = relleno
            c.alignment = Alignment(wrap_text=True, vertical="center",
                                    horizontal="left" if tipo in ("texto", "lista", "fundamento") else "right")
            ws.column_dimensions[get_column_letter(j)].width = ANCHOS.get(tipo, 16)
        ws.row_dimensions[FILA_ENCABEZADO].height = 45
        for i, r in enumerate(regs):
            fila = FILA_ENCABEZADO + 1 + i
            for j, (_, campo, tipo) in enumerate(cols, start=1):
                c = ws.cell(row=fila, column=j, value=valor(r, campo, tipo))
                if tipo in FORMATOS and not isinstance(c.value, str):
                    c.number_format = FORMATOS[tipo]
                if tipo in ("texto", "lista", "fundamento"):
                    c.alignment = Alignment(wrap_text=True, vertical="top")
                else:
                    c.alignment = Alignment(horizontal="right", vertical="top")
                c.border = linea
                if i % 2:
                    c.fill = franja
        pie = FILA_ENCABEZADO + len(regs) + 2
        ancho_total = sum(ANCHOS.get(tipo, 16) for _, _, tipo in cols)
        ultima = max(len(cols), 2)
        notas = ["Fuente: " + fuente_de(spec, doc, regs),
                 f"Fecha de consulta: {doc['fecha_de_consulta']}. Datos y método: github.com/Cumplida/datos-fiscales-mx",
                 "Cumplida · cumplida.com · CC BY 4.0 · Material de consulta; no constituye asesoría fiscal ni legal."]
        notas += [f"Por publicarse: {p['que']}. {p['cuando']}" for p in doc.get("por_publicarse", [])]
        for k, texto in enumerate(notas):
            c = ws.cell(row=pie + k, column=1, value=texto)
            c.font = gris
            c.alignment = envolver
            ws.merge_cells(start_row=pie + k, start_column=1, end_row=pie + k, end_column=ultima)
            ws.row_dimensions[pie + k].height = 14 * (1 + len(texto) // max(ancho_total, 40))
        ws.print_area = f"A1:{get_column_letter(ultima)}{pie + len(notas) - 1}"
        ws.freeze_panes = ws.cell(row=FILA_ENCABEZADO + 1, column=1)
        ws.page_setup.orientation = "landscape" if len(cols) > 4 else "portrait"
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.print_title_rows = f"{FILA_ENCABEZADO}:{FILA_ENCABEZADO}"
        ws.oddFooter.center.text = "Cumplida · cumplida.com · datos-fiscales-mx · CC BY 4.0"
    wb.properties.creator = "Cumplida"
    wb.properties.title = "Tablas fiscales de México 2026-2027"
    wb.properties.created = dt.datetime(2026, 12, 1)
    wb.properties.modified = dt.datetime(2026, 12, 1)
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    wb.save(SALIDA)
    return SALIDA


if __name__ == "__main__":
    print(construir())
