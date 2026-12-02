<!-- cumplida:cabecera -->
<p align="center">
  <a href="https://cumplida.com">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/marca/logo-oscuro.svg">
      <img src=".github/marca/logo-claro.svg" alt="Cumplida" width="176">
    </picture>
  </a>
</p>

<h1 align="center">datos-fiscales-mx</h1>

<p align="center">Datos fiscales de fuente oficial en JSON y CSV: Plan Maestro 2026, INPC, tasas de recargos y tarifa del RESICO.</p>

<p align="center">
  <a href="https://github.com/Cumplida/datos-fiscales-mx/blob/main/LICENSE"><img alt="Licencia" src="https://img.shields.io/badge/licencia-CC%20BY%204.0-1a2b4a?style=flat-square&labelColor=67645c"></a>
  <a href="https://github.com/Cumplida/datos-fiscales-mx/blob/main/CITATION.cff"><img alt="Versión" src="https://img.shields.io/badge/versi%C3%B3n-2026--11--19-1a2b4a?style=flat-square&labelColor=67645c"></a>
  <a href="https://github.com/Cumplida/datos-fiscales-mx/tree/main/datos"><img alt="Formatos" src="https://img.shields.io/badge/formatos-JSON%20%C2%B7%20CSV-1a2b4a?style=flat-square&labelColor=67645c"></a>
</p>

<p align="center">
  <a href="#conjuntos">Conjuntos</a> ·
  <a href="#cómo-se-verificó">Cómo se verificó</a> ·
  <a href="#cómo-citar">Cómo citar</a>
</p>
<!-- /cumplida:cabecera -->

## Para qué sirve y para quién

Conjuntos de datos fiscales de fuente oficial, en **JSON** y **CSV**, listos para usar en una hoja de cálculo, un
programa o un modelo. Cada registro lleva su `fuente`, su `url` oficial y su `fecha_de_publicacion`; la
`fecha_de_consulta` va en cada fila del CSV y en la cabecera del JSON. Para el contador que necesita el INPC o la tasa
de recargos de un mes con su publicación en el DOF, y para quien programa un sistema que los usa.

## Uso en cinco líneas

```python
import csv, io, urllib.request
url = "https://raw.githubusercontent.com/Cumplida/datos-fiscales-mx/main/datos/inpc-mensual.csv"
filas = list(csv.DictReader(io.TextIOWrapper(urllib.request.urlopen(url), encoding="utf-8")))
octubre = next(f for f in filas if f["mes"] == "2026-10")
print(octubre["valor"], octubre["url"])   # 147.026 y la nota del DOF en que se publicó
```

En una hoja de cálculo, abra el CSV directamente: está en UTF-8 y separado por comas.

## Consulta en línea

Los mismos índices y tasas, con su cálculo, en [cumplida.com/herramientas/inpc](https://cumplida.com/herramientas/inpc)
y [cumplida.com/herramientas/recargos-y-actualizacion](https://cumplida.com/herramientas/recargos-y-actualizacion). La
librería abierta [recargos-y-actualizacion](https://github.com/Cumplida/recargos-y-actualizacion) usa el mismo INPC.

## Conjuntos

| Archivo | Qué contiene | Registros | Fuente oficial |
| --- | --- | --- | --- |
| [`plan-maestro-2026-criterios`](datos/plan-maestro-2026-criterios.json) ([CSV](datos/plan-maestro-2026-criterios.csv)) | Las once conductas por las que el SAT programa principalmente sus auditorías, con el texto literal del Plan Maestro 2026 (apartado 2). Explicadas una por una en [cumplida.com/criterios-de-auditoria-del-sat](https://cumplida.com/criterios-de-auditoria-del-sat). | 11 | [SAT, Plan Maestro 2026](https://www.gob.mx/sat/documentos/plan-maestro-2026) (26 de enero de 2026) |
| [`inpc-mensual`](datos/inpc-mensual.json) ([CSV](datos/inpc-mensual.csv)) | El Índice Nacional de Precios al Consumidor de cada mes, con los tres decimales del DOF; base segunda quincena de julio de 2018 = 100. Julio de 2018 a octubre de 2026. | 100 | INEGI, publicado en el DOF (una nota por mes) |
| [`tasas-de-recargos`](datos/tasas-de-recargos.json) ([CSV](datos/tasas-de-recargos.csv)) | La tasa mensual de recargos en prórroga de cada ejercicio y la de mora (incrementada en 50 %, artículo 21 del CFF). 2022 a 2027. | 6 | Ley de Ingresos de la Federación de cada ejercicio, DOF |
| [`tarifa-resico-personas-fisicas`](datos/tarifa-resico-personas-fisicas.json) ([CSV](datos/tarifa-resico-personas-fisicas.csv)) | La tabla mensual del RESICO de personas físicas (artículo 113-E de la LISR), por ejercicio. 2022 a 2026. | 25 | LISR, Decreto del DOF del 12 de noviembre de 2021 |

### Forma de cada archivo

- **JSON:** un objeto con `titulo`, `descripcion`, los datos del documento de origen, `fecha_de_consulta`, `licencia`
  y `registros` (una lista).
- **CSV:** UTF-8, separado por comas, una fila por registro, con las columnas del conjunto más `fuente`, `url`,
  `fecha_de_publicacion` y `fecha_de_consulta`.
- Los números van como texto con el punto decimal (`"147.026"`, `"0.98"`) para no perder decimales.

## Cómo se verificó

- **Plan Maestro 2026:** el texto de cada conducta se cotejó contra el PDF publicado por el SAT; el `sha256` del PDF
  consultado va en el JSON.
- **INPC:** cada mes lleva la nota del DOF en que se publicó.
- **Recargos:** la tasa de cada ejercicio se cotejó contra el texto del artículo de la Ley de Ingresos de ese año
  (fracción I), leído en la [Biblioteca fiscal de Cumplida](https://github.com/Cumplida/biblioteca-fiscal-mcp).
- **RESICO:** la tabla se cotejó contra el texto del artículo 113-E de la LISR vigente del 1 de enero de 2022 al 31 de
  diciembre de 2026.

## Fundamento legal

Fuentes consultadas el 19 de noviembre de 2026:

- **Código Fiscal de la Federación, artículo 21:** la tasa de recargos por mora es la de prórroga que fija la Ley de
  Ingresos de la Federación, incrementada en 50 %.
- **Ley de Ingresos de la Federación** de cada ejercicio, artículo de recargos, fracción I (DOF de su publicación,
  en cada registro).
- **Ley del Impuesto sobre la Renta, artículo 113-E:** tabla mensual del RESICO de personas físicas (Decreto publicado
  en el DOF el 12 de noviembre de 2021).
- **INPC:** publicado por el INEGI en el Diario Oficial de la Federación, una nota por mes (en cada registro).
- **Plan Maestro 2026 del SAT** (26 de enero de 2026), apartado 2.

## Límites

No es asesoría fiscal ni legal. Para aplicar una tasa o un índice a un caso, consulte la disposición vigente en la fecha
del hecho; la [Biblioteca fiscal de Cumplida](https://github.com/Cumplida/biblioteca-fiscal-mcp) la entrega con su cita
formal, sin cuenta. Los datos llegan a la fecha de consulta: el INPC de noviembre de 2026 no estaba publicado entonces.

## Cómo citar

Licencia [CC BY 4.0](LICENSE): puede copiar, transformar y redistribuir estos datos, también con fines comerciales,
citando a Cumplida y la fuente oficial:

> Cumplida, *datos-fiscales-mx* (consultado el 2026-11-19), https://github.com/Cumplida/datos-fiscales-mx, con datos
> de [fuente oficial del conjunto].

También en [`CITATION.cff`](CITATION.cff).

## Actualización y errores

Fecha de consulta de esta versión: **2026-11-19**. Si encuentra una diferencia contra la fuente oficial, abra un *issue*
con la plantilla «Error en un texto legal o en un dato» y la liga a la publicación oficial, o escriba a
soporte@cumplida.com. Cómo contribuir: [`CONTRIBUTING.md`](CONTRIBUTING.md). Soporte: [`SUPPORT.md`](SUPPORT.md).

## English summary

Open Mexican tax datasets (JSON and CSV) from official sources: SAT audit criteria (Plan Maestro 2026), monthly INPC
(consumer price index, July 2018 – October 2026), late-payment surcharge rates (2022–2027) and the RESICO individual
tax table (2022–2026). Each record carries its official source, its publication date and the consultation date.
Licensed CC BY 4.0. Made by [Cumplida](https://cumplida.com).

<!-- cumplida:pie -->
---

## Sobre Cumplida

Cumplida es software de auditoría y cumplimiento fiscal para despachos contables de México. Con la e.firma de cada cliente descarga del SAT sus CFDI y declaraciones y los concilia todos los días para decirle al despacho qué falta, qué no cuadra y qué riesgo tiene.

[cumplida.com](https://cumplida.com) · [Biblioteca fiscal](https://cumplida.com/biblioteca) · [Consulta del INPC](https://cumplida.com/herramientas/inpc) · [Todas las herramientas abiertas](https://github.com/Cumplida) · [hola@cumplida.com](mailto:hola@cumplida.com)

### Otras herramientas abiertas de Cumplida

| Repositorio | Qué hace | Para quién |
| --- | --- | --- |
| [biblioteca-fiscal-mcp](https://github.com/Cumplida/biblioteca-fiscal-mcp) | Ley fiscal y jurisprudencia de México por MCP, vigentes a una fecha y listas para citar. Sin cuenta, sólo lectura. | Asistentes de inteligencia artificial |
| [rfc-mx](https://github.com/Cumplida/rfc-mx) | Valida RFC y CURP con su dígito verificador y explica por qué no son válidos. JavaScript, Python y línea de comandos. | Contadores y fiscalistas · Quienes programan |
| [dias-habiles-fiscales](https://github.com/Cumplida/dias-habiles-fiscales) | Cuenta plazos fiscales en días hábiles conforme al artículo 12 del CFF, con los días inhábiles del SAT. JavaScript y Python. | Contadores y fiscalistas · Quienes programan |
| [recargos-y-actualizacion](https://github.com/Cumplida/recargos-y-actualizacion) | Calcula la actualización y los recargos de una contribución (CFF 17-A y 21) con el INPC y las tasas oficiales. JavaScript y Python. | Contadores y fiscalistas · Quienes programan |

<sub>© 2026 Cumplida · Zapopan, Jalisco, México · Licencia de este repositorio: [CC BY 4.0](LICENSE) · No constituye asesoría fiscal ni legal.</sub>
<!-- /cumplida:pie -->
