"""Pruebas de los conjuntos: esquema, cuentas de las tarifas, calendario y libro de Excel.

Uso:  python -m unittest discover -s pruebas -v      (requiere jsonschema y openpyxl)
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import pathlib
import re
import sys
import unittest

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "herramientas"))


def cargar(ruta) -> dict:
    return json.loads(pathlib.Path(ruta).read_text(encoding="utf-8"))


CONJUNTOS = sorted(list((RAIZ / "datos").glob("*.json")) + list((RAIZ / "calendario").glob("*.json")))


class Esquemas(unittest.TestCase):
    def test_cada_json_valida_contra_su_esquema(self):
        import jsonschema
        for ruta in CONJUNTOS:
            with self.subTest(conjunto=ruta.stem):
                esquema = cargar(RAIZ / "esquemas" / f"{ruta.stem}.schema.json")
                jsonschema.Draft202012Validator.check_schema(esquema)
                jsonschema.validate(cargar(ruta), esquema, cls=jsonschema.Draft202012Validator)

    def test_cada_csv_tiene_las_filas_del_json(self):
        for ruta in CONJUNTOS:
            with self.subTest(conjunto=ruta.stem):
                doc = cargar(ruta)
                with open(ruta.with_suffix(".csv"), encoding="utf-8", newline="") as f:
                    filas = list(csv.DictReader(f))
                self.assertEqual(len(filas), len(doc["registros"]))
                self.assertTrue(all(fl["fecha_de_consulta"] == doc["fecha_de_consulta"] for fl in filas))

    def test_las_copias_de_descarga_son_identicas(self):
        for ruta in CONJUNTOS:
            for ext in (".json", ".csv"):
                origen = ruta.with_suffix(ext)
                copia = RAIZ / "docs" / "descargas" / origen.name
                with self.subTest(archivo=origen.name):
                    self.assertTrue(copia.exists(), f"falta docs/descargas/{origen.name}")
                    self.assertEqual(origen.read_bytes(), copia.read_bytes())

    def test_toda_fuente_es_oficial(self):
        oficiales = ("dof.gob.mx", "www.dof.gob.mx", "www.diputados.gob.mx", "www.gob.mx", "www.sat.gob.mx",
                     "www.inegi.org.mx", "cumplida.com")
        for ruta in CONJUNTOS:
            texto = ruta.read_text(encoding="utf-8")
            for url in re.findall(r'"url": "([^"]+)"', texto):
                with self.subTest(conjunto=ruta.stem, url=url[:60]):
                    self.assertIn(url.split("/")[2], oficiales)


def d(x) -> float:
    return float(x)


class Tarifas(unittest.TestCase):
    def tablas(self):
        regs = cargar(RAIZ / "datos" / "tarifas-isr.json")["registros"]
        grupos: dict = {}
        for r in regs:
            grupos.setdefault((r["ejercicio"], r["tarifa"]), []).append(r)
        return grupos

    def test_hay_las_siete_tarifas_con_once_renglones(self):
        g = self.tablas()
        esperadas = {(2026, t) for t in ("diaria", "semanal", "decenal", "quincenal", "mensual", "anual")} | {(2025, "anual")}
        self.assertEqual(set(g), esperadas)
        for k, rs in g.items():
            self.assertEqual([r["renglon"] for r in rs], list(range(1, 12)), k)

    def test_cada_tarifa_es_continua(self):
        for k, rs in self.tablas().items():
            self.assertEqual(rs[0]["limite_inferior_mxn"], "0.01", k)
            self.assertIsNone(rs[-1]["limite_superior_mxn"], k)
            for a, b in zip(rs, rs[1:]):
                with self.subTest(tarifa=k, renglon=b["renglon"]):
                    self.assertAlmostEqual(d(a["limite_superior_mxn"]) + 0.01, d(b["limite_inferior_mxn"]), places=2)
                    self.assertGreater(d(b["tasa_excedente_pct"]), d(a["tasa_excedente_pct"]))

    def test_la_cuota_fija_cuadra_con_el_renglon_anterior(self):
        # Las tarifas de 7, 10 y 15 días se publican como la diaria por el número de días, con su redondeo multiplicado.
        dias = {"semanal": 7, "decenal": 10, "quincenal": 15}
        for k, rs in self.tablas().items():
            tolerancia = 0.011 * dias[k[1]] if k[1] in dias else 0.05
            for a, b in zip(rs, rs[1:]):
                esperada = d(a["cuota_fija_mxn"]) + (d(a["limite_superior_mxn"]) - d(a["limite_inferior_mxn"])) * d(a["tasa_excedente_pct"]) / 100
                with self.subTest(tarifa=k, renglon=b["renglon"]):
                    self.assertLessEqual(abs(esperada - d(b["cuota_fija_mxn"])), tolerancia,
                                         f"{k} renglón {b['renglon']}: esperada {esperada:.2f}, publicada {b['cuota_fija_mxn']}")

    def test_las_periodicas_son_la_mensual_proporcional(self):
        g = self.tablas()
        mensual = g[(2026, "mensual")]
        diaria = g[(2026, "diaria")]
        for tarifa, dias in (("diaria", 1), ("semanal", 7), ("decenal", 10), ("quincenal", 15)):
            for m, r in zip(mensual, g[(2026, tarifa)]):
                with self.subTest(tarifa=tarifa, renglon=r["renglon"]):
                    self.assertEqual(m["tasa_excedente_pct"], r["tasa_excedente_pct"])
                    if m["limite_superior_mxn"]:
                        self.assertLessEqual(abs(d(diaria[r["renglon"] - 1]["limite_superior_mxn"]) * dias - d(r["limite_superior_mxn"])), 0.011)

    def test_resico_es_creciente_y_termina_en_el_tope(self):
        for nombre, campo, tope in (("tarifa-resico-personas-fisicas", "ingresos_mensuales_hasta_mxn", None),
                                    ("tarifa-resico-personas-fisicas-anual", "ingresos_anuales_hasta_mxn", None)):
            regs = cargar(RAIZ / "datos" / f"{nombre}.json")["registros"]
            por_anio: dict = {}
            for r in regs:
                por_anio.setdefault(r["ejercicio"], []).append(r)
            for anio, rs in por_anio.items():
                with self.subTest(conjunto=nombre, ejercicio=anio):
                    self.assertEqual(len(rs), 5)
                    self.assertEqual([d(r[campo]) for r in rs], sorted(d(r[campo]) for r in rs))
                    self.assertEqual(rs[-1][campo], "5000000.00" if anio >= 2027 else "3500000.00")

    def test_subsidio_y_uma(self):
        uma = {r["anio"]: r for r in cargar(RAIZ / "datos" / "uma.json")["registros"]}
        for u in uma.values():
            self.assertAlmostEqual(d(u["diario_mxn"]) * 30.4, d(u["mensual_mxn"]), delta=0.01)
            self.assertAlmostEqual(d(u["mensual_mxn"]) * 12, d(u["anual_mxn"]), delta=0.01)
        for s in cargar(RAIZ / "datos" / "subsidio-para-el-empleo.json")["registros"]:
            self.assertEqual(s["uma_mensual_mxn"], uma[s["uma_del_anio"]]["mensual_mxn"])
            self.assertAlmostEqual(d(s["uma_mensual_mxn"]) * d(s["porcentaje_de_la_uma_mensual"]) / 100,
                                   d(s["subsidio_mensual_mxn"]), delta=0.006)


# Días de descanso del artículo 12 del CFF, calculados aquí de forma independiente de la librería que hizo el calendario.
def enesimo_lunes(anio: int, mes: int, n: int) -> dt.date:
    p = dt.date(anio, mes, 1)
    return p + dt.timedelta(days=(7 - p.weekday()) % 7 + 7 * (n - 1))


def inhabil_cff12(f: dt.date) -> bool:
    fijos = {(1, 1), (5, 1), (5, 5), (9, 16), (12, 25)}
    moviles = {enesimo_lunes(f.year, 2, 1), enesimo_lunes(f.year, 3, 3), enesimo_lunes(f.year, 11, 3)}
    seis = f.month == 12 and f.day == 1 and f.year in {1982, 1988, 1994, 2000, 2006, 2012, 2018}
    return f.weekday() >= 5 or (f.month, f.day) in fijos or f in moviles or seis


class Calendario(unittest.TestCase):
    cal = cargar(RAIZ / "calendario" / "calendario-fiscal-2027.json")

    def test_ninguna_fecha_del_sat_cae_en_dia_inhabil(self):
        for r in self.cal["registros"]:
            if r["computo"] != "fecha_determinada_cff_12":
                continue
            with self.subTest(id=r["id"]):
                self.assertFalse(inhabil_cff12(dt.date.fromisoformat(r["fecha"])), r["fecha"])

    def test_el_corrimiento_es_al_primer_dia_habil(self):
        for r in self.cal["registros"]:
            if r["computo"] != "fecha_determinada_cff_12":
                continue
            ley, fecha = dt.date.fromisoformat(r["fecha_de_ley"]), dt.date.fromisoformat(r["fecha"])
            with self.subTest(id=r["id"]):
                esperado = ley
                while inhabil_cff12(esperado):
                    esperado += dt.timedelta(days=1)
                self.assertEqual(fecha, esperado)
                self.assertEqual(r["corrida"], fecha != ley)

    def test_la_ptu_son_sesenta_dias_naturales(self):
        ptu = {r["id"]: r for r in self.cal["registros"] if r["computo"] == "dias_naturales_lft_122"}
        self.assertEqual(ptu["2027-ptu-personas-morales"]["fecha"], "2027-05-30")
        self.assertEqual(ptu["2027-ptu-personas-fisicas"]["fecha"], "2027-06-29")

    def test_doce_meses_por_obligacion_mensual_y_marcas_de_2027(self):
        mensuales: dict = {}
        for r in self.cal["registros"]:
            if r["frecuencia"] == "mensual":
                mensuales.setdefault(r["id"].split("-", 2)[2], []).append(r)
                self.assertTrue(any("2.1.6" in s for s in r["sujeta_a"]), r["id"])
        self.assertEqual(sorted(mensuales), ["diot", "pf", "pm", "resico", "retenciones"])
        self.assertTrue(all(len(v) == 12 for v in mensuales.values()))
        self.assertTrue(all(any("4.5.1" in s for s in r["sujeta_a"]) for r in mensuales["diot"]))
        self.assertTrue(all(r["fecha"].startswith("2027-") for r in self.cal["registros"]))

    def test_los_ics_tienen_las_fechas_del_json(self):
        regs = self.cal["registros"]
        for a in self.cal["calendarios_ics"]:
            texto = (RAIZ / "docs" / a["archivo"]).read_bytes().decode("utf-8")
            with self.subTest(ics=a["id"]):
                self.assertTrue(texto.startswith("BEGIN:VCALENDAR\r\n") and texto.endswith("END:VCALENDAR\r\n"))
                fechas = re.findall(r"DTSTART;VALUE=DATE:(\d{8})", texto)
                self.assertEqual(len(fechas), a["eventos"])
                esperadas = ({r["fecha"].replace("-", "") for r in regs} if a["id"] == "general" else
                             [r["fecha"].replace("-", "") for r in regs if a["id"] in r["regimenes"]])
                self.assertEqual(sorted(set(fechas)) if a["id"] == "general" else fechas,
                                 sorted(esperadas) if a["id"] == "general" else esperadas)
                self.assertTrue(all(len(l.encode("utf-8")) <= 75 for l in texto.split("\r\n")))


class Libro(unittest.TestCase):
    def test_el_excel_coincide_con_los_json(self):
        import openpyxl
        import libro
        wb = openpyxl.load_workbook(libro.SALIDA, data_only=True)
        self.assertEqual(wb.sheetnames, ["Léame"] + [h["hoja"] for h in libro.HOJAS])
        for spec in libro.HOJAS:
            ws = wb[spec["hoja"]]
            regs = libro.registros_de(spec)
            with self.subTest(hoja=spec["hoja"]):
                self.assertEqual([c.value for c in ws[libro.FILA_ENCABEZADO]][:len(spec["columnas"])],
                                 [c[0] for c in spec["columnas"]])
                for i, r in enumerate(regs):
                    fila = [c.value for c in ws[libro.FILA_ENCABEZADO + 1 + i]]
                    for j, (_, campo, tipo) in enumerate(spec["columnas"]):
                        esperado = libro.valor(r, campo, tipo)
                        obtenido = fila[j]
                        if isinstance(obtenido, dt.datetime):
                            obtenido = obtenido.date()
                        if isinstance(esperado, float):
                            self.assertAlmostEqual(obtenido, esperado, places=6, msg=f"{spec['hoja']} fila {i + 1} {campo}")
                        else:
                            self.assertEqual(obtenido, esperado, f"{spec['hoja']} fila {i + 1} {campo}")
                siguiente = ws.cell(row=libro.FILA_ENCABEZADO + 1 + len(regs), column=1).value
                self.assertIn(siguiente, (None, ""))
                pie = ws.cell(row=libro.FILA_ENCABEZADO + 2 + len(regs), column=1).value
                self.assertTrue(str(pie).startswith("Fuente: "), spec["hoja"])

    def test_sin_macros_ni_formulas(self):
        import zipfile
        import libro
        with zipfile.ZipFile(libro.SALIDA) as z:
            nombres = z.namelist()
            self.assertFalse(any("vbaProject" in n for n in nombres))
            for n in nombres:
                if n.startswith("xl/worksheets/sheet"):
                    self.assertNotIn(b"<f>", z.read(n))


if __name__ == "__main__":
    unittest.main()
