#!/usr/bin/env python3
"""Escribe esquemas/<conjunto>.schema.json (JSON Schema 2020-12) a partir de la forma de cada conjunto.

Uso:  python3 herramientas/esquemas.py

Se corre sólo cuando un conjunto cambia de forma (una columna nueva). Las pruebas validan cada JSON contra el esquema
guardado, así que un cambio de forma sin esquema nuevo sale en rojo. Reglas por nombre de campo: los montos, tasas e
índices son texto decimal; las fechas, AAAA-MM-DD; las ligas, https.
"""
from __future__ import annotations

import json
import pathlib
import re

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DECIMAL = r"^-?\d+(\.\d+)?$"
FECHA = r"^\d{4}-\d{2}-\d{2}$"


def esquema_de(clave: str, valores: list) -> dict:
    no_nulos = [v for v in valores if v is not None]
    tipos = sorted({type(v).__name__ for v in no_nulos})
    puede_nulo = len(no_nulos) < len(valores)
    if tipos == ["str"]:
        s: dict = {"type": "string", "minLength": 1}
        if re.search(r"(_mxn|_pct|^valor$|^pesos_por_dolar$|^porcentaje)", clave) or clave.startswith("porcentaje"):
            s["pattern"] = DECIMAL
        elif re.search(r"(^fecha|^vigente_|fecha_de_ley|_dof$)", clave) and clave != "codigo_dof":
            s["pattern"] = FECHA
        elif clave == "url":
            s["pattern"] = r"^https://"
        elif clave == "mes":
            s["pattern"] = r"^\d{4}-\d{2}$"
    elif tipos == ["int"]:
        s = {"type": "integer"}
    elif tipos == ["bool"]:
        s = {"type": "boolean"}
    elif tipos == ["list"]:
        elems = [x for v in no_nulos for x in v]
        if elems and all(isinstance(x, dict) for x in elems):
            s = {"type": "array", "items": objeto(elems)}
        else:
            s = {"type": "array", "items": {"type": "string", "minLength": 1}}
    elif tipos == ["dict"]:
        s = objeto(no_nulos)
    else:
        s = {}
    if puede_nulo and "type" in s:
        s["type"] = [s["type"], "null"]
        s.pop("minLength", None)
        s.pop("pattern", None) if s.get("pattern") == DECIMAL else None
        if clave == "limite_superior_mxn":
            s["anyOf"] = [{"type": "null"}, {"type": "string", "pattern": DECIMAL}]
            s.pop("type")
    return s


def objeto(objs: list[dict]) -> dict:
    claves: list[str] = []
    for o in objs:
        for k in o:
            if k not in claves:
                claves.append(k)
    req = [k for k in claves if all(k in o for o in objs)]
    return {"type": "object", "required": req, "additionalProperties": False,
            "properties": {k: esquema_de(k, [o.get(k) for o in objs if k in o]) for k in claves}}


def main() -> None:
    carpeta = RAIZ / "esquemas"
    carpeta.mkdir(exist_ok=True)
    for ruta in sorted(list((RAIZ / "datos").glob("*.json")) + list((RAIZ / "calendario").glob("*.json"))):
        doc = json.loads(ruta.read_text(encoding="utf-8"))
        s = objeto([doc])
        s["properties"]["registros"]["minItems"] = 1
        esquema = {"$schema": "https://json-schema.org/draft/2020-12/schema",
                   "$id": f"https://github.com/Cumplida/datos-fiscales-mx/blob/main/esquemas/{ruta.stem}.schema.json",
                   "title": doc.get("titulo", ruta.stem), **s}
        (carpeta / f"{ruta.stem}.schema.json").write_text(json.dumps(esquema, ensure_ascii=False, indent=2) + "\n",
                                                          encoding="utf-8")
        print("  ", ruta.stem)


if __name__ == "__main__":
    main()
