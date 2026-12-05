# PLAN.md

Plan de construcción de la app Marranito. Convertido de SPEC.md respetando las capas de AGENTS.md. No se agrega nada que no esté en SPEC.md.

## 1. Archivos

- **app.py**: crea la app de Flask en variable `app`, registra los controladores y crea la base `datos.db` al arrancar si no existe.
- **controllers/movimientos.py**: rutas de `/movimientos` (formulario, guardar movimiento, importar CSV, clasificar "por clasificar").
- **controllers/resumen.py**: ruta `/` con el resumen del mes actual.
- **models/datos.py**: tabla `movimientos`, consultas SQLite (insertar, listar, resumen por mes). Es el único archivo que usa `sqlite3`.
- **models/reglas.py**: validaciones y cálculos del negocio (valor > 0, categoría válida, porcentajes 50/30/20, semáforo, balance, meses de colchón).
- **templates/base.html**: plantilla base del kit de diseño (no se reescribe).
- **templates/movimientos.html**: página `/movimientos` con formulario, importador CSV y lista de movimientos.
- **templates/resumen.html**: página `/` con el resumen del mes, regla 50/30/20 y colchón.
- **static/estilos.css**: apariencia del kit de diseño (no se reescribe).
- **requirements.txt**: solo `flask`.
- **SPEC.md, NEGOCIO.md, AGENTS.md, BITACORA.md**: documentos del proyecto (no son de la app).
- **DISEÑO.md**: referencia del kit de diseño (mencionado en AGENTS.md).

## 2. Datos

Solo se guarda una tabla: `movimientos` en `datos.db`.

**Tabla `movimientos`**
- `id`: entero, clave primaria, autoincremental. Ejemplo: `1`
- `fecha`: texto (YYYY-MM-DD). Ejemplo: `"2026-12-05"`
- `descripcion`: texto. Ejemplo: `"Sueldo diciembre"`
- `valor`: entero COP, siempre positivo. Ejemplo: `2500000`
- `tipo`: texto (`"ingreso"` o `"gasto"`). Ejemplo: `"ingreso"`
- `categoria`: texto (`"ingresos"`, `"esenciales"`, `"disfrute"`, `"ahorro"`, `"colchón"`, `"renta fija"`, `"renta variable"`, `"imprevistos"`, `"Por clasificar"`). Ejemplo: `"ingresos"`

## 3. Tareas

Máximo 12 tareas, agrupadas por historia de usuario. El orden de construcción respeta las capas: datos → backend → frontend.

**Historia 1 — registrar movimiento a mano** (criterios 1.1, 1.2, 1.3; prueba sola al terminar T4)
- [x] T1 (datos): `models/datos.py` — crear tabla `movimientos` y funciones insertar/consultar. Cumple 1.1, 1.3 y persistencia.
- [x] T2 (backend): `models/reglas.py` — validar valor > 0 y categoría válida. Cumple 1.2 y 1.3.
- [x] T3 (backend): `controllers/movimientos.py`, `app.py` — ruta GET/POST `/movimientos` para guardar a mano y listar. Cumple 1.1.
- [x] T4 (frontend): `templates/movimientos.html` — formulario y lista con mensaje de error. Cumple 1.1 y 1.2.

**Historia 2 — importar extracto CSV** (criterios 2.1, 2.2, 2.3)
- [x] T5 (datos): `models/datos.py` — función importar CSV: validar separador punto y coma y columnas, insertar con tipo por signo y categoría "Por clasificar". Cumple 2.1, 2.2, 2.3.
- [x] T6 (backend): `controllers/movimientos.py` — ruta importar CSV. Cumple 2.1, 2.2.
- [x] T7 (frontend): `templates/movimientos.html` — importador CSV y clasificar "Por clasificar" desde la lista. Cumple 2.1, 2.3.

**Historia 3 — resumen del mes** (criterios 3.1, 3.2, 3.3)
- [x] T8 (datos): `models/datos.py` — consultas de resumen del mes actual (ingresos, gastos por categoría, colchón). Cumple 3.1, 3.3.
- [x] T9 (backend): `models/reglas.py` — porcentajes 50/30/20, semáforo verde/rojo, balance, meses de colchón. Cumple 3.1, 3.2, 3.3.
- [x] T10 (backend): `controllers/resumen.py`, `app.py` — ruta `/` resumen del mes actual. Cumple 3.1.
- [x] T11 (frontend): `templates/resumen.html` — mostrar resumen, semáforo y colchón. Cumple 3.1, 3.2, 3.3.

**Transversal**
- [ ] T12 (backend): `app.py`, `requirements.txt` — crear app Flask, registrar rutas, inicializar DB al arrancar, `requirements.txt` solo flask. Cumple definición de terminado (arranca sin errores).

## 4. Decisiones

1. **Valor siempre positivo con campo tipo (ingreso/gasto):** respuesta del equipo. El CSV trae gastos en negativo, pero al importar se normaliza a positivo y se asigna el tipo, así las consultas de gasto se suman por tipo y la regla 50/30/20 queda consistente.
2. **Clasificar "por clasificar" desde la lista, sin editar ni eliminar en v1:** respuesta del equipo y alcance de SPEC. No hay pantalla dedicada ni edición general; solo se asigna categoría a los movimientos "Por clasificar" desde la lista.
3. **Resumen fijo al mes actual y colchón solo con categoría "colchón":** respuestas del equipo. El colchón no incluye el ahorro general, solo la categoría "colchón" dividida entre gastos esenciales mensuales promedio.

---

Lista de tareas en pocas líneas:
T1 datos models/datos.py tabla movimientos; T2 backend models/reglas.py validar valor y categoría; T3 backend controllers/movimientos.py + app.py ruta guardar/listar; T4 frontend templates/movimientos.html formulario y lista; T5 datos models/datos.py importar CSV; T6 backend controllers/movimientos.py ruta importar; T7 frontend templates/movimientos.html importador y clasificar; T8 datos models/datos.py consultas resumen mes; T9 backend models/reglas.py 50/30/20, semáforo, colchón; T10 backend controllers/resumen.py + app.py ruta /; T11 frontend templates/resumen.html resumen; T12 backend app.py + requirements.txt app Flask y DB al arrancar.
