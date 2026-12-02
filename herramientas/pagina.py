#!/usr/bin/env python3
"""Arma el sitio de GitHub Pages (docs/): las tablas, el calendario 2027, las imágenes PNG y el PDF imprimible.

Uso:  python3 herramientas/pagina.py            # HTML, copias de descarga, PNG y PDF
      python3 herramientas/pagina.py --sin-imagenes   # sólo HTML y copias (no abre el navegador)

Las imágenes y el PDF se dibujan con Chromium sin interfaz (variable CHROME o chrome-headless-shell de Playwright),
un proceso a la vez, y cada proceso termina antes del siguiente.
"""
from __future__ import annotations

import datetime as dt
import glob
import html
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import urllib.parse

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DOCS = RAIZ / "docs"
PLANTILLA = pathlib.Path(__file__).resolve().parent / "plantilla"
BASE = "https://cumplida.github.io/datos-fiscales-mx/"
REPO = "https://github.com/Cumplida/datos-fiscales-mx"
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
         "noviembre", "diciembre"]
E = html.escape


def cargar(ruta: str) -> dict:
    return json.loads((RAIZ / ruta).read_text(encoding="utf-8"))


def fecha_larga(iso: str) -> str:
    d = dt.date.fromisoformat(iso)
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}"


def corto_imss(r: dict) -> str:
    c = r["concepto"]
    if c.startswith("Cuota patronal, salario base de cotización de "):
        return "Cesantía y vejez, patrón: SBC de " + c.split(" de cotización de ", 1)[1]
    if r["ramo"] == "Enfermedades y maternidad":
        return "Enfermedades y maternidad: " + c[0].lower() + c[1:]
    return f"{r['ramo']}: {c[0].lower() + c[1:]}"


def dinero(v) -> str:
    return "En adelante" if v is None else f"{float(v):,.2f}"


# --------------------------------------------------------------------------- tablas

def tablas() -> list[dict]:
    """Cada tabla: id, titulo, desc, encabezados, filas [(texto, valor_crudo)], fuente(s), descargas, liga a cumplida.com."""
    out = []
    isr = cargar("datos/tarifas-isr.json")
    nombres = {"mensual": "Tarifa mensual del ISR", "quincenal": "Tarifa quincenal del ISR", "decenal": "Tarifa decenal del ISR",
               "semanal": "Tarifa semanal del ISR", "diaria": "Tarifa diaria del ISR", "anual": "Tarifa anual del ISR"}
    usos = {"mensual": ("Retenciones mensuales de sueldos y salarios (LISR 96). Para los pagos provisionales de actividad "
                        "empresarial y profesional (LISR 106) el Anexo 8 publica la tarifa acumulada en "
                        "tablas de 1 a 12 meses, que no se reproducen aquí."),
            "quincenal": "Retenciones cuando el pago corresponde a un periodo de 15 días.",
            "decenal": "Retenciones cuando el pago corresponde a un periodo de 10 días.",
            "semanal": "Retenciones cuando el pago corresponde a un periodo de 7 días.",
            "diaria": "Retenciones en función del trabajo realizado y no de los días laborados.",
            "anual": "Cálculo del impuesto del ejercicio de personas físicas (declaración anual y cálculo anual del patrón)."}
    for tarifa, ej in [("mensual", 2026), ("quincenal", 2026), ("semanal", 2026), ("decenal", 2026), ("diaria", 2026),
                       ("anual", 2026), ("anual", 2025)]:
        rs = [r for r in isr["registros"] if r["tarifa"] == tarifa and r["ejercicio"] == ej]
        titulo = f"{nombres[tarifa]} {ej}" if tarifa != "anual" else f"{nombres[tarifa]}, ejercicio {ej}"
        desc = usos[tarifa] + (" Se usa en la declaración anual que se presenta en abril de 2026." if ej == 2025 else "")
        out.append({
            "id": f"isr-{tarifa}-{ej}", "grupo": "ISR", "titulo": titulo, "desc": desc,
            "encabezados": ["Límite inferior", "Límite superior", "Cuota fija", "% sobre excedente del límite inferior"],
            "numericas": [0, 1, 2, 3],
            "filas": [[(dinero(r["limite_inferior_mxn"]), r["limite_inferior_mxn"]),
                       (dinero(r["limite_superior_mxn"]), r["limite_superior_mxn"] or "En adelante"),
                       (dinero(r["cuota_fija_mxn"]), r["cuota_fija_mxn"]), (r["tasa_excedente_pct"], r["tasa_excedente_pct"])]
                      for r in rs],
            "fuente": [(rs[0]["fuente"], rs[0]["url"])], "csv": "tarifas-isr", "pie": "Anexo 8 de la RMF para 2026 · DOF 28/12/2025",
            "relacionada": ("Herramientas fiscales de Cumplida", "https://cumplida.com/herramientas"),
        })
    res = cargar("datos/tarifa-resico-personas-fisicas.json")
    r26 = [r for r in res["registros"] if r["ejercicio"] == 2026]
    r27 = [r for r in res["registros"] if r["ejercicio"] == 2027]
    out.append({
        "id": "resico-mensual", "grupo": "RESICO", "titulo": "RESICO de personas físicas: tabla mensual 2026 y 2027",
        "desc": ("Tasa sobre los ingresos del mes efectivamente cobrados, sin IVA (LISR 113-E). Para 2027 el último renglón y "
                 "el tope del régimen suben de 3.5 a 5 millones de pesos (reforma publicada en el DOF el 13 de noviembre de 2026)."),
        "encabezados": ["Ingresos mensuales hasta (2026)", "Tasa 2026 %", "Ingresos mensuales hasta (2027)", "Tasa 2027 %"],
        "numericas": [0, 1, 2, 3],
        "filas": [[(dinero(a["ingresos_mensuales_hasta_mxn"]), a["ingresos_mensuales_hasta_mxn"]), (a["tasa_pct"], a["tasa_pct"]),
                   (dinero(b["ingresos_mensuales_hasta_mxn"]), b["ingresos_mensuales_hasta_mxn"]), (b["tasa_pct"], b["tasa_pct"])]
                  for a, b in zip(r26, r27)],
        "fuente": [(r26[0]["fuente"], r26[0]["url"]), (r27[0]["fuente"], r27[0]["url"])],
        "csv": "tarifa-resico-personas-fisicas", "pie": "LISR 113-E · DOF 12/11/2021 y 13/11/2026",
        "relacionada": ("Herramientas fiscales de Cumplida", "https://cumplida.com/herramientas"),
    })
    ra = cargar("datos/tarifa-resico-personas-fisicas-anual.json")
    a26 = [r for r in ra["registros"] if r["ejercicio"] == 2026]
    a27 = [r for r in ra["registros"] if r["ejercicio"] == 2027]
    out.append({
        "id": "resico-anual", "grupo": "RESICO", "titulo": "RESICO de personas físicas: tabla anual 2026 y 2027",
        "desc": "Tasa sobre los ingresos del ejercicio para la declaración anual de abril (LISR 113-F).",
        "encabezados": ["Ingresos anuales hasta (2026)", "Tasa 2026 %", "Ingresos anuales hasta (2027)", "Tasa 2027 %"],
        "numericas": [0, 1, 2, 3],
        "filas": [[(dinero(a["ingresos_anuales_hasta_mxn"]), a["ingresos_anuales_hasta_mxn"]), (a["tasa_pct"], a["tasa_pct"]),
                   (dinero(b["ingresos_anuales_hasta_mxn"]), b["ingresos_anuales_hasta_mxn"]), (b["tasa_pct"], b["tasa_pct"])]
                  for a, b in zip(a26, a27)],
        "fuente": [(a26[0]["fuente"], a26[0]["url"]), (a27[0]["fuente"], a27[0]["url"])],
        "csv": "tarifa-resico-personas-fisicas-anual", "pie": "LISR 113-F · DOF 12/11/2021 y 13/11/2026",
        "relacionada": ("Herramientas fiscales de Cumplida", "https://cumplida.com/herramientas"),
    })
    sub = cargar("datos/subsidio-para-el-empleo.json")
    out.append({
        "id": "subsidio-para-el-empleo", "grupo": "Indicadores", "titulo": "Subsidio para el empleo 2026",
        "desc": sub["descripcion"],
        "encabezados": ["Vigencia", "% de la UMA mensual", "UMA mensual", "Subsidio mensual", "Subsidio diario",
                        "Ingreso mensual máximo"],
        "numericas": [1, 2, 3, 4, 5],
        "filas": [[(f"{fecha_larga(r['vigente_desde'])} al {fecha_larga(r['vigente_hasta'])}", f"{r['vigente_desde']} a {r['vigente_hasta']}"),
                   (r["porcentaje_de_la_uma_mensual"], r["porcentaje_de_la_uma_mensual"]),
                   (dinero(r["uma_mensual_mxn"]), r["uma_mensual_mxn"]), (dinero(r["subsidio_mensual_mxn"]), r["subsidio_mensual_mxn"]),
                   (dinero(r["subsidio_diario_mxn"]), r["subsidio_diario_mxn"]),
                   (dinero(r["ingreso_mensual_maximo_mxn"]), r["ingreso_mensual_maximo_mxn"])] for r in sub["registros"]],
        "fuente": [(sub["registros"][0]["fuente"].split(" y transitorio")[0], sub["registros"][0]["url"])],
        "csv": "subsidio-para-el-empleo", "pie": "Decreto del subsidio para el empleo · DOF 31/12/2025",
        "relacionada": ("Herramientas fiscales de Cumplida", "https://cumplida.com/herramientas"),
        "por_publicarse": sub.get("por_publicarse", []),
    })
    uma = cargar("datos/uma.json")
    out.append({
        "id": "uma", "grupo": "Indicadores", "titulo": "Unidad de Medida y Actualización (UMA)", "desc": uma["descripcion"],
        "encabezados": ["Año", "Vigencia", "Diario", "Mensual", "Anual"], "numericas": [2, 3, 4],
        "filas": [[(str(r["anio"]), str(r["anio"])),
                   (f"{fecha_larga(r['vigente_desde'])} al {fecha_larga(r['vigente_hasta'])}", f"{r['vigente_desde']} a {r['vigente_hasta']}"),
                   (dinero(r["diario_mxn"]), r["diario_mxn"]), (dinero(r["mensual_mxn"]), r["mensual_mxn"]),
                   (dinero(r["anual_mxn"]), r["anual_mxn"])] for r in reversed(uma["registros"])],
        "fuente": [("INEGI, UMA 2026, DOF del 9 de enero de 2026", uma["registros"][1]["url"]),
                   ("INEGI, UMA 2025, DOF del 10 de enero de 2025", uma["registros"][0]["url"])],
        "csv": "uma", "pie": "INEGI · DOF 09/01/2026 y 10/01/2025",
        "relacionada": ("Herramientas fiscales de Cumplida", "https://cumplida.com/herramientas"),
        "por_publicarse": uma.get("por_publicarse", []),
    })
    sm = cargar("datos/salarios-minimos.json")
    out.append({
        "id": "salarios-minimos", "grupo": "Indicadores", "titulo": "Salarios mínimos generales 2026", "desc": sm["descripcion"],
        "encabezados": ["Zona", "Salario mínimo diario", "Incremento %"], "numericas": [1, 2],
        "filas": [[(r["zona"], r["zona"]), (dinero(r["diario_mxn"]), r["diario_mxn"]), (r["incremento_pct"], r["incremento_pct"])]
                  for r in sm["registros"]],
        "fuente": [("Resolución de la CONASAMI, DOF del 9 de diciembre de 2025", sm["registros"][0]["url"])],
        "csv": "salarios-minimos", "pie": "CONASAMI · DOF 09/12/2025",
        "relacionada": ("Herramientas fiscales de Cumplida", "https://cumplida.com/herramientas"),
        "por_publicarse": sm.get("por_publicarse", []),
    })
    rec = cargar("datos/tasas-de-recargos.json")
    out.append({
        "id": "recargos", "grupo": "Indicadores", "titulo": "Tasas mensuales de recargos", "desc": rec["descripcion"],
        "encabezados": ["Ejercicio", "Prórroga % mensual", "Mora % mensual"], "numericas": [1, 2],
        "filas": [[(str(r["ejercicio"]), str(r["ejercicio"])), (r["tasa_mensual_prorroga_pct"], r["tasa_mensual_prorroga_pct"]),
                   (r["tasa_mensual_mora_pct"], r["tasa_mensual_mora_pct"])] for r in reversed(rec["registros"])],
        "fuente": [("Ley de Ingresos de la Federación de cada ejercicio y CFF, artículo 21", rec["registros"][-1]["url"])],
        "csv": "tasas-de-recargos", "pie": "Ley de Ingresos de la Federación · CFF 21",
        "relacionada": ("Calculadora de recargos y actualización", "https://cumplida.com/herramientas/recargos-y-actualizacion"),
    })
    inpc = cargar("datos/inpc-mensual.json")
    ult = inpc["registros"][-13:]
    out.append({
        "id": "inpc", "grupo": "Indicadores", "titulo": "INPC: últimos 13 meses",
        "desc": (f"{inpc['descripcion']} Base {inpc['base']}. La serie completa desde julio de 2018 está en el CSV y en el Excel."),
        "encabezados": ["Mes", "INPC", "Publicado en el DOF"], "numericas": [1],
        "filas": [[(f"{MESES[int(r['mes'][5:]) - 1].capitalize()} de {r['mes'][:4]}", r["mes"]), (r["valor"], r["valor"]),
                   (fecha_larga(r["fecha_de_publicacion"]), r["fecha_de_publicacion"])] for r in reversed(ult)],
        "fuente": [("INEGI, publicado en el DOF; nota del mes más reciente", ult[-1]["url"])],
        "csv": "inpc-mensual", "pie": "INEGI · publicado en el DOF",
        "relacionada": ("INPC en cumplida.com", "https://cumplida.com/herramientas/inpc"),
    })
    imss = cargar("datos/cuotas-imss.json")
    c26 = [r for r in imss["registros"] if r["ejercicio"] == 2026]
    c27 = [r for r in imss["registros"] if r["ejercicio"] == 2027]
    out.append({
        "id": "cuotas-imss", "grupo": "Seguridad social", "titulo": "Cuotas obrero-patronales del IMSS e INFONAVIT 2026 y 2027",
        "desc": imss["descripcion"],
        "encabezados": ["Ramo y concepto", "Base", "Trabajador %", "Patrón 2026 %", "Patrón 2027 %"], "numericas": [2, 3, 4],
        "filas": [[(corto_imss(a), corto_imss(a)), (a["base"], a["base"]),
                   (a["trabajador_pct"], a["trabajador_pct"]), (a["patron_pct"], a["patron_pct"]), (b["patron_pct"], b["patron_pct"])]
                  for a, b in zip(c26, c27)],
        "fuente": [("Ley del Seguro Social (texto vigente, Cámara de Diputados)", "https://www.diputados.gob.mx/LeyesBiblio/pdf/LSS.pdf"),
                   ("Decreto de reforma a la LSS, DOF del 16 de diciembre de 2020 (tabla gradual de cesantía y vejez)",
                    "https://dof.gob.mx/nota_to_doc.php?codnota=5607729")],
        "csv": "cuotas-imss", "pie": "LSS 25, 106, 107, 147, 168, 211 · LINFONAVIT 29",
        "relacionada": ("Herramientas fiscales de Cumplida", "https://cumplida.com/herramientas"),
    })
    tc = cargar("datos/tipo-de-cambio-dof.json")
    ult = tc["registros"][-20:]
    out.append({
        "id": "tipo-de-cambio", "grupo": "Indicadores", "titulo": "Tipo de cambio del DOF: últimas 20 publicaciones",
        "desc": tc["descripcion"] + " Todas las publicaciones desde enero de 2025 están en el CSV y en el Excel.",
        "encabezados": ["Fecha de publicación en el DOF", "Pesos por dólar"], "numericas": [1],
        "filas": [[(fecha_larga(r["fecha_dof"]), r["fecha_dof"]), (r["pesos_por_dolar"], r["pesos_por_dolar"])] for r in reversed(ult)],
        "fuente": [("Banco de México, publicado en el Diario Oficial de la Federación", tc["url"])],
        "csv": "tipo-de-cambio-dof", "pie": "Banco de México · publicado en el DOF",
        "relacionada": ("Herramientas fiscales de Cumplida", "https://cumplida.com/herramientas"),
    })
    return out


# --------------------------------------------------------------------------- piezas comunes

def marco(nombre: str) -> str:
    return (PLANTILLA / nombre).read_text(encoding="utf-8").rstrip("\n")


def head(titulo: str, desc: str, ruta: str, imagen: str) -> str:
    url = BASE + ruta
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<!-- cumplida:head -->
<link rel="icon" href="marca/favicon.svg" type="image/svg+xml">
<link rel="icon" href="marca/icono-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="marca/icono-180.png">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0f1a2e" media="(prefers-color-scheme: dark)">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Cumplida · herramientas abiertas">
<meta property="og:locale" content="es_MX">
<meta property="og:title" content="{E(titulo)} · Cumplida">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}{imagen}">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="marca/cumplida.css">
<!-- /cumplida:head -->
<title>{E(titulo)} · Cumplida</title>
<meta name="description" content="{E(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="sitio.css">
</head>
<body>
<!-- cumplida:cabecera -->
{marco("cabecera.html")}
<!-- /cumplida:cabecera -->
"""


def pie(script: str = "") -> str:
    return f"""<!-- cumplida:pie -->
{marco("pie.html")}
<!-- /cumplida:pie -->
{script}
</body>
</html>
"""


CSS = """/* Estilos propios de las páginas de datos-fiscales-mx (la marca está en marca/cumplida.css). */
.cm-cabecera__dentro, .cm-pie__dentro { max-width: 1080px; }
main { max-width: 1080px; margin: 0 auto; padding: 32px 16px 0; box-sizing: border-box; }
h1 { font-size: 32px; line-height: 1.15; font-weight: 600; letter-spacing: -0.015em; margin: 0 0 10px; color: var(--marca); }
h2 { font-size: 21px; font-weight: 600; margin: 0 0 6px; letter-spacing: -0.01em; }
h3 { font-size: 17px; font-weight: 600; margin: 0 0 8px; }
.entrada { font-size: 18px; color: var(--suave); max-width: 64ch; margin: 0 0 18px; }
.botones { display: flex; flex-wrap: wrap; gap: 10px; margin: 0 0 12px; }
.boton { display: inline-flex; align-items: center; gap: 6px; padding: 9px 14px; border-radius: 8px; border: 1px solid var(--linea);
  background: var(--papel); color: var(--tinta); font: inherit; font-size: 15px; font-weight: 500; text-decoration: none; cursor: pointer; }
.boton:hover { border-color: var(--acento); }
.boton--principal { background: var(--azul); border-color: var(--azul); color: #fff; }
@media (prefers-color-scheme: dark) { .boton--principal { background: #9db8e8; border-color: #9db8e8; color: #0f1a2e; } }
.boton--chico { padding: 6px 11px; font-size: 14px; }
.meta { color: var(--suave); font-size: 14px; margin: 0 0 24px; }
.aviso { background: var(--aviso-fondo); color: var(--tinta); border-radius: 10px; padding: 14px 18px; margin: 0 0 28px; }
.aviso h2 { font-size: 16px; color: var(--aviso); margin-bottom: 6px; }
.aviso ul { margin: 0; padding-left: 20px; }
.aviso li { margin: 4px 0; }
.indice { display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 32px; padding: 0; list-style: none; }
.indice a { display: inline-block; padding: 5px 11px; border-radius: 999px; border: 1px solid var(--linea); background: var(--papel);
  text-decoration: none; color: var(--tinta); font-size: 14px; }
.indice a:hover { border-color: var(--acento); }
.tabla { background: var(--papel); border: 1px solid var(--linea); border-radius: 12px; padding: 22px 22px 18px; margin: 0 0 22px;
  scroll-margin-top: 16px; }
.tabla .desc { color: var(--suave); font-size: 15px; margin: 0 0 14px; max-width: 80ch; }
.envoltura { overflow-x: auto; -webkit-overflow-scrolling: touch; margin: 0 -4px; }
table { border-collapse: collapse; width: 100%; font-size: 15px; }
th { text-align: right; font-weight: 600; font-size: 13px; color: var(--suave); border-bottom: 2px solid var(--marca);
  padding: 8px 10px; vertical-align: bottom; }
td { text-align: right; padding: 7px 10px; border-bottom: 1px solid var(--linea); white-space: nowrap; }
th.texto, td.texto { text-align: left; white-space: normal; }
tbody tr:nth-child(even) td { background: color-mix(in srgb, var(--fondo) 55%, transparent); }
.fuente { font-size: 13px; color: var(--suave); margin: 12px 0 12px; }
.acciones { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
.acciones .relacionada { margin-left: auto; font-size: 14px; }
.pendiente { font-size: 14px; color: var(--aviso); background: var(--aviso-fondo); border-radius: 8px; padding: 8px 12px; margin: 12px 0 0; }
.relacionadas { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; margin: 8px 0 0; }
.relacionadas a { display: block; padding: 14px 16px; border: 1px solid var(--linea); border-radius: 10px; background: var(--papel);
  text-decoration: none; color: var(--tinta); }
.relacionadas a strong { display: block; color: var(--acento); margin-bottom: 2px; }
.relacionadas a span { font-size: 14px; color: var(--suave); }
.copiado { font-size: 14px; color: var(--bien); }
/* Calendario */
.suscribir { display: grid; gap: 10px; margin: 0 0 28px; }
.suscribir .fila { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 10px; background: var(--papel); border: 1px solid var(--linea);
  border-radius: 10px; padding: 12px 14px; }
.suscribir .fila strong { flex: 1 1 260px; font-weight: 600; }
.filtros { display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 20px; }
.filtros button[aria-pressed="true"] { background: var(--azul); border-color: var(--azul); color: #fff; }
.mes { margin: 0 0 26px; }
.mes h2 { text-transform: capitalize; border-bottom: 2px solid var(--marca); padding-bottom: 6px; margin-bottom: 4px; }
.fecha { display: grid; grid-template-columns: 64px 1fr; gap: 14px; padding: 12px 0; border-bottom: 1px solid var(--linea); }
.dia { text-align: center; line-height: 1.1; }
.dia b { display: block; font-size: 28px; font-weight: 600; color: var(--marca); }
.dia span { font-size: 12px; color: var(--suave); }
.oblig { margin: 0 0 4px; }
.oblig strong { font-weight: 600; }
.etiquetas { display: flex; flex-wrap: wrap; gap: 6px; margin: 4px 0; }
.etiqueta { font-size: 12px; padding: 2px 8px; border-radius: 999px; background: var(--fondo); border: 1px solid var(--linea); color: var(--suave); }
.etiqueta--corrida { background: var(--bien-fondo); color: var(--bien); border-color: transparent; }
.etiqueta--sujeta { background: var(--aviso-fondo); color: var(--aviso); border-color: transparent; }
.nota { font-size: 14px; color: var(--suave); margin: 2px 0 0; }
.item + .item { margin-top: 12px; padding-top: 12px; border-top: 1px dashed var(--linea); }
.oculto { display: none; }
@media (max-width: 560px) {
  main { padding-top: 22px; }
  h1 { font-size: 26px; }
  .entrada { font-size: 16px; }
  .tabla { padding: 16px 14px 14px; border-radius: 10px; }
  table { font-size: 14px; }
  th, td { padding: 6px 6px; }
  .acciones .relacionada { margin-left: 0; width: 100%; }
}
"""


def relacionadas() -> str:
    ligas = [("Plazos fiscales", "https://cumplida.com/plazos", "Cuándo vence cada obligación y cómo se cuenta un plazo."),
             ("Calendario fiscal 2027", "https://cumplida.com/plazos/calendario-2027", "Las fechas del año, explicadas."),
             ("Días inhábiles del SAT", "https://cumplida.com/plazos/dias-inhabiles", "Qué días no corren los plazos."),
             ("Herramientas fiscales", "https://cumplida.com/herramientas", "Calculadoras y lectores gratuitos de Cumplida.")]
    return "<div class=\"relacionadas\">" + "".join(
        f'<a href="{u}"><strong>{E(t)}</strong><span>{E(d)}</span></a>' for t, u, d in ligas) + "</div>"


def tabla_html(t: dict, con_id: bool = True) -> str:
    th = "".join(f'<th scope="col"{"" if i in t["numericas"] else " class=\"texto\""}>{E(h)}</th>'
                 for i, h in enumerate(t["encabezados"]))
    filas = []
    for f in t["filas"]:
        celdas = "".join(f'<td{"" if i in t["numericas"] else " class=\"texto\""} data-v="{E(str(v))}">{E(txt)}</td>'
                         for i, (txt, v) in enumerate(f))
        filas.append(f"<tr>{celdas}</tr>")
    ident = f' id="t-{t["id"]}"' if con_id else ""
    return f'<table{ident}><thead><tr>{th}</tr></thead><tbody>{"".join(filas)}</tbody></table>'


# --------------------------------------------------------------------------- página de tablas

def pagina_tablas(ts: list[dict], pendientes: list[dict]) -> str:
    desc = ("Tarifas del ISR, RESICO, UMA, salarios mínimos, subsidio para el empleo, recargos, INPC, cuotas del IMSS y tipo "
            "de cambio de 2026 y lo ya publicado para 2027, con la fuente oficial de cada valor. Para copiar, descargar en "
            "Excel o compartir.")
    partes = [head("Tablas e indicadores fiscales de México", desc, "", "img/isr-mensual-2026.png"), "<main>"]
    partes.append(f"""<h1>Tablas e indicadores fiscales de México</h1>
<p class="entrada">Las tarifas del ISR, el RESICO, la UMA, los salarios mínimos, el subsidio para el empleo, los recargos, el
INPC, las cuotas del IMSS y el tipo de cambio, con la publicación oficial de cada valor. Cópielas a su hoja de cálculo,
descárguelas o compártalas como imagen.</p>
<div class="botones">
<a class="boton boton--principal" href="descargas/tablas-fiscales-2026-2027.xlsx" download>Descargar todas en Excel</a>
<a class="boton" href="calendario.html">Calendario fiscal 2027</a>
<a class="boton" href="{REPO}/tree/main/datos">Datos abiertos (JSON y CSV)</a>
</div>
<p class="meta">Fuentes consultadas el 1 de diciembre de 2026. Se actualizan cuando el DOF publica un valor nuevo.</p>
<section class="aviso" aria-labelledby="por-publicarse"><h2 id="por-publicarse">Por publicarse para 2027</h2><ul>""")
    for p in pendientes:
        partes.append(f"<li><strong>{E(p['que'])}.</strong> {E(p['donde'])}. {E(p['cuando'])}</li>")
    partes.append("""<li><strong>Ya publicado para 2027:</strong> la tabla del RESICO de personas físicas (reforma a la LISR,
DOF del 13 de noviembre de 2026), las tasas de recargos (Ley de Ingresos de 2027) y la tabla gradual de la cuota patronal de
cesantía y vejez del IMSS (decreto de 2020).</li></ul></section>
<nav aria-label="Tablas"><ul class="indice">""")
    for t in ts:
        partes.append(f'<li><a href="#{t["id"]}">{E(t["titulo"].replace(" de personas físicas", ""))}</a></li>')
    partes.append("</ul></nav>")
    for t in ts:
        fuentes = " · ".join(f'<a href="{E(u)}">{E(s)}</a>' for s, u in t["fuente"])
        pend = "".join(f'<p class="pendiente"><strong>Por publicarse:</strong> {E(p["que"])}. {E(p["cuando"])}</p>'
                       for p in t.get("por_publicarse", []))
        rel_t, rel_u = t["relacionada"]
        partes.append(f"""<section class="tabla" id="{t['id']}" aria-labelledby="h-{t['id']}">
<h2 id="h-{t['id']}">{E(t['titulo'])}</h2>
<p class="desc">{E(t['desc'])}</p>
<div class="envoltura">{tabla_html(t)}</div>
<p class="fuente">Fuente: {fuentes}. Consultado el 1 de diciembre de 2026.</p>
<div class="acciones">
<button class="boton boton--chico" type="button" data-copiar="t-{t['id']}">Copiar tabla</button>
<a class="boton boton--chico" href="descargas/{t['csv']}.csv" download>CSV</a>
<a class="boton boton--chico" href="descargas/{t['csv']}.json" download>JSON</a>
<a class="boton boton--chico" href="img/{t['id']}.png" download>Imagen para compartir</a>
<span class="copiado" role="status" aria-live="polite"></span>
<a class="relacionada" href="{rel_u}">{E(rel_t)}</a>
</div>{pend}
</section>""")
    partes.append(f"""<section aria-labelledby="h-rel"><h2 id="h-rel">En cumplida.com</h2>{relacionadas()}</section>
<p class="meta" style="margin-top:22px">Licencia CC BY 4.0: úselas y compártalas citando «Cumplida, datos-fiscales-mx» y la fuente
oficial. Si encuentra una diferencia con el DOF, <a href="{REPO}/issues/new/choose">avísenos</a>.</p>
</main>""")
    partes.append(pie(SCRIPT_COPIAR))
    return "\n".join(partes)


SCRIPT_COPIAR = """<script>
document.querySelectorAll('[data-copiar]').forEach(function (b) {
  b.addEventListener('click', function () {
    var t = document.getElementById(b.getAttribute('data-copiar'));
    var filas = [].map.call(t.rows, function (r) {
      return [].map.call(r.cells, function (c) { return c.hasAttribute('data-v') ? c.getAttribute('data-v') : c.textContent.trim(); }).join('\\t');
    });
    var aviso = b.parentNode.querySelector('.copiado');
    var listo = function () { aviso.textContent = 'Copiada. Péguela en Excel o Google Sheets.'; setTimeout(function () { aviso.textContent = ''; }, 4000); };
    var texto = filas.join('\\n');
    if (navigator.clipboard && window.isSecureContext) { navigator.clipboard.writeText(texto).then(listo); }
    else { var a = document.createElement('textarea'); a.value = texto; document.body.appendChild(a); a.select(); document.execCommand('copy'); a.remove(); listo(); }
  });
});
</script>"""


# --------------------------------------------------------------------------- calendario

def ligas_ics(archivo: str, nombre: str) -> dict:
    https = BASE + archivo
    webcal = "webcal://" + https.split("://", 1)[1]
    return {"google": "https://calendar.google.com/calendar/render?cid=" + urllib.parse.quote(webcal, safe=""),
            "outlook": ("https://outlook.live.com/calendar/0/addfromweb?url=" + urllib.parse.quote(https, safe="")
                        + "&name=" + urllib.parse.quote(nombre, safe="")),
            "webcal": webcal, "ics": archivo}


def pagina_calendario(cal: dict) -> str:
    desc = ("Las fechas de 2027 de las declaraciones mensuales, la DIOT, las anuales, la PTU y las informativas, por régimen y "
            "con su fundamento. Agréguelo a Google Calendar u Outlook, o imprímalo.")
    regs = cal["registros"]
    nombres = {r["id"]: r["nombre"] for r in cal["regimenes"]}
    p = [head("Calendario fiscal 2027", desc, "calendario.html", "img/calendario-2027.png"), "<main>"]
    p.append(f"""<h1>Calendario fiscal 2027</h1>
<p class="entrada">Las fechas de 2027 de las declaraciones mensuales, la DIOT, las anuales del ejercicio 2026, la PTU y las
informativas con fecha en ley, por régimen, cada una con su fundamento y corrida al día hábil cuando la fecha de ley cae en
sábado, domingo o día de descanso (CFF, artículo 12).</p>
<div class="botones">
<a class="boton boton--principal" href="descargas/calendario-fiscal-2027.pdf" download>Descargar PDF para imprimir</a>
<a class="boton" href="descargas/tablas-fiscales-2026-2027.xlsx" download>Excel</a>
<a class="boton" href="descargas/calendario-fiscal-2027.csv" download>CSV</a>
<a class="boton" href="descargas/calendario-fiscal-2027.json" download>JSON</a>
<a class="boton" href="img/calendario-2027.png" download>Imagen para compartir</a>
<a class="boton" href="index.html">Tablas e indicadores</a>
</div>
<p class="meta">{len(regs)} fechas. Calculado el 1 de diciembre de 2026 con la librería abierta
<a href="https://github.com/Cumplida/dias-habiles-fiscales">dias-habiles-fiscales</a>.</p>
<section class="aviso" aria-labelledby="h-aviso"><h2 id="h-aviso">Antes de usarlo</h2><ul>
<li>La Resolución Miscelánea Fiscal para 2027 aún no se publica. Su regla 2.1.6 puede declarar días inhábiles del SAT; si uno
coincide con una fecha de aquí, el plazo se corre al día hábil siguiente. Por eso las fechas del SAT llevan la marca
<span class="etiqueta etiqueta--sujeta">sujeta a la regla 2.1.6 de 2027</span>.</li>
<li>DIOT: se muestra el día 17 que fija la Ley del IVA. En 2026 la regla 4.5.1 permitió presentarla durante todo el mes
siguiente; para 2027 depende de la RMF para 2027.</li>
<li>Las vacaciones del SAT no mueven estas fechas: para declarar y pagar son días hábiles (CFF, artículo 12).</li>
<li>PTU: se cuenta en días naturales (LFT, artículo 122) y no se corre; el día sesenta de las personas morales cae en domingo.</li>
<li>No incluye los días adicionales por el sexto dígito del RFC: no encontramos vigente para 2027 la disposición que los da.</li>
</ul></section>
<h2>Agregar a mi calendario</h2>
<p class="desc" style="color:var(--suave);margin:0 0 12px">Se suscribe una vez y las fechas aparecen en su calendario; si
publicamos una corrección (por ejemplo, cuando salga la regla 2.1.6 de 2027), se actualiza sola.</p>
<div class="suscribir">""")
    for a in cal["calendarios_ics"]:
        l = ligas_ics(a["archivo"], a["nombre"])
        etiqueta = "Todas las obligaciones" if a["id"] == "general" else nombres[a["id"]]
        p.append(f"""<div class="fila"><strong>{E(etiqueta)} <span class="etiqueta">{a['eventos']} fechas</span></strong>
<a class="boton boton--chico" href="{E(l['google'])}">Google Calendar</a>
<a class="boton boton--chico" href="{E(l['outlook'])}">Outlook</a>
<a class="boton boton--chico" href="{E(l['webcal'])}">Apple Calendar</a>
<a class="boton boton--chico" href="{E(l['ics'])}" download>Archivo .ics</a></div>""")
    p.append('</div>\n<h2>Fechas por mes</h2>\n<div class="filtros" role="group" aria-label="Filtrar por régimen">')
    p.append('<button class="boton boton--chico" type="button" data-filtro="todos" aria-pressed="true">Todos</button>')
    for r in cal["regimenes"]:
        p.append(f'<button class="boton boton--chico" type="button" data-filtro="{r["id"]}" aria-pressed="false" title="{E(r["nombre"])}">{E(CORTOS[r["id"]])}</button>')
    p.append("</div>")
    for mes in range(1, 13):
        del_mes = [r for r in regs if int(r["fecha"][5:7]) == mes]
        p.append(f'<section class="mes" aria-labelledby="m{mes}"><h2 id="m{mes}">{MESES[mes - 1]}</h2>')
        por_fecha: dict[str, list] = {}
        for r in del_mes:
            por_fecha.setdefault(r["fecha"], []).append(r)
        for fecha, rs in por_fecha.items():
            d = dt.date.fromisoformat(fecha)
            todos = sorted({x for r in rs for x in r["regimenes"]})
            p.append(f'<div class="fecha" data-regimenes="{" ".join(todos)}"><div class="dia"><b>{d.day}</b>'
                     f'<span>{rs[0]["dia_de_la_semana"]}</span></div><div>')
            for r in rs:
                fund = ", ".join(f'<a href="{E(x["url"])}">{E(x["referencia"])}</a>' for x in r["fundamento"])
                etq = "".join(f'<span class="etiqueta" title="{E(nombres[x])}">{E(CORTOS[x])}</span>' for x in r["regimenes"])
                if r["corrida"]:
                    etq += (f'<span class="etiqueta etiqueta--corrida">corrida del {int(r["fecha_de_ley"][8:])} '
                            f'({E(dia_semana(r["fecha_de_ley"]))})</span>')
                if r["sujeta_a"]:
                    etq += '<span class="etiqueta etiqueta--sujeta">sujeta a la regla 2.1.6 de 2027</span>'
                per = f" — {r['periodo']}" if r["frecuencia"] == "mensual" else ""
                p.append(f'<div class="item" data-regimenes="{" ".join(r["regimenes"])}"><p class="oblig"><strong>{E(r["obligacion"])}</strong>{E(per)}</p>'
                         f'<div class="etiquetas">{etq}</div><p class="nota">{E(r["plazo_en_ley"])} Fundamento: {fund}.</p></div>')
            p.append("</div></div>")
        p.append("</section>")
    p.append(f"""<section aria-labelledby="h-rel"><h2 id="h-rel">En cumplida.com</h2>{relacionadas()}</section>
<p class="meta" style="margin-top:22px">Licencia CC BY 4.0. Material de consulta; no constituye asesoría fiscal. Si encuentra un
error, <a href="{REPO}/issues/new/choose">avísenos</a>.</p>
</main>""")
    p.append(pie(SCRIPT_FILTRO))
    return "\n".join(p)


SCRIPT_FILTRO = """<script>
var botones = document.querySelectorAll('[data-filtro]');
botones.forEach(function (b) {
  b.addEventListener('click', function () {
    var f = b.getAttribute('data-filtro');
    botones.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
    document.querySelectorAll('.item').forEach(function (i) {
      i.classList.toggle('oculto', f !== 'todos' && i.getAttribute('data-regimenes').split(' ').indexOf(f) < 0);
    });
    document.querySelectorAll('.fecha').forEach(function (d) {
      d.classList.toggle('oculto', d.querySelectorAll('.item:not(.oculto)').length === 0);
    });
    document.querySelectorAll('.mes').forEach(function (m) {
      m.classList.toggle('oculto', m.querySelectorAll('.fecha:not(.oculto)').length === 0);
    });
  });
});
</script>"""


CORTOS = {"personas-morales": "Personas morales", "personas-fisicas": "Personas físicas", "resico": "RESICO",
          "patrones": "Patrones"}


def dia_semana(iso: str) -> str:
    return ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"][dt.date.fromisoformat(iso).weekday()]


# --------------------------------------------------------------------------- imágenes y PDF

def fuente_local() -> str:
    for c in [RAIZ.parent / "marca" / "fuente" / "Geist-Variable.woff2"]:
        if c.exists():
            return f"@font-face {{ font-family: Geist; src: url('{c.as_uri()}') format('woff2'); font-weight: 100 900; }}"
    return "@import url('https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600&display=swap');"


def tarjeta_html(t: dict) -> str:
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><style>
{fuente_local()}
* {{ box-sizing: border-box; }}
body {{ margin: 0; width: 1080px; background: #f8f7f4; font-family: Geist, system-ui, sans-serif; color: #141416;
  font-variant-numeric: tabular-nums; }}
.t {{ margin: 0; padding: 56px 60px 40px; min-height: 100vh; display: flex; flex-direction: column; }}
.marca {{ font-size: 22px; font-weight: 600; color: #1a2b4a; letter-spacing: .02em; text-transform: uppercase; margin: 0 0 14px; }}
h1 {{ font-size: 44px; line-height: 1.1; margin: 0 0 30px; color: #1a2b4a; font-weight: 600; letter-spacing: -.015em; }}
table {{ width: 100%; border-collapse: collapse; font-size: {28 if len(t['filas']) <= 13 else 22}px; background: #fff; border-radius: 14px; overflow: hidden; }}
th {{ background: #1a2b4a; color: #fff; font-size: 20px; font-weight: 500; text-align: right; padding: 16px 18px; vertical-align: bottom; }}
td {{ text-align: right; padding: {13 if len(t['filas']) <= 13 else 9}px 18px; border-bottom: 1px solid #e7e5e0; }}
th.texto, td.texto {{ text-align: left; }}
td.texto {{ font-size: .78em; }}
tr:nth-child(even) td {{ background: #f8f7f4; }}
.pie {{ display: flex; justify-content: space-between; align-items: flex-end; gap: 30px; margin-top: auto; padding-top: 26px; font-size: 20px; color: #67645c; }}
.pie b {{ color: #1a2b4a; font-size: 26px; font-weight: 600; white-space: nowrap; }}
</style></head><body><div class="t" id="tarjeta">
<p class="marca">Tablas fiscales de México</p>
<h1>{E(t['titulo'])}</h1>
{tabla_html(t, con_id=False)}
<div class="pie"><span>Fuente: {E(t['pie'])}. Consultado el 1 de diciembre de 2026.</span><b>cumplida.com</b></div>
</div></body></html>"""


def tarjeta_calendario(cal: dict) -> str:
    filas = []
    vistos = set()
    for r in cal["registros"]:
        if r["frecuencia"] == "mensual":
            if r["fecha"] in vistos:
                continue
            vistos.add(r["fecha"])
            texto = f"Declaraciones mensuales de {r['periodo']} (ISR, IVA, retenciones, DIOT)"
        else:
            texto = r["obligacion"]
        d = dt.date.fromisoformat(r["fecha"])
        filas.append(f"<tr><td class='f'>{d.day} {MESES[d.month - 1][:3]}</td><td class='d'>{r['dia_de_la_semana'][:3]}</td>"
                     f"<td class='o'>{E(texto)}</td></tr>")
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><style>
{fuente_local()}
body {{ margin: 0; width: 1080px; background: #f8f7f4; font-family: Geist, system-ui, sans-serif; color: #141416; }}
.t {{ padding: 50px 56px 36px; min-height: 100vh; box-sizing: border-box; display: flex; flex-direction: column; }}
.marca {{ font-size: 20px; font-weight: 600; color: #1a2b4a; letter-spacing: .02em; text-transform: uppercase; margin: 0 0 10px; }}
h1 {{ font-size: 46px; margin: 0 0 22px; color: #1a2b4a; font-weight: 600; }}
table {{ width: 100%; border-collapse: collapse; font-size: 19px; background: #fff; border-radius: 14px; overflow: hidden; }}
td {{ padding: 7px 14px; border-bottom: 1px solid #e7e5e0; vertical-align: top; }}
td.f {{ font-weight: 600; color: #1a2b4a; white-space: nowrap; width: 90px; }}
td.d {{ color: #67645c; width: 50px; }}
.pie {{ display: flex; justify-content: space-between; gap: 30px; margin-top: auto; padding-top: 20px; font-size: 17px; color: #67645c; }}
.pie b {{ color: #1a2b4a; font-size: 26px; white-space: nowrap; }}
</style></head><body><div class="t" id="tarjeta"><p class="marca">Calendario fiscal</p><h1>Fechas fiscales 2027</h1>
<table>{''.join(filas)}</table>
<div class="pie"><span>Fechas de ley corridas al día hábil (CFF 12). Sujetas a la regla 2.1.6 de la RMF para 2027, por publicarse.
DIOT: día 17 de ley (LIVA 32-VIII). PTU: días naturales (LFT 122).</span><b>cumplida.com</b></div></div></body></html>"""


def pdf_html(cal: dict) -> str:
    import calendar as _cal
    nombres = {r["id"]: r["nombre"] for r in cal["regimenes"]}
    paginas = []
    for mes in range(1, 13):
        del_mes = [r for r in cal["registros"] if int(r["fecha"][5:7]) == mes]
        dias_con = {int(r["fecha"][8:]) for r in del_mes}
        semanas = _cal.Calendar(firstweekday=0).monthdayscalendar(2027, mes)
        grid = "".join("<tr>" + "".join(
            f"<td class='{'v' if d in dias_con else ''}{' fs' if i >= 5 else ''}'>{d or ''}</td>" for i, d in enumerate(s)) + "</tr>"
            for s in semanas)
        lista = []
        for r in del_mes:
            d = dt.date.fromisoformat(r["fecha"])
            reg = ", ".join(nombres[x].split(" (")[0] for x in r["regimenes"])
            extra = f" Fecha de ley: {int(r['fecha_de_ley'][8:])}, corrida." if r["corrida"] else ""
            if r["computo"].startswith("dias_naturales"):
                extra = " Días naturales (LFT 122); no se corre."
            per = f" — {r['periodo']}" if r["frecuencia"] == "mensual" else ""
            lista.append(f"<tr><td class='f'>{d.day}<br><span>{r['dia_de_la_semana'][:3]}</span></td><td><b>{E(r['obligacion'])}"
                         f"{E(per)}</b><br><span>{E(reg)}. {E('; '.join(x['referencia'] for x in r['fundamento']))}.{E(extra)}</span></td></tr>")
        paginas.append(f"""<section class="pag"><header><span>Calendario fiscal 2027</span><span>cumplida.com</span></header>
<h1>{MESES[mes - 1].capitalize()} de 2027</h1>
<table class="grid"><thead><tr><th>lun</th><th>mar</th><th>mié</th><th>jue</th><th>vie</th><th>sáb</th><th>dom</th></tr></thead><tbody>{grid}</tbody></table>
<table class="lista">{''.join(lista)}</table>
<footer>Fechas de ley corridas al siguiente día hábil (CFF, artículo 12). Todas las del SAT quedan sujetas a la regla 2.1.6 de la
RMF para 2027 (días inhábiles), que no se ha publicado; la DIOT, además, a la regla 4.5.1. Fuentes consultadas el 1 de diciembre de
2026. Datos abiertos: github.com/Cumplida/datos-fiscales-mx · Material de consulta; no constituye asesoría fiscal.</footer></section>""")
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Calendario fiscal 2027 · Cumplida</title><style>
{fuente_local()}
@page {{ size: letter; margin: 14mm 14mm 12mm; }}
body {{ margin: 0; font-family: Geist, system-ui, sans-serif; color: #141416; font-size: 10.5pt; }}
.pag {{ page-break-after: always; display: flex; flex-direction: column; height: 252mm; }}
.pag:last-child {{ page-break-after: auto; }}
header {{ display: flex; justify-content: space-between; font-size: 9pt; color: #67645c; border-bottom: 1.5pt solid #1a2b4a; padding-bottom: 4pt; }}
header span:last-child {{ color: #1a2b4a; font-weight: 600; }}
h1 {{ font-size: 26pt; color: #1a2b4a; margin: 10pt 0 8pt; font-weight: 600; }}
.grid {{ width: 100%; border-collapse: collapse; margin-bottom: 12pt; }}
.grid th {{ font-size: 8.5pt; color: #67645c; font-weight: 500; padding: 3pt; }}
.grid td {{ text-align: center; height: 24pt; border: 0.6pt solid #dedbd3; font-size: 11pt; }}
.grid td.fs {{ color: #9a968c; background: #f8f7f4; }}
.grid td.v {{ background: #1a2b4a; color: #fff; font-weight: 600; }}
.lista {{ width: 100%; border-collapse: collapse; }}
.lista td {{ border-bottom: 0.6pt solid #dedbd3; padding: 5pt 4pt; vertical-align: top; font-size: 9.5pt; }}
.lista td span {{ color: #67645c; font-size: 8.5pt; }}
.lista td.f {{ width: 30pt; text-align: center; font-size: 15pt; font-weight: 600; color: #1a2b4a; line-height: 1; }}
footer {{ margin-top: auto; font-size: 7.5pt; color: #67645c; border-top: 0.6pt solid #dedbd3; padding-top: 5pt; }}
</style></head><body>{''.join(paginas)}</body></html>"""


def chrome() -> str | None:
    if os.environ.get("CHROME"):
        return os.environ["CHROME"]
    c = sorted(glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell")))
    return c[-1] if c else shutil.which("chromium") or shutil.which("google-chrome")


def dibujar(html_texto: str, salida: pathlib.Path, alto: int | None = None, pdf: bool = False) -> None:
    exe = chrome()
    with tempfile.TemporaryDirectory() as tmp:
        fuente = pathlib.Path(tmp) / "x.html"
        fuente.write_text(html_texto, encoding="utf-8")
        args = [exe, "--headless", "--disable-gpu", "--no-sandbox", "--hide-scrollbars", "--disable-extensions",
                f"--user-data-dir={tmp}/perfil", "--virtual-time-budget=4000", "--force-device-scale-factor=1"]
        if pdf:
            args += [f"--print-to-pdf={salida}", "--no-pdf-header-footer", "--print-to-pdf-no-header"]
        else:
            args += [f"--window-size=1080,{alto}", f"--screenshot={salida}", "--default-background-color=f8f7f4ff"]
        subprocess.run(args + [fuente.as_uri()], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)


def alto_de(t: dict) -> int:
    filas = len(t["filas"])
    por = 58 if filas <= 13 else 46
    extra = 60 if len(t["titulo"]) > 40 else 0
    texto_largo = 40 if any(i not in t["numericas"] for i in range(len(t["encabezados"]))) else 0
    return 330 + extra + filas * (por + texto_largo // 2) + 70


def main() -> None:
    sin_imagenes = "--sin-imagenes" in sys.argv
    ts = tablas()
    cal = cargar("calendario/calendario-fiscal-2027.json")
    pendientes = []
    for archivo in ["datos/tarifas-isr.json", "datos/uma.json", "datos/salarios-minimos.json", "datos/subsidio-para-el-empleo.json"]:
        pendientes += cargar(archivo).get("por_publicarse", [])
    (DOCS / "descargas").mkdir(parents=True, exist_ok=True)
    (DOCS / "img").mkdir(exist_ok=True)
    (DOCS / "sitio.css").write_text(CSS, encoding="utf-8")
    (DOCS / "index.html").write_text(pagina_tablas(ts, pendientes), encoding="utf-8")
    (DOCS / "calendario.html").write_text(pagina_calendario(cal), encoding="utf-8")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")
    for f in sorted((RAIZ / "datos").glob("*.*")):
        shutil.copyfile(f, DOCS / "descargas" / f.name)
    for f in sorted((RAIZ / "calendario").glob("*.*")):
        shutil.copyfile(f, DOCS / "descargas" / f.name)
    marca = RAIZ.parent / "dias-habiles-fiscales" / "docs" / "marca"
    if marca.exists():
        (DOCS / "marca").mkdir(exist_ok=True)
        for n in ["cumplida.css", "favicon.svg", "icono-32.png", "icono-180.png"]:
            shutil.copyfile(marca / n, DOCS / "marca" / n)
    social = RAIZ.parent / "marca" / "vista-social" / "datos-fiscales-mx.png"
    if social.exists():
        shutil.copyfile(social, DOCS / "marca" / "vista-social.png")
    print(f"páginas: index.html ({len(ts)} tablas), calendario.html ({len(cal['registros'])} fechas)")
    if sin_imagenes:
        return
    for t in ts:
        dibujar(tarjeta_html(t), DOCS / "img" / f"{t['id']}.png", alto_de(t))
    dibujar(tarjeta_calendario(cal), DOCS / "img" / "calendario-2027.png", 1350)
    dibujar(pdf_html(cal), DOCS / "descargas" / "calendario-fiscal-2027.pdf", pdf=True)
    print(f"imágenes: {len(ts) + 1} PNG; PDF del calendario")


if __name__ == "__main__":
    main()
