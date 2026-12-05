# SPEC.md

## 1. Problema
Una persona que vive de su sueldo no sabe en qué se le va la plata ni si está ahorrando lo suficiente, porque lo lleva en la cabeza o en notas del celular. Necesita una app sencilla para registrar ingresos y gastos por categoría y ver cada mes si cumple la regla 50/30/20 y cuántos meses cubre su colchón de emergencia.

## 2. Usuarios
Una sola persona que usa la app desde su computador (la app debe verse bien también en celular). No hay usuarios ni contraseñas.

## 3. Historias de usuario
1. Como usuario quiero registrar un ingreso o gasto a mano con fecha, descripción, valor y categoría para tener control de mi plata.
2. Como usuario quiero importar un extracto bancario en CSV para cargar varios movimientos de una vez y dejarlos por clasificar hasta asignarles categoría.
3. Como usuario quiero ver el resumen del mes con la regla 50/30/20 y los meses de colchón para saber si mi plata está sana.

## 4. Criterios de aceptación

Historia 1 — registrar movimiento a mano
1.1 CUANDO el usuario completa fecha, descripción, valor y categoría y hace clic en "Guardar movimiento" EL SISTEMA DEBE mostrar el movimiento en la lista y actualizar el resumen del mes.
1.2 SI el usuario deja el valor vacío o escribe un valor menor o igual a cero ENTONCES EL SISTEMA DEBE mostrar un mensaje de error y no guardar el movimiento.
1.3 CUANDO el usuario elige una categoría válida (ingresos, esenciales, disfrute, ahorro, colchón, renta fija, renta variable o imprevistos) EL SISTEMA DEBE guardar el movimiento con esa categoría.

Historia 2 — importar extracto CSV
2.1 CUANDO el usuario sube un archivo CSV con separador punto y coma y columnas fecha, descripcion, valor y saldo y hace clic en "Importar" EL SISTEMA DEBE mostrar los movimientos cargados en la lista.
2.2 SI el archivo no tiene las columnas requeridas o no usa punto y coma como separador ENTONCES EL SISTEMA DEBE mostrar un mensaje de error y no importar nada.
2.3 CUANDO un gasto importado no tiene categoría asignada EL SISTEMA DEBE mostrarlo como "Por clasificar" hasta que el usuario le asigne una categoría.

Historia 3 — resumen del mes (50/30/20 y colchón)
3.1 CUANDO el usuario abre el resumen del mes EL SISTEMA DEBE mostrar el ingreso total, los gastos por categoría y el porcentaje de esenciales, disfrute y ahorro e inversión frente al ingreso del mes.
3.2 CUANDO el porcentaje de una categoría supera su límite de la regla 50/30/20 (esenciales > 50 %, disfrute > 30 %, ahorro e inversión < 20 %) EL SISTEMA DEBE mostrar el semáforo de esa categoría en rojo y si no lo supera en verde.
3.3 CUANDO el usuario consulta el resumen EL SISTEMA DEBE mostrar cuántos meses de gastos esenciales cubre el colchón (ahorro en categoría colchón dividido entre gastos esenciales mensuales promedio).

## 5. Alcance
Entra en la versión 1:
- Registro manual de movimientos (ingreso o gasto) con fecha, descripción, valor y categoría.
- Importación de extracto bancario en CSV (punto y coma, columnas fecha, descripcion, valor, saldo; gastos en negativo; quedan "por clasificar").
- Página de inicio: resumen del mes con ingreso total, gastos por categoría, regla 50/30/20 con semáforo verde/rojo por categoría y meses de colchón.
- Una sola persona, sin usuarios ni contraseñas, app web local en Flask/SQLite, datos en pesos colombianos (COP), no usa IA.
- Los datos persisten en SQLite (datos.db) y se ven al volver a abrir la app.

No entra en la versión 1:
- Usuarios y contraseñas, pagos o transferencias de plata real, conexión automática con bancos.
- Recomendaciones de inversión, múltiples cuentas (ahorro, corriente, billetera), reportes anuales o comparativos entre meses.
- Presupuestos mensuales fijos con alertas, notificaciones por correo o celular, varios dispositivos.
- Editar o eliminar movimientos ya registrados (a confirmar con el equipo).

## 6. Datos
Tabla `movimientos` en SQLite (`datos.db`, se crea sola al arrancar si no existe):
- id: entero, clave primaria, autoincremental.
- fecha: texto (formato YYYY-MM-DD).
- descripcion: texto.
- valor: entero (COP; positivo para ingreso, negativo para gasto, como viene en el CSV).
- tipo: texto ("ingreso" o "gasto").
- categoria: texto ("ingresos", "esenciales", "disfrute", "ahorro", "colchón", "renta fija", "renta variable", "imprevistos", "Por clasificar").

Solo models/datos.py usa sqlite3. Los cálculos y validaciones del negocio van en models/reglas.py (porcentajes 50/30/20, semáforo, balance del mes, meses de colchón = 3 a 6 meses de gastos esenciales).

## 7. Definición de terminado
- Todos los criterios de aceptación cumplen y se verifican haciendo clic en el navegador.
- Los datos se guardan en SQLite y siguen ahí al cerrar la app y volver a abrirla.
- La app arranca sin errores con `python app.py` y se abre en http://localhost:5000.

## 8. Preguntas abiertas
1. ¿El valor de un movimiento se almacena siempre positivo y se indica el signo con el tipo (ingreso/gasto), o se almacena con signo (negativo para gasto) como viene en el CSV?
2. ¿Desde dónde se clasifica un movimiento "por clasificar": desde la lista de movimientos o desde una pantalla dedicada?
3. ¿El mes del resumen se fija al mes actual o puede el usuario elegir otro mes?
4. ¿El colchón se calcula solo con la categoría "colchón" o también cuenta el ahorro general?
5. ¿Se necesita una pantalla para editar o eliminar un movimiento ya registrado?

---

Resumen (5 líneas):
Esta app web ayuda a una persona que vive de su sueldo a registrar ingresos y gastos por categoría y ver cada mes si su plata está sana. Sigue la regla 50/30/20: esenciales hasta 50 %, disfrute hasta 30 %, ahorro e inversión al menos 20 %, con semáforo verde o rojo por categoría. Calcula cuántos meses de gastos esenciales cubre el colchón de emergencia (3 a 6 meses). Permite registrar movimientos a mano o importar un extracto CSV del banco (punto y coma, gastos en negativo, quedan por clasificar). No lleva usuarios ni contraseñas, no maneja plata real, no usa IA y no da recomendaciones de inversión.

Preguntas abiertas (para el equipo humano):
1. ¿El valor se almacena siempre positivo con tipo ingreso/gasto, o con signo negativo para gasto como en el CSV?
2. ¿Desde dónde se clasifica un movimiento "por clasificar": lista de movimientos o pantalla dedicada?
3. ¿El resumen se fija al mes actual o puede elegirse otro mes?
4. ¿El colchón se calcula solo con la categoría "colchón" o también con el ahorro general?
5. ¿Se necesita editar o eliminar movimientos ya registrados?