# Albuminuria en adultos: NHANES 2017-2018 · Dashboard en Power BI

Dashboard descriptivo que explora la **relación albúmina/creatinina en orina (RAC)** en adultos de la encuesta **NHANES 2017-2018**, según **HbA1c**, **edad**, **sexo** y **nivel de ingresos**.

Es mi primer tablero en Power BI. Lo desarrollé como actividad de repaso del curso **Power BI** de **UADE Business School** (21 horas, noviembre de 2026), adaptando la consigna original (ventas de productos) a datos de mi área profesional, la bioquímica clínica.

![Dashboard](img/dashboard.png)

---

## 📌 Preguntas de análisis

| # | Pregunta | Visual |
|---|----------|--------|
| 1 | ¿Cuántos participantes presentan RAC ≥30 mg/g y cómo se distribuyen por categoría KDIGO (A1/A2/A3)? | Tarjetas + columnas |
| 2 | ¿Cómo varía el % con RAC ≥30 mg/g según la categoría de HbA1c? | Columnas |
| 3 | ¿Cómo se distribuye la categoría KDIGO según sexo y grupo de edad? | Barras 100 % apiladas con *small multiples* |
| 4 | ¿Cómo se relacionan la edad y la RAC? | Dispersión (eje Y logarítmico) |
| 5 | ¿Cómo varía el % con RAC ≥30 mg/g según el nivel de ingresos? | Columnas |

**Segmentadores:** grupo de edad, sexo y nivel de ingresos.

---

## 🗂️ Datos

Fuente: [NHANES 2017-2018 – CDC / NCHS](https://wwwn.cdc.gov/nchs/nhanes/continuousnhanes/default.aspx?BeginYear=2017) (datos públicos).

| Tabla | Contenido | Variables utilizadas |
|-------|-----------|----------------------|
| `DEMO_J` | Demográficos | `SEQN` (participante), edad (`RIDAGEYR`), sexo (`RIAGENDR`), relación ingreso familiar/pobreza (`INDFMPIR`) |
| `ALB_CR_J` | Albúmina y creatinina en orina | `SEQN` (participante), albúmina, creatinina, RAC (`URDACT`) |
| `GHB_J` | Hemoglobina glicosilada | `SEQN` (participante), HbA1c (`LBXGH`) |

Los metadatos de las variables originales, tal como se descargaron de NHANES (códigos, unidades y faltantes), están en [`docs/Metadatos_NHANES_Albuminuria.xlsx`](docs/Metadatos_NHANES_Albuminuria.xlsx). Datos descargados el 22/11/2026. Las transformaciones quedaron registradas en Power Query (ver Proceso).

Las tres tablas se vinculan por **`SEQN`** (número de participante), que en Power Query renombré como **`N°Participante`**.

**Población analizada:** adultos ≥18 años con RAC y HbA1c disponibles → **n = 5.169**.

---

## ⚙️ Proceso

### 1. Conversión de archivos (Python)
Los archivos originales están en formato SAS Transport (`.xpt`), que Power BI no puede leer directamente. Por eso usé **Python** (pandas, en VS Code con Jupyter) para leerlos y convertirlos a `.csv` antes de importarlos en Power BI → [`scripts/convertir_xpt_a_csv.py`](scripts/convertir_xpt_a_csv.py).

```python
import pandas as pd

for nombre in ["DEMO_J", "ALB_CR_J", "GHB_J"]:
    df = pd.read_sas(f"{nombre}.xpt", format="xport")
    df.to_csv(f"{nombre}.csv", index=False)
```

### 2. Preparación en Power Query
- Configuración regional **Inglés (EE. UU.)** al importar, para interpretar correctamente los decimales.
- Renombrado de columnas y eliminación de las que no se usaban.
- Filtro de edad **≥18 años**.
- **Combinaciones internas** de `DEMO_J` con `ALB_CR_J` y con `GHB_J`, usadas solo como filtro para quedarse con la intersección de las tres tablas.
- Eliminación de vacíos en RAC y en HbA1c.
- Columnas condicionales:
  - **Sexo:** 1 → Hombre, 2 → Mujer.
  - **Nivel de ingreso** (según `INDFMPIR`): <1,3 Bajo · 1,3-3,49 Medio · ≥3,5 Alto · sin dato.

### 3. Modelo de datos
Esquema en estrella con `DEMO_J` en el centro y relaciones **1:1** por `N°Participante` (`SEQN`) hacia `ALB_CR_J` y `GHB_J`.

### 4. DAX
Columnas calculadas, medidas y consultas de verificación → [`dax/`](dax/).

**Columnas calculadas**
- `GrupoDeEdad`: 18-44 · 45-64 · 65 o más
- `CategoriaDeAlbuminuria(KDIGO)`: A1 (<30) · A2 (30-299) · A3 (≥300 mg/g)
- `CategoriaHbA1c`: <5,7 % · 5,7-6,4 % · ≥6,5 %
- `OrdenIngreso`: columna auxiliar para ordenar el nivel de ingreso (Bajo → Medio → Alto → Sin Datos)

**Medidas**
```DAX
CantidadDeParticipantes = COUNTROWS(DEMO_J)

ParticipantesRAC30 =
CALCULATE([CantidadDeParticipantes], ALB_CR_J[RelacionAlbumina/CreatininaRAC] >= 30)

PorcentajeRAC30 =
// Proporción de participantes con RAC >= 30 mg/g sobre el total
DIVIDE([ParticipantesRAC30], [CantidadDeParticipantes])
```

**Consultas DAX de verificación** (guardadas también en la vista de consultas DAX del `.pbix`): reproducen los resultados del tablero por sexo y grupo de edad, y por nivel de ingreso. La suma de los grupos coincide con el total (5.169 participantes; 703 con RAC ≥30 mg/g).

### 5. Diseño
- Una sola página, leída en patrón Z: indicadores → distribución → comparaciones → observaciones.
- Misma escala (0-40 %) en los gráficos de HbA1c e ingresos, que muestran la misma medida, para no distorsionar la comparación.
- Colores consistentes por categoría KDIGO (A3 en naranja en todos los visuales).
- Atributos preatentivos: línea de referencia en 30 mg/g, "Sin Datos" en gris y la categoría HbA1c ≥6,5 % destacada.
- Escala logarítmica en el gráfico de dispersión, por la amplia dispersión de los valores de RAC.

---

## 📊 Resultados (descriptivos)

- El **13,6 %** de los participantes presentó RAC ≥30 mg/g (703 de 5.169).
- Por categoría KDIGO: **A1 86,4 %** · A2 11,2 % · A3 2,4 %.
- La proporción con RAC ≥30 mg/g fue mayor en la categoría **HbA1c ≥6,5 % (35,3 %)** que en <5,7 % (7,9 %).
- Fue similar en los niveles de ingreso bajo (15,3 %) y medio (15,1 %), y menor en el nivel alto (9,6 %).
- En ambos sexos, la proporción fue mayor en los grupos de mayor edad (hombres: de 5,6 % a 25,1 %; mujeres: de 7,3 % a 23,4 %).

## ⚠️ Limitaciones

- Análisis **descriptivo y transversal**, sin ponderación muestral: los porcentajes describen la muestra, no estiman prevalencias poblacionales.
- No permite establecer **relaciones causales** ni realizar **diagnósticos**. La clasificación KDIGO requiere confirmación en el tiempo, y aquí se usa una única medición.
- No se excluyeron las participantes embarazadas (47 en la población final); el embarazo puede modificar la excreción urinaria de albúmina.

---

## 📁 Estructura del repositorio

```
├── Dashboard_NHANES.pbix        # Archivo de Power BI
├── Dashboard_NHANES.pdf         # Versión estática del tablero
├── docs/
│   └── Metadatos_NHANES_Albuminuria.xlsx   # Metadatos de los datos originales de NHANES
├── scripts/
│   └── convertir_xpt_a_csv.py   # Conversión .xpt → .csv
├── dax/
│   ├── columnas_calculadas.dax
│   ├── medidas.dax
│   └── consultas_verificacion.dax
└── img/
    └── dashboard.png
```

## ▶️ Cómo reproducirlo

1. Descargar `DEMO_J.xpt`, `ALB_CR_J.xpt` y `GHB_J.xpt` desde el sitio de NHANES.
2. Ejecutar `scripts/convertir_xpt_a_csv.py` en la carpeta donde están los archivos.
3. Abrir `Dashboard_NHANES.pbix` en Power BI Desktop y actualizar la ruta de los CSV (**Transformar datos → Configuración de origen de datos**).

---

## 🛠️ Herramientas

Power BI Desktop · Power Query (M) · DAX · Python (pandas)

## 👩‍🔬 Autora

**María Jimena Benito Nacir**, bioquímica.
[LinkedIn](https://www.linkedin.com/in/maria-jimena-benito-nacir)
