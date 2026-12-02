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

<p align="center">Datos fiscales de fuente oficial en JSON, CSV y Excel: tarifas del ISR y del RESICO, UMA, salarios mínimos, INPC, recargos, cuotas del IMSS y el calendario fiscal 2027.</p>

<p align="center">
  <a href="https://github.com/Cumplida/datos-fiscales-mx/blob/main/LICENSE"><img alt="Licencia" src="https://img.shields.io/badge/licencia-CC%20BY%204.0-1a2b4a?style=flat-square&labelColor=67645c"></a>
  <a href="https://github.com/Cumplida/datos-fiscales-mx/blob/main/CITATION.cff"><img alt="Versión" src="https://img.shields.io/badge/versi%C3%B3n-2026--12--01-1a2b4a?style=flat-square&labelColor=67645c"></a>
  <a href="https://github.com/Cumplida/datos-fiscales-mx/tree/main/datos"><img alt="Formatos" src="https://img.shields.io/badge/formatos-JSON%20%C2%B7%20CSV-1a2b4a?style=flat-square&labelColor=67645c"></a>
</p>

<p align="center">
  <a href="https://cumplida.github.io/datos-fiscales-mx/">Tablas en línea</a> ·
  <a href="https://cumplida.github.io/datos-fiscales-mx/calendario.html">Calendario fiscal 2027</a> ·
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

Para quien no programa: **[Tablas e indicadores fiscales de México](https://cumplida.github.io/datos-fiscales-mx/)**
(cada tabla para copiar, en CSV, en imagen para compartir y todas juntas en
[Excel](https://cumplida.github.io/datos-fiscales-mx/descargas/tablas-fiscales-2026-2027.xlsx)) y el
**[Calendario fiscal 2027](https://cumplida.github.io/datos-fiscales-mx/calendario.html)** (para suscribirse desde
Google Calendar, Outlook o Apple Calendar, o imprimir en PDF). Las fechas explicadas, en
[cumplida.com/plazos/calendario-2027](https://cumplida.com/plazos/calendario-2027).

Los mismos índices y tasas, con su cálculo, en [cumplida.com/herramientas/inpc](https://cumplida.com/herramientas/inpc)
y [cumplida.com/herramientas/recargos-y-actualizacion](https://cumplida.com/herramientas/recargos-y-actualizacion). La
librería abierta [recargos-y-actualizacion](https://github.com/Cumplida/recargos-y-actualizacion) usa el mismo INPC.

## Conjuntos

| Archivo | Qué contiene | Registros | Fuente oficial |
| --- | --- | --- | --- |
| [`plan-maestro-2026-criterios`](datos/plan-maestro-2026-criterios.json) ([CSV](datos/plan-maestro-2026-criterios.csv)) | Las once conductas por las que el SAT programa principalmente sus auditorías, con el texto literal del Plan Maestro 2026 (apartado 2). Explicadas una por una en [cumplida.com/criterios-de-auditoria-del-sat](https://cumplida.com/criterios-de-auditoria-del-sat). | 11 | [SAT, Plan Maestro 2026](https://www.gob.mx/sat/documentos/plan-maestro-2026) (26 de enero de 2026) |
| [`inpc-mensual`](datos/inpc-mensual.json) ([CSV](datos/inpc-mensual.csv)) | El Índice Nacional de Precios al Consumidor de cada mes, con los tres decimales del DOF; base segunda quincena de julio de 2018 = 100. Julio de 2018 a octubre de 2026. | 100 | INEGI, publicado en el DOF (una nota por mes) |
| [`tasas-de-recargos`](datos/tasas-de-recargos.json) ([CSV](datos/tasas-de-recargos.csv)) | La tasa mensual de recargos en prórroga de cada ejercicio y la de mora (incrementada en 50 %, artículo 21 del CFF). 2022 a 2027. | 6 | Ley de Ingresos de la Federación de cada ejercicio, DOF |
| [`tarifa-resico-personas-fisicas`](datos/tarifa-resico-personas-fisicas.json) ([CSV](datos/tarifa-resico-personas-fisicas.csv)) | La tabla mensual del RESICO de personas físicas (artículo 113-E de la LISR), por ejercicio. 2022 a 2027; la de 2027 con la reforma que sube el último renglón a 5 millones. | 30 | LISR, decretos del DOF del 12 de noviembre de 2021 y del 13 de noviembre de 2026 |
| [`tarifa-resico-personas-fisicas-anual`](datos/tarifa-resico-personas-fisicas-anual.json) ([CSV](datos/tarifa-resico-personas-fisicas-anual.csv)) | La tabla anual del RESICO de personas físicas (artículo 113-F de la LISR). 2026 y 2027. | 10 | LISR, decretos del DOF del 12 de noviembre de 2021 y del 13 de noviembre de 2026 |
| [`tarifas-isr`](datos/tarifas-isr.json) ([CSV](datos/tarifas-isr.csv)) | Tarifas del ISR de personas físicas: diaria, semanal, decenal, quincenal y mensual de 2026, y anual de los ejercicios 2025 y 2026. | 77 | [Anexo 8 de la RMF para 2026](https://dof.gob.mx/nota_detalle.php?codigo=5777219&fecha=28/12/2025) (DOF del 28 de diciembre de 2025) |
| [`subsidio-para-el-empleo`](datos/subsidio-para-el-empleo.json) ([CSV](datos/subsidio-para-el-empleo.csv)) | Porcentaje de la UMA, monto mensual y diario y tope de ingresos del subsidio para el empleo de 2026 (enero y febrero a diciembre). | 2 | [Decreto del DOF del 31 de diciembre de 2025](https://dof.gob.mx/nota_to_doc.php?codnota=5777649) |
| [`uma`](datos/uma.json) ([CSV](datos/uma.csv)) | Valor diario, mensual y anual de la UMA 2025 y 2026, con su vigencia. | 2 | INEGI, DOF del 10 de enero de 2025 y del 9 de enero de 2026 |
| [`salarios-minimos`](datos/salarios-minimos.json) ([CSV](datos/salarios-minimos.csv)) | Salario mínimo general diario de 2026 en la zona general y en la Zona Libre de la Frontera Norte. | 2 | [CONASAMI, DOF del 9 de diciembre de 2025](https://dof.gob.mx/nota_to_doc.php?codnota=5775534) |
| [`cuotas-imss`](datos/cuotas-imss.json) ([CSV](datos/cuotas-imss.csv)) | Cuotas obrero-patronales del IMSS por ramo y aportación al INFONAVIT de 2026 y 2027, con la tabla gradual de cesantía y vejez. | 34 | Ley del Seguro Social, decreto del DOF del 16 de diciembre de 2020 y Ley del INFONAVIT |
| [`tipo-de-cambio-dof`](datos/tipo-de-cambio-dof.json) ([CSV](datos/tipo-de-cambio-dof.csv)) | Tipo de cambio peso-dólar que publica el Banco de México en el DOF, cada día de publicación desde enero de 2025. | 481 | Banco de México, publicado en el DOF |
| [`calendario-fiscal-2027`](calendario/calendario-fiscal-2027.json) ([CSV](calendario/calendario-fiscal-2027.csv)) | Fechas de 2027 de las obligaciones con fecha en ley, por régimen, con su fundamento y su corrimiento al día hábil. Calendarios para suscribirse en [`docs/calendario/`](docs/calendario). | 72 | CFF 12; LISR, LIVA, CFF y LFT (fundamento en cada fecha) |

### Forma de cada archivo

- **JSON:** un objeto con `titulo`, `descripcion`, los datos del documento de origen, `fecha_de_consulta`, `licencia`
  y `registros` (una lista).
- **CSV:** UTF-8, separado por comas, una fila por registro, con las columnas del conjunto más `fuente`, `url`,
  `fecha_de_publicacion` y `fecha_de_consulta`.
- Los números van como texto con el punto decimal (`"147.026"`, `"0.98"`) para no perder decimales.
- Cada JSON tiene su esquema en [`esquemas/`](esquemas) (JSON Schema 2020-12). Lo que todavía no se publica va en
  `por_publicarse`, con dónde y cuándo saldrá; nunca se estima.

### Por publicarse (al 1 de diciembre de 2026)

| Qué | Dónde saldrá |
| --- | --- |
| Tarifas del ISR de 2027 (Anexo 8 de la RMF para 2027) | DOF, con la RMF para 2027 (la de 2026 salió el 28 de diciembre de 2025) |
| UMA 2027 | DOF, publicación del INEGI en los primeros diez días de enero; rige desde el 1 de febrero |
| Salarios mínimos de 2027 | DOF, resolución de la CONASAMI (la de 2026 salió el 9 de diciembre de 2025) |
| Subsidio para el empleo de 2027 | DOF, decreto del Ejecutivo (el de 2026 salió el 31 de diciembre de 2025) |
| Días inhábiles del SAT de 2027 y plazo de la DIOT | DOF, reglas 2.1.6 y 4.5.1 de la RMF para 2027 |

### Calendario fiscal 2027

Las fechas de ley de cada obligación (día 17 de los pagos mensuales, 31 de marzo y 30 de abril de las anuales, 15 de
febrero y 15 de mayo de las informativas, 31 de diciembre de las de partes relacionadas) se corren al siguiente día
hábil con la librería [dias-habiles-fiscales](https://github.com/Cumplida/dias-habiles-fiscales) en modo declaración
(CFF, artículo 12: las vacaciones del SAT son hábiles para declarar y pagar). Todas las del SAT quedan marcadas
«sujeta a la regla 2.1.6 de 2027» porque esa regla, que declara los días inhábiles del SAT, aún no se publica; la DIOT
va con el día 17 de la LIVA y queda sujeta además a la regla 4.5.1. La PTU se cuenta en días naturales (LFT, artículo
122) y no se corre. No incluye días adicionales por el sexto dígito del RFC: no se encontró vigente la disposición que
los otorgue para 2027.

Calendarios para suscribirse (se actualizan solos si se corrige una fecha):
[general](https://cumplida.github.io/datos-fiscales-mx/calendario/general.ics),
[personas morales](https://cumplida.github.io/datos-fiscales-mx/calendario/personas-morales.ics),
[personas físicas](https://cumplida.github.io/datos-fiscales-mx/calendario/personas-fisicas.ics),
[RESICO](https://cumplida.github.io/datos-fiscales-mx/calendario/resico.ics) y
[patrones](https://cumplida.github.io/datos-fiscales-mx/calendario/patrones.ics).

### Cómo se arma

Todo sale de scripts en [`herramientas/`](herramientas), en este orden:

```bash
python3 herramientas/actualizar_datos.py   # lee el DOF (Anexo 8 y tipo de cambio) y escribe datos/
python3 herramientas/calendario.py         # calendario/ y docs/calendario/*.ics
python3 herramientas/esquemas.py           # sólo si un conjunto cambió de forma
python3 herramientas/libro.py              # docs/descargas/tablas-fiscales-2026-2027.xlsx (openpyxl)
python3 herramientas/pagina.py             # docs/: páginas, copias de descarga, PNG y PDF (Chromium sin interfaz)
python -m unittest discover -s pruebas -v  # pruebas (jsonschema y openpyxl); las corre también GitHub Actions
```

Las pruebas revisan que cada JSON valide contra su esquema, que cada tarifa sea continua (el límite superior de un
renglón más un centavo es el inferior del siguiente) y que su cuota fija cuadre con el renglón anterior, que ninguna
fecha del SAT caiga en sábado, domingo o día de descanso del CFF 12 (con un cálculo propio, independiente de la
librería), que los `.ics` traigan las mismas fechas que el JSON y que el Excel diga lo mismo que los JSON.

## Cómo se verificó

- **Plan Maestro 2026:** el texto de cada conducta se cotejó contra el PDF publicado por el SAT; el `sha256` del PDF
  consultado va en el JSON.
- **INPC:** cada mes lleva la nota del DOF en que se publicó.
- **Recargos:** la tasa de cada ejercicio se cotejó contra el texto del artículo de la Ley de Ingresos de ese año
  (fracción I), leído en la [Biblioteca fiscal de Cumplida](https://github.com/Cumplida/biblioteca-fiscal-mcp).
- **RESICO:** la tabla de 2022 a 2026 se cotejó contra el texto del artículo 113-E de la LISR vigente del 1 de enero
  de 2022 al 31 de diciembre de 2026; las tablas mensual y anual de 2027, contra el decreto publicado en el DOF el 13 de
  noviembre de 2026 (113-E, TABLA MENSUAL, y 113-F, TABLA ANUAL).
- **Tarifas del ISR:** se leen del HTML del DOF del Anexo 8 de la RMF para 2026 con `herramientas/actualizar_datos.py`
  (cada tabla se reconoce por el texto con que el DOF la abre) y se prueban sus cuentas.
- **UMA, salarios mínimos y subsidio para el empleo:** contra la nota del DOF de cada uno y el texto leído en la
  Biblioteca fiscal (rubro Tercero de la resolución de la CONASAMI; artículo Segundo y transitorio Segundo del decreto
  del subsidio). El monto del subsidio es la cuenta UMA mensual × porcentaje que el decreto ordena.
- **Cuotas del IMSS:** contra los artículos 25, 106, 107, 147, 168 y 211 de la LSS y 29 de la Ley del INFONAVIT en la
  Biblioteca fiscal; la cuota fija de 20.40 % y el excedente de 1.10 % y 0.40 % resultan del artículo Décimo Noveno
  transitorio de la LSS (texto vigente de la Cámara de Diputados); la cuota patronal de cesantía y vejez de 2026 y 2027,
  de la tabla del artículo Segundo transitorio del decreto de 2020, publicada como imagen en el DOF.
- **Tipo de cambio:** de los indicadores del DOF, cada día de publicación.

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

Fuentes consultadas el 1 de diciembre de 2026 (tablas 2026-2027 y calendario):

- **LISR, artículos 96 y 152** y **Anexo 8 de la RMF para 2026:** tarifas del ISR; **113-E y 113-F:** RESICO (con la
  reforma del DOF del 13 de noviembre de 2026).
- **Ley para Determinar el Valor de la UMA, artículo 5;** **LFT, artículo 94;** **Decreto que otorga el subsidio para
  el empleo,** artículo Segundo (DOF del 31 de diciembre de 2025).
- **CFF, artículos 12 y 20;** **LISR, artículos 14, 76, 76-A, 96, 106, 113-E, 113-F, 116 y 150;** **LIVA, artículos 5-D
  y 32;** **CFF, artículos 32-A y 32-H;** **LFT, artículo 122;** **RMF para 2026, reglas 2.1.6 y 4.5.1.**
- **Ley del Seguro Social,** artículos 25, 39, 73, 74, 106, 107, 147, 168 y 211, y transitorios citados; **Ley del
  INFONAVIT,** artículo 29.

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

Cada archivo lleva su fecha de consulta; la más reciente, **2026-12-01**. Si encuentra una diferencia contra la fuente oficial, abra un *issue*
con la plantilla «Error en un texto legal o en un dato» y la liga a la publicación oficial, o escriba a
soporte@cumplida.com. Cómo contribuir: [`CONTRIBUTING.md`](CONTRIBUTING.md). Soporte: [`SUPPORT.md`](SUPPORT.md).

## English summary

Open Mexican tax datasets (JSON and CSV) from official sources: SAT audit criteria (Plan Maestro 2026), monthly INPC
(consumer price index, July 2018 – October 2026), late-payment surcharge rates (2022–2027) and the RESICO individual
tax tables (2022–2027), plus the 2026 income tax rate tables (Annex 8: daily, weekly, ten-day, fortnightly, monthly
and annual), employment subsidy, UMA, minimum wages, IMSS social security contributions (2026–2027), the DOF exchange
rate, and a 2027 tax calendar (JSON, CSV, iCalendar and PDF). Values not yet published for 2027 are listed as pending,
never estimated. An Excel workbook and a web page for non-programmers live at
https://cumplida.github.io/datos-fiscales-mx/. Each record carries its official source, its publication date and the
consultation date.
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
| [calculadoras-de-nomina-mx](https://github.com/Cumplida/calculadoras-de-nomina-mx) | Calculadoras de nómina en línea y biblioteca de JavaScript y Python: ISR de sueldos con subsidio, aguinaldo, prima vacacional, PTU, finiquito y liquidación, y cuotas del IMSS e INFONAVIT. | Contadores y fiscalistas · Quienes programan |
| [herramientas-fiscales-mcp](https://github.com/Cumplida/herramientas-fiscales-mcp) | Servidor MCP local para su asistente de inteligencia artificial: valida RFC y CURP, cuenta plazos en días hábiles, calcula recargos, lee CFDI, cruza el 69-B y calcula ISR de sueldos, aguinaldo y finiquito, con su fundamento. | Asistentes de inteligencia artificial |
| [skills-fiscales-mx](https://github.com/Cumplida/skills-fiscales-mx) | Skills para Claude: consulta de ley fiscal con la versión vigente a la fecha del hecho, explicar un CFDI, contar un plazo fiscal y revisar proveedores en el 69-B. | Asistentes de inteligencia artificial |
| [listas-69b-mx](https://github.com/Cumplida/listas-69b-mx) | Las listas de los artículos 69 y 69-B del CFF publicadas por el SAT, normalizadas y con historial. | Contadores y fiscalistas · Quienes programan |
| [cfdi-lector](https://github.com/Cumplida/cfdi-lector) | Lee CFDI 4.0 y 3.3 (ingreso, egreso, traslado, pago y nómina) con sus complementos y los entrega como datos. JavaScript, Python y línea de comandos. | Quienes programan |
| [xml-a-excel](https://github.com/Cumplida/xml-a-excel) | Convierte los XML de sus CFDI, sueltos o en ZIP, a un Excel con comprobantes, conceptos, pagos, nómina y resumen por mes. En su navegador, sin subir nada. | Contadores y fiscalistas |
| [plantillas-fiscales-mx](https://github.com/Cumplida/plantillas-fiscales-mx) | Plantillas de Excel y formatos de Word para contadores: control de cartera, recargos, plazos en días hábiles, IVA mensual, ISR de sueldos y validación de RFC, sin macros y con su fundamento. | Contadores y fiscalistas |

<sub>© 2026 Cumplida · Zapopan, Jalisco, México · Licencia de este repositorio: [CC BY 4.0](LICENSE) · No constituye asesoría fiscal ni legal.</sub>
<!-- /cumplida:pie -->
