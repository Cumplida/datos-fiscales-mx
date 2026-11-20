# Datos fiscales de México · datos abiertos de Cumplida

Conjuntos de datos fiscales de fuente oficial, en **JSON** y **CSV**, listos para usar en una hoja de cálculo, un
programa o un modelo. Cada registro lleva su `fuente`, su `url` oficial y su `fecha_de_publicacion`; la
`fecha_de_consulta` va en cada fila del CSV y en la cabecera del JSON.

*Open Mexican tax datasets (JSON and CSV) from official sources: SAT audit criteria (Plan Maestro 2026), monthly
INPC, surcharge rates and the RESICO individual tax table. Each record carries its official source and dates.*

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

### Cómo se verificó

- **Plan Maestro 2026:** el texto de cada conducta se cotejó contra el PDF publicado por el SAT; el `sha256` del PDF
  consultado va en el JSON.
- **INPC:** cada mes lleva la nota del DOF en que se publicó.
- **Recargos:** la tasa de cada ejercicio se cotejó contra el texto del artículo de la Ley de Ingresos de ese año
  (fracción I), leído en la [Biblioteca fiscal de Cumplida](https://github.com/Cumplida/biblioteca-fiscal-mcp).
- **RESICO:** la tabla se cotejó contra el texto del artículo 113-E de la LISR vigente del 1 de enero de 2022 al 31 de
  diciembre de 2026.

### Lo que no incluye

No es asesoría fiscal ni legal. Para aplicar una tasa o un índice a un caso, consulte la disposición vigente en la fecha
del hecho; la [Biblioteca fiscal de Cumplida](https://github.com/Cumplida/biblioteca-fiscal-mcp) la entrega con su cita
formal, sin cuenta. Los cálculos con estos datos están en [cumplida.com/herramientas](https://cumplida.com/herramientas).

## Cómo citar

Licencia [CC BY 4.0](LICENSE): puede copiar, transformar y redistribuir estos datos, también con fines comerciales,
citando a Cumplida y la fuente oficial:

> Cumplida, *datos-fiscales-mx* (consultado el 2026-11-19), https://github.com/Cumplida/datos-fiscales-mx, con datos
> de [fuente oficial del conjunto].

También en [`CITATION.cff`](CITATION.cff).

## Actualización y errores

Fecha de consulta de esta versión: **2026-11-19**. Si encuentra una diferencia contra la fuente oficial, abra un *issue*
con la liga a la publicación oficial o escriba a soporte@cumplida.com.

---

Cumplida · Zapopan, Jalisco, México · [cumplida.com](https://cumplida.com) · hola@cumplida.com
