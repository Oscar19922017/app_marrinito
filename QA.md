# Reporte del tester: historias 1 y 3

Revisé solo lo que está en el código. No ejecuté la app ni edité archivos. Los pasos de navegador son para que una persona los compruebe.

## Criterios de la historia 1

**1.1** Resultado: **CUMPLE** (con observación).
- Evidencia:
  - `controllers/movimientos.py`, función `movimientos()`: si no hay errores, llama a `datos.insertar_movimiento(...)` y redirige a `/movimientos`. La lista sale de `datos.obtener_movimientos()` y se muestra en la tabla de `templates/movimientos.html`.
  - `controllers/resumen.py`, función `resumen()`: en cada visita a `/` consulta la base de datos de nuevo. Por eso el resumen refleja el movimiento nuevo.
  - `templates/base.html`: el enlace "Resumen del mes" apunta a `/`, y esa ruta ya existe.
- Observación: el resumen solo cambia si la fecha del movimiento es del mes actual. El resumen siempre muestra el mes en curso.
- Pasos:
  1. Ejecutar `python app.py` y abrir http://localhost:5000/movimientos.
  2. Anotar en "Resumen del mes" (la pestaña de inicio) el ingreso total actual.
  3. Volver a /movimientos. Poner fecha de hoy (del mes actual), descripción "Sueldo prueba", valor 1000, tipo "Ingreso", categoría "ingresos". Hacer clic en "Guardar movimiento".
  4. Comprobar que la fila aparece en la lista de "Movimientos registrados".
  5. Hacer clic en "Resumen del mes". Comprobar que el ingreso total subió en 1000 COP.

**1.2** Resultado: **CUMPLE**.
- Evidencia:
  - `models/reglas.py`, función `validar_valor()`: rechaza vacío ("El valor es obligatorio.") y valor menor o igual a cero ("El valor debe ser mayor a cero.").
  - `controllers/movimientos.py`, función `movimientos()`: si `errores` no está vacía, no llama a `insertar_movimiento` y vuelve a mostrar la página con el mensaje.
  - `templates/movimientos.html`: bloque `alerta--error` con "No se pudo guardar el movimiento." y el texto del error.
- Pasos:
  1. Abrir http://localhost:5000/movimientos. Dejar el valor vacío y hacer clic en "Guardar movimiento".
  2. Ver el mensaje rojo "El valor es obligatorio." y comprobar que la lista no cambió.
  3. Escribir 0 y guardar. Ver "El valor debe ser mayor a cero.".
  4. Escribir -5 y guardar. Ver el mismo mensaje y ninguna fila nueva.

**1.3** Resultado: **CUMPLE**.
- Evidencia:
  - `models/reglas.py`, constante `CATEGORIAS_MANUALES`: tiene las 8 categorías del criterio. "Por clasificar" no está.
  - `models/reglas.py`, función `validar_categoria()`: solo acepta esas 8.
  - `templates/movimientos.html`: el selector "Categoría" recorre `categorias` (que viene de `CATEGORIAS_MANUALES`).
  - `models/datos.py`, función `insertar_movimiento()`: guarda la categoría tal como llega.
- Pasos:
  1. Abrir http://localhost:5000/movimientos. Revisar que el selector "Categoría" tenga 8 opciones y no tenga "Por clasificar".
  2. Para cada una de las 8, guardar un movimiento de prueba con valor 100 y tipo "Gasto".
  3. Comprobar que cada fila muestra la categoría elegida.
  4. Detener la app (Ctrl+C), volver a ejecutar `python app.py` y recargar. Las filas deben seguir ahí.

## Criterios de la historia 3

**3.1** Resultado: **CUMPLE** (con defecto alto D1 que afecta las cifras).
- Evidencia:
  - `controllers/resumen.py`, función `resumen()`: pide los totales a `models/datos.py` y los pasa a `reglas.calcular_resumen_mes`.
  - `models/reglas.py`, función `calcular_resumen_mes()`: devuelve `ingreso_total`, `gastos_por_categoria` (solo filas de tipo "gasto", en `gastos_por_categoria()`) y los porcentajes de esenciales, disfrute y ahorro e inversión.
  - `templates/resumen.html`: muestra `resumen.ingreso_total`, la tabla de `resumen.gastos_por_categoria` y el macro `tarjeta_regla` con `regla.porcentaje`.
- Pasos:
  1. Abrir http://localhost:5000/ (con movimientos del mes actual). Ver "Ingreso total del mes", la tabla "Gastos por categoría" y las tres tarjetas de porcentaje.
  2. Registrar ingreso 2500000 (tipo Ingreso, categoría ingresos) y gasto 1100000 (tipo Gasto, categoría esenciales), ambos con fecha del mes actual.
  3. Volver a "/". Ver ingreso total 2500000 COP, esenciales en la tabla y el porcentaje de esenciales en 44.0 %.

**3.2** Resultado: **CUMPLE** (con observación sobre el caso sin ingreso).
- Evidencia:
  - `models/reglas.py`, función `calcular_semaforo()`: para "maximo" (esenciales, disfrute) devuelve rojo si la parte supera el límite. Para "minimo" (ahorro e inversión) devuelve rojo si queda por debajo. En otro caso devuelve verde. Compara con enteros.
  - `models/reglas.py`, función `calcular_resumen_mes()`: usa límites 50, 30 y 20 (constantes `LIMITE_*`).
  - `templates/resumen.html`, macro `tarjeta_regla`: muestra "Verde" con la clase `etiqueta--ingreso` o "Rojo" con `etiqueta--gasto`.
- Observación: sin ingreso en el mes no hay semáforo. La plantilla muestra "Sin ingreso este mes" en gris. SPEC no dice qué hacer en ese caso.
- Pasos (sobre el mes actual):
  1. Registrar ingreso 2500000 (ingresos).
  2. Registrar disfrute 800000 (Gasto). Su porcentaje es 32.0 % y el semáforo debe ser **Rojo**.
  3. Registrar ahorro 300000 (Gasto, categoría ahorro). Su porcentaje es 12.0 % y el semáforo debe ser **Rojo** (queda por debajo de 20 %).
  4. Registrar esenciales 1100000 (Gasto). Su porcentaje es 44.0 % y el semáforo debe ser **Verde**.
  5. Abrir "/" y comprobar los tres colores.
  6. Para comprobar el verde de ahorro, registrar otro ahorro de 300000: el total queda en 600000 (24 %) y el semáforo pasa a **Verde**.

**3.3** Resultado: **CUMPLE** (según la decisión aprobada sobre el colchón).
- Evidencia:
  - `models/datos.py`, función `sumar_categoria_por_mes()`: suma "esenciales" mes a mes en todo el historial.
  - `models/reglas.py`, funciones `promedio_mensual()` y `calcular_meses_colchon()`: colchón del mes dividido entre el promedio de esenciales. Devuelve 0.0 si no hay datos.
  - `templates/resumen.html`, tarjeta "Colchón de emergencia": muestra `resumen.colchon.total_mes`, `promedio_esenciales` y `meses`.
- Pasos:
  1. Con el historial vacío de esenciales, registrar en el mes actual una sola categoría "esenciales" de 1100000 (Gasto).
  2. Registrar en el mes actual categoría "colchón" de 3300000 (tipo Gasto).
  3. Abrir "/". En la tarjeta "Colchón de emergencia" debe verse "Meses de colchón: 3.0 meses".

## Reglas de AGENTS.md

- **Solo `models/datos.py` usa sqlite3: CUMPLE.** Búsqueda en el código: `import sqlite3`, `sqlite3.connect` y `sqlite3.Row` solo están en `models/datos.py`. En `reglas.py` y en el docstring de `datos.py` solo hay texto que dice "no usa sqlite3".
- **Controladores sin SQL: CUMPLE.** Ninguna sentencia SQL en `controllers/`. Lo único que coincide con la búsqueda es la llamada `datos.insertar_movimiento(`.
- **Controladores sin cálculos del negocio: CUMPLE, con observación.** `controllers/movimientos.py` hace `int(valores["valor"])` (conversión). `controllers/resumen.py` toma `date.today()` para elegir el mes. Ambos son orquestación. Los cálculos están en `reglas.py`.
- **Plantillas sin cálculos: NO CUMPLE (leve).** En `templates/resumen.html` hay `{% set sin_ingreso = resumen.ingreso_total == 0 %}`: es una decisión del negocio dentro de la plantilla. En `templates/movimientos.html` el signo "+/-" y la etiqueta salen del campo `tipo`. Es presentación, pero debería venir de `reglas.py`.
- **Nada fuera de SPEC.md: NO CUMPLE (leve).** Ver defecto 8.

## Resumen

- Criterios que **cumplen**: 6 de 6 (1.1, 1.2, 1.3, 3.1, 3.2, 3.3).
- Criterios que **no cumplen**: 0.
- Ninguno quedó en "no se puede comprobar leyendo el código".
- Estas cifras no son confiables mientras no se corrija el defecto D1.

## Observaciones (no son defectos)

- El valor se guarda siempre positivo, con el campo `tipo`. Es la recomendación aprobada para la pregunta abierta 1. Pero SPEC §6 todavía dice "negativo para gasto" y eso debe quedar actualizado en SPEC, con aprobación del equipo.
- El colchón usa solo el total de la categoría "colchón" del mes, y el promedio de esenciales del historial, como se aprobó.
- En la regla 50/30/20, "ahorro e inversión" suma ahorro, renta fija y renta variable, como se aprobó.

## Defectos, del más grave al menos grave

1. **Alto. Los totales ignoran el tipo.** `reglas.total_de_categoria()` suma sin mirar `tipo`. `datos.sumar_categoria_por_mes()` tampoco filtra por tipo. El formulario permite guardar un "Ingreso" con categoría "esenciales", "ahorro" o "colchón". Ese ingreso aumenta el porcentaje de gasto, el semáforo y los meses de colchón. Afecta 3.1, 3.2 y 3.3. Se corrige filtrando por `tipo == "gasto"` en esas sumas, o validando la combinación tipo/categoría en `reglas.py`. Esto requiere decisión del equipo.
2. **Medio. Lógica de negocio en la plantilla.** `templates/resumen.html` define `sin_ingreso`. Viola AGENTS.md ("las plantillas solo muestran lo que reciben"). Debe calcularlo `reglas.py` y pasarlo en el diccionario.
3. **Medio. Caso sin ingreso sin definir.** Sin ingreso, la tarjeta no muestra verde ni rojo. SPEC 3.2 exige uno de los dos colores. Necesita decisión del equipo (¿rojo si hay gastos?).
4. **Bajo. Ruta relativa de la base.** `models/datos.py`, constante `BASE_DE_DATOS = "datos.db"`. Si se ejecuta `app.py` desde otra carpeta, la base se crea en otro lugar.
5. **Bajo. Conexiones sin cerrar.** `models/datos.py`, función `_conectar()` y todas las funciones que usan `with _conectar() as conexion:`. El `with` confirma la transacción pero no cierra la conexión. Conviene usar `contextlib.closing`.
6. **Bajo. Constantes duplicadas y valor mínimo distinto.** `TIPOS_VALIDOS` está en `datos.py` y en `reglas.py`. `CATEGORIAS_VALIDAS` (datos.py) y `CATEGORIAS_MANUALES` (reglas.py) pueden divergir. Además, `templates/movimientos.html` tiene `min="0"` en el campo valor, pero la regla es mayor a cero. El servidor igual lo rechaza.
7. **Bajo. `QA.md` anterior desactualizado.** Decía que 1.1 "NO CUMPLE" porque no existía `/`. Este reporte lo reemplaza.
8. **Leve. Archivos fuera de SPEC y faltantes.** Hay `datos_prueba.db`, `Insumos/extractos-...zip` y carpetas `__pycache__`. AGENTS.md dice que el kit de diseño incluye `DISEÑO.md`, y ese archivo no está en la carpeta. Además, `BITACORA.md` dice que T4 creó `templates/base.html` y `static/estilos.css`, que son del kit y no deberían crearse en la tarea.
9. **Leve. Plantilla con decisiones de presentación.** `templates/movimientos.html` decide el signo y la etiqueta según `tipo`. No calcula montos, pero debería venir preparado desde `reglas.py`.

---

# Revisión de la historia 2 (importar extracto CSV)

Revisado con el cliente de pruebas de Flask y llamadas directas a `importar_csv_movimientos`, con una base temporal. No se abrió el navegador: los pasos de clic son para que una persona los haga.

**Incidente del tester:** durante una prueba se creó un `datos.db` en la carpeta del proyecto con 3 filas de prueba. El tester lo borró; ahora no existe. No tocó otros archivos.

## Criterios

**2.1 — CUMPLE.**
- Evidencia: `controllers/movimientos.py`, ruta `POST /movimientos/importar` (líneas 85-102), redirige a `/movimientos` si sale bien. `models/datos.py`, `importar_csv_movimientos` (líneas 260-347): lee con `delimiter=";"`, valida columnas y guarda con tipo por signo y categoría "Por clasificar". `templates/movimientos.html`, bloque de importación (líneas 14-33).
- Prueba: un CSV de dos filas dio 302 y las filas aparecieron en la lista.
- Pasos: crear `prueba.csv` con `fecha;descripcion;valor;saldo`, `2026-12-01;Sueldo diciembre;2500000;2500000` y `2026-12-03;Mercado;-150000;2350000`. Ejecutar `python app.py`, abrir http://localhost:5000/movimientos, elegir el archivo y hacer clic en "Importar". Deben verse "Sueldo diciembre" (+2500000, Ingreso) y "Mercado" (-150000, Gasto), ambos en "Por clasificar".

**2.2 — NO CUMPLE.**
- Lo que sí cumple: `models/reglas.py`, `validar_archivo_importacion`, y `models/datos.py` rechazan archivos sin ";" y sin columnas requeridas. El error se muestra en la página. Probado: una coma da "El archivo debe usar punto y coma (;)"; sin saldo da "Faltan columnas: saldo"; un decimal da "Fila 3: el valor no es válido". En todos los casos la base no cambió.
- Fallo: `models/datos.py`, línea 281, usa `csv.reader`, y solo se captura `ErrorImportacion` en el controlador (línea 100). Un archivo binario lanza `csv.Error: new-line character seen in unquoted field`, y un campo de más de 131072 caracteres lanza `field larger than field limit`. En la web, eso da error 500 y no un mensaje.
- Pasos: crear `coma.csv` con `fecha,descripcion,valor,saldo` y una fila, subirlo y ver el recuadro rojo con el mensaje de punto y coma. Luego subir un `.xlsx` renombrado a `.csv`: el resultado esperado es un mensaje en la página; el real, según el código, es error 500.

**2.3 — CUMPLE.**
- Evidencia: `models/datos.py`, la importación guarda "Por clasificar" (línea 326); `asignar_categoria_movimiento` (líneas 350-373) solo cambia filas que siguen en "Por clasificar"; `controllers/movimientos.py`, ruta `POST /movimientos/clasificar` (líneas 105-125); `templates/movimientos.html`, líneas 116-127, muestra el selector solo para "Por clasificar".
- Prueba: asignar "disfrute" devolvió 302; repetir la misma acción dio "El movimiento no existe o ya tiene categoría".
- Pasos: con los movimientos de 2.1, en la fila "Mercado" elegir "esenciales" y hacer clic en "Asignar". La fila debe mostrar "esenciales" y el selector debe desaparecer.

## Atomicidad

Cumple. Se valida todo el archivo en memoria y después se hace un solo `executemany` con commit. Si falla, hace rollback. Probado: tras un archivo con un decimal en la fila 3, la base quedó con las mismas 3 filas de la importación buena.

## Reglas de AGENTS.md

- **Solo `models/datos.py` usa sqlite3: CUMPLE.**
- **Controladores sin SQL ni cálculos del negocio: CUMPLE, con observaciones menores** (conversión a `int` y elección de mensaje).
- **Plantillas sin cálculos: CUMPLE, con observación.** `templates/resumen.html`, línea 36: `sin_ingreso = resumen.ingreso_total == 0`.
- **Validaciones del negocio en `models/reglas.py`: NO CUMPLE.** Las reglas del CSV están en `models/datos.py`: formato de fecha (`_leer_fecha_csv`, líneas 236-246), valor entero (`_leer_valor_csv`, líneas 249-257), descripción vacía (líneas 314-316), valor cero (líneas 318-322) y tipo por signo (línea 324).

## Historias 1 y 3

- **Historia 1: intacta.** Un POST con valor 0 devuelve "El valor debe ser mayor a cero".
- **Historia 3: intacta.** `GET /` devuelve 200.

## Resumen

- Criterios que cumplen: **2 de 3** (2.1 y 2.3).
- Criterios que no cumplen: **1 de 3** (2.2).

## Defectos de la historia 2, del más grave al menos grave

1. **Grave (2.2):** un archivo que no es CSV provoca error 500 en vez de un mensaje. Corrección sugerida: capturar `csv.Error` en `models/datos.py` y lanzar `ErrorImportacion`.
2. **Medio (AGENTS.md):** las validaciones de fecha, valor, descripción y tipo del CSV están en `models/datos.py`, no en `models/reglas.py`.
3. **Bajo:** `_leer_valor_csv` acepta `-1,500` como -1500. En formato colombiano la coma es decimal; hay que confirmarlo con el equipo.
4. **Bajo:** listas de categorías y tipos duplicadas en `datos.py` y `reglas.py`.
5. **Bajo:** `templates/resumen.html` decide "sin ingreso" en la plantilla.
