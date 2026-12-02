#!/usr/bin/env python3
"""Arma los conjuntos de tarifas e indicadores de 2026 y 2027 (JSON y CSV) desde sus fuentes oficiales.

Uso:  python3 herramientas/actualizar_datos.py            # lee el DOF (Anexo 8 y tipo de cambio) y escribe datos/
      python3 herramientas/actualizar_datos.py --sin-red   # reescribe sólo lo que no se descarga

Qué se descarga y qué no:
- Las tarifas del ISR (Anexo 8 de la RMF para 2026) y el tipo de cambio se leen del DOF cada vez que se corre.
- Los demás valores (UMA, salarios mínimos, subsidio para el empleo, RESICO 2027, cuotas del IMSS) son pocos y van
  escritos abajo, cada uno con su fuente, su liga oficial y la disposición leída en la Biblioteca fiscal de Cumplida.
  Al actualizar, se cambian aquí y se vuelve a correr; las pruebas (pruebas/) revisan su forma y sus cuentas.

Sin dependencias fuera de la biblioteca estándar de Python.
"""
from __future__ import annotations

import csv
import datetime as dt
import html
import json
import pathlib
import re
import sys
import urllib.request

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DATOS = RAIZ / "datos"
CONSULTA = "2026-12-01"
LICENCIA = "CC BY 4.0 — cite «Cumplida, datos-fiscales-mx» y la fuente oficial"
UA = {"User-Agent": "Mozilla/5.0 (datos-fiscales-mx)"}

ANEXO8_URL = "https://dof.gob.mx/nota_detalle.php?codigo=5777219&fecha=28/12/2025"
ANEXO8_FUENTE = "Anexo 8 de la Resolución Miscelánea Fiscal para 2026 (DOF del 28 de diciembre de 2025)"
ANEXO8_FECHA = "2025-12-28"
LISR2027_URL = "https://dof.gob.mx/nota_detalle.php?codigo=5803758&fecha=13/11/2026"
LISR2027_FUENTE = ("Decreto por el que se reforman, adicionan y derogan diversas disposiciones de la Ley del Impuesto "
                   "sobre la Renta (DOF del 13 de noviembre de 2026)")
LISR2021_URL = "https://www.dof.gob.mx/nota_detalle.php?codigo=5635286&fecha=12/11/2021"


# --------------------------------------------------------------------------- utilidades

def bajar(url: str) -> str:
    req = urllib.request.Request(url, headers=UA)
    return urllib.request.urlopen(req, timeout=180).read().decode("utf-8", errors="replace")


def limpio(s: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def num(s: str) -> str:
    """'1,011.68' -> '1011.68'; '0' -> '0.00'."""
    s = s.replace(",", "").replace("$", "").strip()
    return f"{float(s):.2f}"


def escribir(nombre: str, doc: dict, columnas: list[str]) -> None:
    (DATOS / f"{nombre}.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with open(DATOS / f"{nombre}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(columnas + ["fecha_de_consulta"])
        for r in doc["registros"]:
            w.writerow([("" if r.get(c) is None else r.get(c)) for c in columnas] + [doc["fecha_de_consulta"]])
    print(f"  {nombre}: {len(doc['registros'])} registros")


# --------------------------------------------------------------------------- ISR (Anexo 8)

# Orden de las tablas dentro del Anexo 8 de 2026 y el texto con que el DOF abre cada una (se verifica al leer).
TABLAS_ANEXO8 = [
    (2, 2026, "diaria", "Tarifa aplicable en función de la cantidad de trabajo realizado y no de días laborados"),
    (3, 2026, "semanal", "periodo de 7 días"),
    (4, 2026, "decenal", "periodo de 10 días"),
    (5, 2026, "quincenal", "periodo de 15 días"),
    (6, 2026, "mensual", "Tarifa aplicable durante 2026 para el cálculo de los pagos provisionales mensuales"),
    (30, 2025, "anual", "ejercicio de 2025"),
    (31, 2026, "anual", "ejercicio de 2026"),
]
RUBROS = {
    "diaria": "B.I del Anexo 8: tarifa en función del trabajo realizado, calculada en días (LISR 96; RLISR 175)",
    "semanal": "B.II del Anexo 8: pagos que correspondan a un periodo de 7 días (LISR 96; RLISR 175)",
    "decenal": "B.III del Anexo 8: pagos que correspondan a un periodo de 10 días (LISR 96; RLISR 175)",
    "quincenal": "B.IV del Anexo 8: pagos que correspondan a un periodo de 15 días (LISR 96; RLISR 175)",
    "mensual": "B.V del Anexo 8: retenciones mensuales de sueldos y salarios (LISR 96; RLISR 175)",
    "anual": "Tarifa del impuesto del ejercicio (LISR 97 y 152)",
}


def tablas_del_anexo8(texto: str) -> list[dict]:
    ini = re.search(r"NEXO\s*(<[^>]+>\s*)*8\s*(<[^>]+>\s*)*DE LA RESOLUCI", texto)
    fin = re.search(r"NEXO\s*(<[^>]+>\s*)*15\b", texto[ini.start():])
    seg = texto[ini.start(): ini.start() + fin.start()]
    tablas, pos = [], 0
    for m in re.finditer(r"<table.*?</table>", seg, re.S):
        antes = limpio(seg[pos:m.start()])[-500:]
        filas = []
        for tr in re.findall(r"<tr.*?</tr>", m.group(0), re.S):
            celdas = [limpio(c) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)]
            if any(celdas):
                filas.append(celdas)
        tablas.append({"antes": antes, "filas": filas})
        pos = m.end()
    return tablas


def tarifas_isr() -> None:
    tablas = tablas_del_anexo8(bajar(ANEXO8_URL))
    registros = []
    for idx, ejercicio, tarifa, señal in TABLAS_ANEXO8:
        t = tablas[idx]
        if señal not in t["antes"]:
            raise SystemExit(f"Anexo 8: la tabla {idx} no abre con «{señal}»; revise el orden de las tablas")
        filas = [f for f in t["filas"] if re.match(r"^[\d,]+\.\d+$", f[0])]
        for n, f in enumerate(filas, 1):
            registros.append({
                "ejercicio": ejercicio, "tarifa": tarifa, "renglon": n,
                "limite_inferior_mxn": num(f[0]),
                "limite_superior_mxn": None if "adelante" in f[1].lower() else num(f[1]),
                "cuota_fija_mxn": num(f[2]), "tasa_excedente_pct": f"{float(f[3]):.2f}",
                "rubro": RUBROS[tarifa], "fuente": ANEXO8_FUENTE, "url": ANEXO8_URL,
                "fecha_de_publicacion": ANEXO8_FECHA,
            })
    doc = {
        "titulo": "Tarifas del ISR de personas físicas: diaria, semanal, decenal, quincenal, mensual y anual",
        "descripcion": ("Tarifas que el SAT da a conocer en el Anexo 8 de la Resolución Miscelánea Fiscal para 2026 para "
                        "retenciones, pagos provisionales y el cálculo anual del ISR (artículos 96 y 152 de la LISR). "
                        "Incluye la tarifa anual del ejercicio 2025 (para la declaración anual que se presenta en 2026) y "
                        "la del ejercicio 2026. Cada renglón: límite inferior, límite superior (vacío = en adelante), "
                        "cuota fija y por ciento sobre el excedente del límite inferior."),
        "fundamento": ("LISR, artículos 96 y 152 (último párrafo: actualización de las tarifas cuando la inflación "
                       "acumulada excede 10 %); RMF para 2026, reglas 1.4. y 3.12.2., y Anexo 8"),
        "fecha_de_consulta": CONSULTA, "licencia": LICENCIA,
        "por_publicarse": [{
            "que": "Tarifas del Anexo 8 de la RMF para 2027",
            "donde": "Diario Oficial de la Federación, con la Resolución Miscelánea Fiscal para 2027 y sus anexos",
            "cuando": ("Sin fecha en ley; el Anexo 8 de 2026 se publicó el 28 de diciembre de 2025. Mientras no se "
                       "publique, no se presume que la tarifa de 2027 sea igual ni distinta a la de 2026."),
        }],
        "registros": registros,
    }
    escribir("tarifas-isr", doc, ["ejercicio", "tarifa", "renglon", "limite_inferior_mxn", "limite_superior_mxn",
                                  "cuota_fija_mxn", "tasa_excedente_pct", "rubro", "fuente", "url",
                                  "fecha_de_publicacion"])


# --------------------------------------------------------------------------- RESICO de personas físicas

RESICO_2027_MENSUAL = [("25000.00", "1.00"), ("50000.00", "1.10"), ("83333.33", "1.50"), ("208333.33", "2.00"),
                       ("5000000.00", "2.50")]
RESICO_ANUAL = {
    2026: ([("300000.00", "1.00"), ("600000.00", "1.10"), ("1000000.00", "1.50"), ("2500000.00", "2.00"),
            ("3500000.00", "2.50")],
           "Ley del Impuesto sobre la Renta, artículo 113-F (Decreto publicado en el DOF el 12 de noviembre de 2021)",
           LISR2021_URL, "2021-11-12"),
    2027: ([("300000.00", "1.00"), ("600000.00", "1.10"), ("1000000.00", "1.50"), ("2500000.00", "2.00"),
            ("5000000.00", "2.50")],
           "Ley del Impuesto sobre la Renta, artículo 113-F, TABLA ANUAL, reformada por el " + LISR2027_FUENTE,
           LISR2027_URL, "2026-11-13"),
}


def resico() -> None:
    p = DATOS / "tarifa-resico-personas-fisicas.json"
    doc = json.loads(p.read_text(encoding="utf-8"))
    doc["registros"] = [r for r in doc["registros"] if r["ejercicio"] != 2027]
    for hasta, tasa in RESICO_2027_MENSUAL:
        doc["registros"].append({
            "ejercicio": 2027, "ingresos_mensuales_hasta_mxn": hasta, "tasa_pct": tasa,
            "fuente": "Ley del Impuesto sobre la Renta, artículo 113-E, TABLA MENSUAL, reformada por el " + LISR2027_FUENTE,
            "url": LISR2027_URL, "fecha_de_publicacion": "2026-11-13"})
    doc["descripcion"] = ("Tasa aplicable a los ingresos mensuales efectivamente cobrados, sin IVA, según el artículo "
                          "113-E de la LISR: de 2022 a 2026, en su texto publicado el 12 de noviembre de 2021; para 2027, "
                          "con la TABLA MENSUAL reformada por el decreto publicado en el DOF el 13 de noviembre de 2026 "
                          "(el último renglón y el tope del régimen pasan de 3,500,000.00 a 5,000,000.00 pesos). Cada "
                          "renglón aplica a los ingresos del mes hasta el monto indicado.")
    doc["fecha_de_consulta"] = CONSULTA
    escribir("tarifa-resico-personas-fisicas", doc, ["ejercicio", "ingresos_mensuales_hasta_mxn", "tasa_pct", "fuente",
                                                    "url", "fecha_de_publicacion"])
    registros = []
    for ejercicio, (tabla, fuente, url, fecha) in RESICO_ANUAL.items():
        for hasta, tasa in tabla:
            registros.append({"ejercicio": ejercicio, "ingresos_anuales_hasta_mxn": hasta, "tasa_pct": tasa,
                              "fuente": fuente, "url": url, "fecha_de_publicacion": fecha})
    escribir("tarifa-resico-personas-fisicas-anual", {
        "titulo": "Tabla anual del Régimen Simplificado de Confianza (RESICO) de personas físicas",
        "descripcion": ("Tasa aplicable al total de los ingresos del ejercicio amparados por CFDI efectivamente "
                        "cobrados, sin IVA y sin deducción alguna, para la declaración anual (artículo 113-F de la LISR). "
                        "La de 2027 es la TABLA ANUAL reformada por el decreto del DOF del 13 de noviembre de 2026."),
        "fundamento": "LISR, artículo 113-F (declaración anual en el mes de abril del año siguiente)",
        "fecha_de_consulta": CONSULTA, "licencia": LICENCIA, "registros": registros,
    }, ["ejercicio", "ingresos_anuales_hasta_mxn", "tasa_pct", "fuente", "url", "fecha_de_publicacion"])


# --------------------------------------------------------------------------- UMA

UMA = [
    {"anio": 2025, "vigente_desde": "2025-02-01", "vigente_hasta": "2026-01-31", "diario_mxn": "113.14",
     "mensual_mxn": "3439.46", "anual_mxn": "41273.52", "codigo_dof": "5746930",
     "url": "https://dof.gob.mx/nota_detalle.php?codigo=5746930&fecha=10/01/2025", "fecha_de_publicacion": "2025-01-10"},
    {"anio": 2026, "vigente_desde": "2026-02-01", "vigente_hasta": "2027-01-31", "diario_mxn": "117.31",
     "mensual_mxn": "3566.22", "anual_mxn": "42794.64", "codigo_dof": "5778072",
     "url": "https://dof.gob.mx/nota_detalle.php?codigo=5778072&fecha=09/01/2026", "fecha_de_publicacion": "2026-01-09"},
]


def uma() -> None:
    for r in UMA:
        r["fuente"] = "INEGI, Unidad de Medida y Actualización, publicada en el Diario Oficial de la Federación"
    escribir("uma", {
        "titulo": "Unidad de Medida y Actualización (UMA)",
        "descripcion": ("Valor diario, mensual y anual de la UMA que publica el INEGI en el DOF. El valor de un año "
                        "rige del 1 de febrero de ese año al 31 de enero del siguiente; en enero sigue el del año "
                        "anterior. Mensual = diario × 30.4; anual = mensual × 12."),
        "fundamento": ("Constitución, artículo 26, apartado B, último párrafo; Ley para Determinar el Valor de la UMA, "
                       "artículos 4 y 5"),
        "fecha_de_consulta": CONSULTA, "licencia": LICENCIA,
        "por_publicarse": [{
            "que": "UMA 2027 (rige desde el 1 de febrero de 2027)",
            "donde": "Diario Oficial de la Federación, publicación del INEGI",
            "cuando": ("Dentro de los primeros diez días de enero de 2027 (Ley para Determinar el Valor de la UMA, "
                       "artículo 5). Hasta el 31 de enero de 2027 rige la UMA 2026."),
        }],
        "registros": UMA,
    }, ["anio", "vigente_desde", "vigente_hasta", "diario_mxn", "mensual_mxn", "anual_mxn", "codigo_dof", "fuente",
        "url", "fecha_de_publicacion"])


# --------------------------------------------------------------------------- salarios mínimos

def salarios_minimos() -> None:
    base = {"anio": 2026, "vigente_desde": "2026-01-01", "codigo_dof": "5775534",
            "fuente": ("Resolución del H. Consejo de Representantes de la Comisión Nacional de los Salarios Mínimos que "
                       "fija los salarios mínimos generales y profesionales que habrán de regir a partir del 1 de enero "
                       "de 2026, rubro Tercero"),
            "url": "https://dof.gob.mx/nota_to_doc.php?codnota=5775534", "fecha_de_publicacion": "2025-12-09"}
    registros = [
        dict(base, zona="Zona del Salario Mínimo General (ZSMG)", diario_mxn="315.04", incremento_pct="13.0"),
        dict(base, zona="Zona Libre de la Frontera Norte (ZLFN)", diario_mxn="440.87", incremento_pct="5.0"),
    ]
    escribir("salarios-minimos", {
        "titulo": "Salarios mínimos generales",
        "descripcion": ("Salario mínimo general diario por zona que fija la CONASAMI y publica en el DOF. En la ZSMG, "
                        "el incremento de 2026 se compone de 17.01 pesos de monto independiente de recuperación (MIR) "
                        "más 6.5 % por fijación; en la ZLFN no se aplica el MIR."),
        "fundamento": "Ley Federal del Trabajo, artículo 94 (los fija la Comisión Nacional de los Salarios Mínimos)",
        "fecha_de_consulta": CONSULTA, "licencia": LICENCIA,
        "por_publicarse": [{
            "que": "Salarios mínimos de 2027",
            "donde": "Diario Oficial de la Federación, resolución del Consejo de Representantes de la CONASAMI",
            "cuando": ("Al 1 de diciembre de 2026 no se ha publicado en el DOF. La de 2026 se publicó el 9 de diciembre "
                       "de 2025."),
        }],
        "registros": registros,
    }, ["anio", "zona", "diario_mxn", "incremento_pct", "vigente_desde", "codigo_dof", "fuente", "url",
        "fecha_de_publicacion"])


# --------------------------------------------------------------------------- subsidio para el empleo

def subsidio() -> None:
    url = "https://dof.gob.mx/nota_to_doc.php?codnota=5777649"
    fuente = ("Decreto por el que se modifica el diverso que otorga el subsidio para el empleo (DOF del 31 de "
              "diciembre de 2025), artículo Segundo")
    registros = []
    for desde, hasta, pct, uma_m, uma_anio, extra in [
        ("2026-01-01", "2026-01-31", "15.59", "3439.46", 2025, " y transitorio Segundo (enero de 2026)"),
        ("2026-02-01", "2026-12-31", "15.02", "3566.22", 2026, ""),
    ]:
        mensual = round(float(uma_m) * float(pct) / 100 + 1e-9, 2)
        registros.append({
            "vigente_desde": desde, "vigente_hasta": hasta, "porcentaje_de_la_uma_mensual": pct,
            "uma_mensual_mxn": uma_m, "uma_del_anio": uma_anio, "subsidio_mensual_mxn": f"{mensual:.2f}",
            "subsidio_diario_mxn": f"{mensual / 30.4:.2f}", "ingreso_mensual_maximo_mxn": "11492.66",
            "fuente": fuente + extra, "url": url, "fecha_de_publicacion": "2025-12-31"})
    escribir("subsidio-para-el-empleo", {
        "titulo": "Subsidio para el empleo",
        "descripcion": ("Monto mensual del subsidio para el empleo: el valor mensual de la UMA por el porcentaje que fija "
                        "el decreto, para quien en el mes perciba ingresos que sirvan de base para el ISR de no más de "
                        "11,492.66 pesos. En enero de 2026 rige la UMA 2025 (la de 2026 entra el 1 de febrero) y el "
                        "porcentaje es 15.59 %. El monto mensual y el diario (mensual / 30.4) son cuentas de Cumplida "
                        "sobre los valores del DOF; el decreto da el método."),
        "fundamento": ("Decreto que otorga el subsidio para el empleo, artículo Segundo y transitorio Segundo, en su "
                       "texto vigente desde el 1 de enero de 2026 (DOF del 31 de diciembre de 2025)"),
        "fecha_de_consulta": CONSULTA, "licencia": LICENCIA,
        "por_publicarse": [{
            "que": "Subsidio para el empleo de 2027 (porcentaje y tope de ingresos)",
            "donde": "Diario Oficial de la Federación, decreto del Ejecutivo Federal",
            "cuando": ("Al 1 de diciembre de 2026 no se ha publicado; el de 2026 se publicó el 31 de diciembre de "
                       "2025. El monto también depende de la UMA 2027 (enero de 2027)."),
        }],
        "registros": registros,
    }, ["vigente_desde", "vigente_hasta", "porcentaje_de_la_uma_mensual", "uma_mensual_mxn", "uma_del_anio",
        "subsidio_mensual_mxn", "subsidio_diario_mxn", "ingreso_mensual_maximo_mxn", "fuente", "url",
        "fecha_de_publicacion"])


# --------------------------------------------------------------------------- cuotas del IMSS e INFONAVIT

LSS_DIP = "https://www.diputados.gob.mx/LeyesBiblio/pdf/LSS.pdf"
LSS_2020 = "https://dof.gob.mx/nota_to_doc.php?codnota=5607729"
CYV_PATRONAL = [  # rango del salario base de cotización, 2026, 2027 (transitorio Segundo del decreto de 2020)
    ("1.00 SM", "3.150", "3.150"), ("1.01 SM a 1.50 UMA", "3.676", "3.807"), ("1.51 a 2.00 UMA", "4.851", "5.276"),
    ("2.01 a 2.50 UMA", "5.556", "6.157"), ("2.51 a 3.00 UMA", "6.026", "6.745"), ("3.01 a 3.50 UMA", "6.361", "7.164"),
    ("3.51 a 4.00 UMA", "6.613", "7.479"), ("4.01 UMA en adelante", "7.513", "8.603"),
]


def cuotas_imss() -> None:
    fijos = [
        ("Enfermedades y maternidad", "Prestaciones en especie: cuota fija por cada asegurado", "UMA diaria por día",
         "20.40", "0.00",
         "LSS 106, fracción I, y artículo Décimo Noveno transitorio (DOF 21-12-1995): 13.9 % más 0.65 puntos cada 1 de "
         "julio de 1998 a 2007; la referencia al salario mínimo se entiende hecha a la UMA (decreto de desindexación, "
         "DOF 27-01-2016, transitorio Tercero)", LSS_DIP),
        ("Enfermedades y maternidad", "Prestaciones en especie: excedente de tres UMA", "SBC menos 3 UMA", "1.10", "0.40",
         "LSS 106, fracción II, y artículo Décimo Noveno transitorio (DOF 21-12-1995): 6 % y 2 % menos 0.49 y 0.16 "
         "puntos cada 1 de julio de 1998 a 2007", LSS_DIP),
        ("Enfermedades y maternidad", "Prestaciones en dinero", "SBC", "0.70", "0.25",
         "LSS 107: cuota de 1 %; 70 % al patrón, 25 % al trabajador y 5 % al Gobierno Federal", LSS_DIP),
        ("Enfermedades y maternidad", "Gastos médicos de pensionados y sus beneficiarios", "SBC", "1.05", "0.375",
         "LSS 25, segundo párrafo", LSS_DIP),
        ("Invalidez y vida", "Cuota", "SBC", "1.75", "0.625", "LSS 147", LSS_DIP),
        ("Guarderías y prestaciones sociales", "Prima", "SBC", "1.00", "0.00", "LSS 211", LSS_DIP),
        ("Retiro", "Cuota", "SBC", "2.00", "0.00", "LSS 168, fracción I", LSS_2020),
        ("Cesantía en edad avanzada y vejez", "Cuota del trabajador", "SBC", "0.00", "1.125",
         "LSS 168, fracción II, inciso b)", LSS_2020),
        ("Vivienda (INFONAVIT)", "Aportación patronal", "Salario del trabajador", "5.00", "0.00",
         "Ley del INFONAVIT, artículo 29, fracción II",
         "https://www.diputados.gob.mx/LeyesBiblio/pdf/LIFNVT.pdf"),
    ]
    registros = []
    for ejercicio in (2026, 2027):
        for ramo, concepto, base, pat, trab, fund, url in fijos:
            registros.append({"ejercicio": ejercicio, "ramo": ramo, "concepto": concepto, "base": base,
                              "patron_pct": pat, "trabajador_pct": trab, "fundamento": fund, "url": url})
        for rango, p26, p27 in CYV_PATRONAL:
            registros.append({
                "ejercicio": ejercicio, "ramo": "Cesantía en edad avanzada y vejez",
                "concepto": f"Cuota patronal, salario base de cotización de {rango}", "base": "SBC",
                "patron_pct": p26 if ejercicio == 2026 else p27, "trabajador_pct": "0.00",
                "fundamento": ("LSS 168, fracción II, inciso a), y artículo Segundo transitorio del decreto del DOF del "
                               "16 de diciembre de 2020 (tabla gradual 2023-2030, publicada como imagen en el DOF)"),
                "url": LSS_2020})
    escribir("cuotas-imss", {
        "titulo": "Cuotas obrero-patronales del IMSS y aportación al INFONAVIT",
        "descripcion": ("Porcentajes que pagan el patrón y el trabajador por ramo de seguro, sobre el salario base de "
                        "cotización (SBC) salvo donde se indica otra base. La cuota patronal de cesantía en edad "
                        "avanzada y vejez sube cada año de 2023 a 2030 según el rango del SBC. La prima del seguro de "
                        "riesgos de trabajo es propia de cada empresa y se revisa cada año (LSS 74) y no se incluye; al inscribirse, la "
                        "empresa paga la prima media de su clase (LSS 73): I 0.54355 %, II 1.13065 %, III 2.59840 %, "
                        "IV 4.65325 %, V 7.58875 %. Las cuotas se causan por mes y se pagan a más tardar el día 17 del "
                        "mes siguiente (LSS 39)."),
        "fundamento": "Ley del Seguro Social, artículos 25, 39, 73, 74, 106, 107, 147, 168 y 211; Ley del INFONAVIT, artículo 29",
        "fecha_de_consulta": CONSULTA, "licencia": LICENCIA, "registros": registros,
    }, ["ejercicio", "ramo", "concepto", "base", "patron_pct", "trabajador_pct", "fundamento", "url"])


# --------------------------------------------------------------------------- tipo de cambio

def tipo_de_cambio() -> None:
    hoy = dt.date.fromisoformat(CONSULTA)
    url = ("https://dof.gob.mx/indicadores_detalle.php?cod_tipo_indicador=158&dfecha=01%2F01%2F2025&hfecha="
           + hoy.strftime("%d%%2F%m%%2F%Y"))
    t = bajar(url)
    registros = []
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S):
        c = [limpio(x) for x in re.findall(r"<td[^>]*>(.*?)</td>", r, re.S)]
        if len(c) >= 2 and re.fullmatch(r"\d\d-\d\d-\d{4}", c[0]):
            d, m, a = c[0].split("-")
            registros.append({"fecha_dof": f"{a}-{m}-{d}", "pesos_por_dolar": f"{float(c[1]):.4f}",
                              "fuente": "Banco de México, publicado en el DOF", "url": url})
    registros.sort(key=lambda r: r["fecha_dof"])
    if len(registros) < 400:
        raise SystemExit(f"tipo de cambio: sólo {len(registros)} registros; revise la página del DOF")
    escribir("tipo-de-cambio-dof", {
        "titulo": "Tipo de cambio peso-dólar publicado en el DOF",
        "descripcion": ("Tipo de cambio para solventar obligaciones denominadas en dólares de los EUA pagaderas en la "
                        "República Mexicana que el Banco de México determina y publica en el Diario Oficial de la "
                        "Federación; una fila por cada día de publicación, del 2 de enero de 2025 al día de consulta. "
                        "Para determinar contribuciones, cuando no hubo adquisición de la moneda, se usa el publicado "
                        "el día anterior a aquél en que se causen; si ese día no se publicó, el último anterior (CFF, "
                        "artículo 20)."),
        "fundamento": "Código Fiscal de la Federación, artículo 20",
        "fuente": "Banco de México, publicado en el Diario Oficial de la Federación (indicadores del DOF)",
        "url": url, "fecha_de_consulta": CONSULTA, "licencia": LICENCIA, "registros": registros,
    }, ["fecha_dof", "pesos_por_dolar", "fuente", "url"])


def main() -> None:
    sin_red = "--sin-red" in sys.argv
    print("Escribiendo datos/ …")
    resico(); uma(); salarios_minimos(); subsidio(); cuotas_imss()
    if not sin_red:
        tarifas_isr(); tipo_de_cambio()


if __name__ == "__main__":
    main()
