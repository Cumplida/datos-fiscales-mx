#!/usr/bin/env python3
"""Calcula el calendario fiscal 2027 y escribe calendario/calendario-fiscal-2027.{json,csv} y docs/calendario/*.ics.

Uso:  python3 herramientas/calendario.py

Las fechas se corren al siguiente día hábil con la librería abierta dias-habiles-fiscales (CFF, artículo 12), en modo
«declaración»: las vacaciones generales del SAT son hábiles para presentar declaraciones y pagar contribuciones. La
librería se toma de ../dias-habiles-fiscales/python/src si existe (repositorio hermano) o de la instalada con pip:
    pip install "git+https://github.com/Cumplida/dias-habiles-fiscales#subdirectory=python"
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
HERMANO = RAIZ.parent / "dias-habiles-fiscales" / "python" / "src"
if HERMANO.exists():
    sys.path.insert(0, str(HERMANO))
import dias_habiles_fiscales as dhf  # noqa: E402

CONSULTA = "2026-12-01"
ANIO = 2027
LICENCIA = "CC BY 4.0 — cite «Cumplida, datos-fiscales-mx» y la fuente oficial"
SITIO = "https://cumplida.com/plazos/calendario-2027"
PAGINA = "https://cumplida.github.io/datos-fiscales-mx/calendario.html"
B = "https://cumplida.com/biblioteca/ley/"
LFT122 = "https://www.dof.gob.mx/nota_detalle.php?codigo=4847293&fecha=02/07/1976"
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
         "noviembre", "diciembre"]
REGLA_216 = "regla 2.1.6 de la RMF para 2027 (días inhábiles del SAT; por publicarse)"
REGLA_451 = "regla 4.5.1 de la RMF para 2027 (plazo de la DIOT; por publicarse)"

REGIMENES = [
    {"id": "personas-morales", "nombre": "Personas morales del régimen general",
     "descripcion": "Título II de la LISR: pagos provisionales, IVA, anual, informativas y PTU."},
    {"id": "personas-fisicas", "nombre": "Personas físicas con actividad empresarial, profesional o arrendamiento",
     "descripcion": "Título IV, Capítulo II, Sección I, y Capítulo III de la LISR."},
    {"id": "resico", "nombre": "RESICO de personas físicas",
     "descripcion": "Título IV, Capítulo II, Sección IV de la LISR (artículos 113-E a 113-J)."},
    {"id": "patrones", "nombre": "Patrones (retenciones de salarios y PTU)",
     "descripcion": "Quien paga sueldos: entero mensual de retenciones y reparto de utilidades."},
]


def f(ref: str, url: str) -> dict:
    return {"referencia": ref, "url": url}


MENSUALES = [
    ("pm", "Pago provisional de ISR y pago mensual de IVA", ["personas-morales"],
     [f("LISR, artículo 14", B + "lisr/14?fecha=2027-01-01"), f("LIVA, artículo 5-D", B + "liva/5-D?fecha=2027-01-01")],
     "A más tardar el día 17 del mes inmediato posterior al que corresponda el pago.", [REGLA_216]),
    ("pf", "Pago provisional de ISR y pago mensual de IVA", ["personas-fisicas"],
     [f("LISR, artículo 106", B + "lisr/106?fecha=2027-01-01"), f("LISR, artículo 116", B + "lisr/116?fecha=2027-01-01"),
      f("LIVA, artículo 5-D", B + "liva/5-D?fecha=2027-01-01")],
     "A más tardar el día 17 del mes inmediato posterior. El arrendamiento puede pagarse por trimestre si la LISR lo "
     "permite (artículo 116).", [REGLA_216]),
    ("resico", "Pago mensual de ISR (RESICO) y pago mensual de IVA", ["resico"],
     [f("LISR, artículo 113-E", B + "lisr/113-E?fecha=2027-01-01"), f("LIVA, artículo 5-D", B + "liva/5-D?fecha=2027-01-01")],
     "A más tardar el día 17 del mes inmediato posterior.", [REGLA_216]),
    ("retenciones", "Entero de retenciones de ISR por salarios", ["patrones"],
     [f("LISR, artículo 96", B + "lisr/96?fecha=2027-01-01")],
     "A más tardar el día 17 de cada mes, las retenciones del mes anterior.", [REGLA_216]),
    ("diot", "Declaración Informativa de Operaciones con Terceros (DIOT)", ["personas-morales", "personas-fisicas", "resico"],
     [f("LIVA, artículo 32, fracción VIII", B + "liva/32?fecha=2027-01-01"),
      f("RMF para 2026, regla 4.5.1", B + "rmf/4.5.1?fecha=2026-12-01")],
     "La ley fija el día 17 del mes inmediato posterior y esa es la fecha que aquí se muestra. En 2026 la regla 4.5.1 "
     "de la RMF permitió presentarla durante el mes inmediato posterior; para 2027 depende de la RMF para 2027, que "
     "no se ha publicado.", [REGLA_216, REGLA_451]),
]

ANUALES = [
    ("informativa-prestamos-extranjero", "2027-02-15", "Informativa de préstamos y financiamientos del extranjero (2026)",
     ["personas-morales"], [f("LISR, artículo 76, fracción VI", B + "lisr/76?fecha=2027-01-01")],
     "A más tardar el día 15 de febrero de cada año: saldos al 31 de diciembre anterior de préstamos otorgados o "
     "garantizados por residentes en el extranjero, entre otra información.", "ejercicio 2026"),
    ("informativa-fideicomisos", "2027-02-15", "Informativa de operaciones a través de fideicomisos empresariales (2026)",
     ["personas-morales"], [f("LISR, artículo 76, fracción XIII", B + "lisr/76?fecha=2027-01-01")],
     "A más tardar el día 15 de febrero de cada año, las operaciones del año de calendario anterior.", "ejercicio 2026"),
    ("anual-pm", "2027-03-31", "Declaración anual de personas morales (ejercicio 2026)", ["personas-morales"],
     [f("LISR, artículo 76, fracción V", B + "lisr/76?fecha=2027-01-01")],
     "Dentro de los tres meses siguientes a la fecha en que termine el ejercicio.", "ejercicio 2026"),
    ("issif", "2027-03-31", "Información sobre la situación fiscal (ISSIF), con la declaración anual", ["personas-morales"],
     [f("CFF, artículo 32-H", B + "cff/32-H?fecha=2027-01-01")],
     "Como parte de la declaración del ejercicio, para los contribuyentes que señala el artículo.", "ejercicio 2026"),
    ("anual-pf", "2027-04-30", "Declaración anual de personas físicas (ejercicio 2026)", ["personas-fisicas"],
     [f("LISR, artículo 150", B + "lisr/150?fecha=2027-01-01")],
     "En el mes de abril del año siguiente.", "ejercicio 2026"),
    ("anual-resico", "2027-04-30", "Declaración anual del RESICO de personas físicas (ejercicio 2026)", ["resico"],
     [f("LISR, artículo 113-F", B + "lisr/113-F?fecha=2027-01-01")],
     "En el mes de abril del año siguiente al que corresponda la declaración.", "ejercicio 2026"),
    ("dictamen-fiscal", "2027-05-15", "Dictamen fiscal por contador público inscrito (ejercicio 2026)", ["personas-morales"],
     [f("CFF, artículo 32-A", B + "cff/32-A?fecha=2027-01-01")],
     "A más tardar el 15 de mayo del año inmediato posterior a la terminación del ejercicio.", "ejercicio 2026"),
    ("partes-relacionadas", "2027-05-15", "Informativa de operaciones con partes relacionadas (ejercicio 2026)",
     ["personas-morales"], [f("LISR, artículo 76, fracción X", B + "lisr/76?fecha=2027-01-01")],
     "A más tardar el 15 de mayo del año inmediato posterior a la terminación del ejercicio.", "ejercicio 2026"),
    ("archivo-local", "2027-05-15", "Declaración informativa local de partes relacionadas (ejercicio 2026)",
     ["personas-morales"], [f("LISR, artículo 76-A, fracción II", B + "lisr/76-A?fecha=2027-01-01")],
     "A más tardar el 15 de mayo del año inmediato posterior al ejercicio.", "ejercicio 2026"),
    ("archivo-maestro-y-pais-por-pais", "2027-12-31",
     "Declaraciones informativas maestra y país por país de partes relacionadas (ejercicio 2026)", ["personas-morales"],
     [f("LISR, artículo 76-A, fracciones I y III", B + "lisr/76-A?fecha=2027-01-01")],
     "A más tardar el 31 de diciembre del año inmediato posterior al ejercicio.", "ejercicio 2026"),
]

PTU = [
    ("ptu-personas-morales", "2027-03-31", "Pago de la PTU: patrones personas morales (ejercicio 2026)",
     ["patrones", "personas-morales"], [f("LFT, artículo 122", LFT122), f("LISR, artículo 76, fracción V", B + "lisr/76?fecha=2027-01-01")]),
    ("ptu-personas-fisicas", "2027-04-30", "Pago de la PTU: patrones personas físicas (ejercicio 2026)",
     ["patrones", "personas-fisicas"], [f("LFT, artículo 122", LFT122), f("LISR, artículo 150", B + "lisr/150?fecha=2027-01-01")]),
]


def nombre_dia(d: dt.date) -> str:
    return ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"][d.weekday()]


def vence(fecha_ley: str) -> dict:
    r = dhf.vencimiento_en_fecha(fecha_ley, modo="declaracion")
    motivos = []
    for s in r.get("inhabiles_saltados", []):
        motivos.append(f"{s['fecha']}: " + ", ".join(m["descripcion"] for m in s["motivos"]))
    return {"fecha": r["vence"], "corrida": r["prorrogado"], "motivo_del_corrimiento": "; ".join(motivos) or None}


def registros() -> list[dict]:
    out = []
    for mes in range(1, 13):
        ley = f"{ANIO}-{mes:02d}-17"
        v = vence(ley)
        per_mes = 12 if mes == 1 else mes - 1
        per_anio = ANIO - 1 if mes == 1 else ANIO
        periodo = f"{MESES[per_mes - 1]} de {per_anio}"
        for clave, oblig, regs, fund, plazo, sujeta in MENSUALES:
            out.append({
                "id": f"{ANIO}-{mes:02d}-{clave}", "fecha": v["fecha"], "fecha_de_ley": ley,
                "dia_de_la_semana": nombre_dia(dt.date.fromisoformat(v["fecha"])), "corrida": v["corrida"],
                "motivo_del_corrimiento": v["motivo_del_corrimiento"], "obligacion": oblig, "periodo": periodo,
                "frecuencia": "mensual", "regimenes": regs, "plazo_en_ley": plazo, "fundamento": fund,
                "computo": "fecha_determinada_cff_12", "sujeta_a": sujeta})
    for clave, ley, oblig, regs, fund, plazo, periodo in ANUALES:
        v = vence(ley)
        out.append({
            "id": f"{ANIO}-{clave}", "fecha": v["fecha"], "fecha_de_ley": ley,
            "dia_de_la_semana": nombre_dia(dt.date.fromisoformat(v["fecha"])), "corrida": v["corrida"],
            "motivo_del_corrimiento": v["motivo_del_corrimiento"], "obligacion": oblig, "periodo": periodo,
            "frecuencia": "anual", "regimenes": regs, "plazo_en_ley": plazo, "fundamento": fund,
            "computo": "fecha_determinada_cff_12", "sujeta_a": [REGLA_216]})
    for clave, desde, oblig, regs, fund in PTU:
        d = dt.date.fromisoformat(desde) + dt.timedelta(days=60)
        nota = ("Dentro de los sesenta días siguientes a la fecha en que deba pagarse el impuesto anual (" +
                ("31 de marzo" if desde.endswith("03-31") else "30 de abril") + " de 2027).")
        if d.weekday() >= 5:
            nota += (f" El día sesenta cae en {nombre_dia(d)}: la Ley Federal del Trabajo no prevé correrlo al día "
                     "hábil siguiente, así que conviene pagar antes.")
        out.append({
            "id": f"{ANIO}-{clave}", "fecha": d.isoformat(), "fecha_de_ley": d.isoformat(),
            "dia_de_la_semana": nombre_dia(d), "corrida": False, "motivo_del_corrimiento": None,
            "obligacion": oblig, "periodo": "ejercicio 2026", "frecuencia": "anual", "regimenes": regs,
            "plazo_en_ley": nota, "fundamento": fund, "computo": "dias_naturales_lft_122", "sujeta_a": []})
    out.sort(key=lambda r: (r["fecha"], r["id"]))
    return out


# --------------------------------------------------------------------------- iCalendar

def esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def plegar(linea: str) -> str:
    b = linea.encode("utf-8")
    if len(b) <= 75:
        return linea
    partes, actual = [], b""
    for ch in linea:
        c = ch.encode("utf-8")
        if len(actual) + len(c) > (75 if not partes else 74):
            partes.append(actual.decode("utf-8")); actual = b""
        actual += c
    partes.append(actual.decode("utf-8"))
    return "\r\n ".join(partes)


def evento(uid: str, fecha: str, titulo: str, descripcion: str, stamp: str) -> list[str]:
    d = dt.date.fromisoformat(fecha)
    return ["BEGIN:VEVENT", f"UID:{uid}@datos-fiscales-mx.cumplida.com", f"DTSTAMP:{stamp}",
            f"DTSTART;VALUE=DATE:{d:%Y%m%d}", f"DTEND;VALUE=DATE:{d + dt.timedelta(days=1):%Y%m%d}",
            f"SUMMARY:{esc(titulo)}", f"DESCRIPTION:{esc(descripcion)}", f"URL:{SITIO}", "TRANSP:TRANSPARENT",
            "BEGIN:VALARM", "ACTION:DISPLAY", f"DESCRIPTION:{esc(titulo)}", "TRIGGER:-P3D", "END:VALARM",
            "END:VEVENT"]


def descripcion(r: dict) -> str:
    partes = [f"Periodo: {r['periodo']}.", r["plazo_en_ley"],
              "Fundamento: " + "; ".join(x["referencia"] for x in r["fundamento"]) + "."]
    if r["corrida"]:
        partes.append(f"Fecha de ley: {r['fecha_de_ley']}; se corre al día hábil siguiente (CFF, artículo 12) porque "
                      f"{r['motivo_del_corrimiento']}.")
    if r["sujeta_a"]:
        partes.append("Sujeta a: " + "; ".join(r["sujeta_a"]) + ".")
    partes.append("Calendario de Cumplida (cumplida.com) con datos abiertos: github.com/Cumplida/datos-fiscales-mx. "
                  "Material de consulta; no constituye asesoría fiscal.")
    return "\n".join(partes)


def ics(nombre: str, eventos: list[list[str]]) -> str:
    cab = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Cumplida//datos-fiscales-mx//ES", "CALSCALE:GREGORIAN",
           "METHOD:PUBLISH", f"X-WR-CALNAME:{esc(nombre)}", "X-WR-TIMEZONE:America/Mexico_City",
           f"X-WR-CALDESC:{esc('Obligaciones fiscales de 2027 con su fundamento. Fuente: github.com/Cumplida/datos-fiscales-mx')}",
           "REFRESH-INTERVAL;VALUE=DURATION:P1W", "X-PUBLISHED-TTL:P1W"]
    lineas = cab + [l for e in eventos for l in e] + ["END:VCALENDAR"]
    return "\r\n".join(plegar(l) for l in lineas) + "\r\n"


def escribir_ics(regs: list[dict]) -> list[dict]:
    carpeta = RAIZ / "docs" / "calendario"
    carpeta.mkdir(parents=True, exist_ok=True)
    stamp = CONSULTA.replace("-", "") + "T000000Z"
    archivos = []
    # General: una entrada por día, con todas las obligaciones de ese día.
    por_dia: dict[str, list[dict]] = {}
    for r in regs:
        por_dia.setdefault(r["fecha"], []).append(r)
    ev = []
    for fecha, rs in sorted(por_dia.items()):
        mensuales = [r for r in rs if r["frecuencia"] == "mensual"]
        if mensuales:
            titulo = f"Declaraciones mensuales de {mensuales[0]['periodo']} (ISR, IVA, retenciones y DIOT)"
            otros = [r for r in rs if r["frecuencia"] != "mensual"]
            if otros:
                titulo += " y " + "; ".join(r["obligacion"] for r in otros)
        else:
            titulo = "; ".join(r["obligacion"] for r in rs)
        desc = "\n\n".join(f"{r['obligacion']} ({', '.join(nombre_regimen(x) for x in r['regimenes'])}).\n"
                           + descripcion(r) for r in rs)
        ev.append(evento(f"general-{fecha}", fecha, titulo, desc, stamp))
    nombre = "Calendario fiscal 2027 · Cumplida"
    (carpeta / "general.ics").write_text(ics(nombre, ev), encoding="utf-8")
    archivos.append({"id": "general", "nombre": nombre, "archivo": "calendario/general.ics", "eventos": len(ev)})
    for reg in REGIMENES:
        ev = [evento(r["id"] + "-" + reg["id"], r["fecha"], r["obligacion"] +
                     (f" — {r['periodo']}" if r["frecuencia"] == "mensual" else ""), descripcion(r), stamp)
              for r in regs if reg["id"] in r["regimenes"]]
        nombre = f"Calendario fiscal 2027 · {reg['nombre']} · Cumplida"
        (carpeta / f"{reg['id']}.ics").write_text(ics(nombre, ev), encoding="utf-8")
        archivos.append({"id": reg["id"], "nombre": nombre, "archivo": f"calendario/{reg['id']}.ics", "eventos": len(ev)})
    return archivos


def nombre_regimen(i: str) -> str:
    return next(r["nombre"] for r in REGIMENES if r["id"] == i)


def main() -> None:
    regs = registros()
    cob = dhf.cobertura_de_datos()
    archivos = escribir_ics(regs)
    doc = {
        "titulo": "Calendario fiscal 2027",
        "descripcion": ("Fechas de 2027 de las obligaciones fiscales recurrentes con fecha en ley, por régimen: pagos "
                        "mensuales del día 17, DIOT, declaraciones anuales del ejercicio 2026, PTU e informativas. "
                        "Cada fecha de ley que cae en día inhábil se corre al siguiente día hábil (CFF, artículo 12, "
                        "quinto párrafo), contando sábados, domingos y los días de descanso del primer párrafo del "
                        "artículo 12. La PTU se cuenta en días naturales (LFT, artículo 122) y no se corre."),
        "aviso": ("La RMF para 2027 aún no se publica. Su regla 2.1.6 puede declarar días inhábiles del SAT en 2027 "
                  "(en 2026 lo fueron el 2 y 3 de abril y el 2 de noviembre); si uno coincide con una de estas fechas, "
                  "el plazo se corre al día hábil siguiente. Por eso toda fecha calculada con el CFF 12 va marcada "
                  "«sujeta a la regla 2.1.6 de 2027». Las vacaciones generales del SAT no mueven estas fechas: para "
                  "declarar y pagar son días hábiles (CFF, artículo 12, segundo párrafo). No se incluyen los días "
                  "adicionales por el sexto dígito del RFC: no se encontró vigente en la biblioteca la disposición "
                  "que los otorgue para 2027."),
        "fundamento_del_corrimiento": [
            f("CFF, artículo 12", B + "cff/12?fecha=2027-01-01"),
            f("RMF para 2026, regla 2.1.6 (la de 2027, por publicarse)", B + "rmf/2.1.6?fecha=2026-12-01")],
        "calculado_con": (f"dias-habiles-fiscales {dhf.__version__} (datos del SAT de {cob['anios_con_datos'][0]} a "
                          f"{cob['anios_con_datos'][-1]}, corte {cob['fecha_de_corte']})"),
        "fecha_de_consulta": CONSULTA, "licencia": LICENCIA, "pagina": PAGINA, "regimenes": REGIMENES,
        "calendarios_ics": archivos, "registros": regs,
    }
    (RAIZ / "calendario").mkdir(exist_ok=True)
    (RAIZ / "calendario" / "calendario-fiscal-2027.json").write_text(
        json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    cols = ["id", "fecha", "dia_de_la_semana", "fecha_de_ley", "corrida", "motivo_del_corrimiento", "obligacion",
            "periodo", "frecuencia", "regimenes", "plazo_en_ley", "fundamento", "url_fundamento", "computo", "sujeta_a"]
    with open(RAIZ / "calendario" / "calendario-fiscal-2027.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(cols + ["fecha_de_consulta"])
        for r in regs:
            w.writerow([r["id"], r["fecha"], r["dia_de_la_semana"], r["fecha_de_ley"], "sí" if r["corrida"] else "no",
                        r["motivo_del_corrimiento"] or "", r["obligacion"], r["periodo"], r["frecuencia"],
                        "|".join(r["regimenes"]), r["plazo_en_ley"], "; ".join(x["referencia"] for x in r["fundamento"]),
                        " ".join(x["url"] for x in r["fundamento"]), r["computo"], "; ".join(r["sujeta_a"]), CONSULTA])
    print(f"calendario: {len(regs)} fechas; corridas {sum(r['corrida'] for r in regs)}; "
          f"sujetas a 2.1.6: {sum(REGLA_216 in r['sujeta_a'] for r in regs)}; ics: "
          + ", ".join(f"{a['id']}={a['eventos']}" for a in archivos))


if __name__ == "__main__":
    main()
