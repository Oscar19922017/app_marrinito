"""Modelo de reglas: validaciones y cálculos del negocio.

Aquí van las reglas de la app (validar valor, categoría, etc.).
No usa sqlite3: para guardar o consultar se llama a models/datos.py.
"""

from datetime import datetime

# Categorías que el usuario puede elegir al registrar a mano (criterio 1.3).
# "Por clasificar" no está aquí: solo se asigna a importados de CSV.
CATEGORIAS_MANUALES = (
    "ingresos",
    "esenciales",
    "disfrute",
    "ahorro",
    "colchón",
    "renta fija",
    "renta variable",
    "imprevistos",
)

TIPOS_VALIDOS = ("ingreso", "gasto")


def validar_fecha(fecha):
    """Valida que la fecha no esté vacía y tenga formato YYYY-MM-DD."""
    if not fecha or not str(fecha).strip():
        return "La fecha es obligatoria."
    try:
        datetime.strptime(str(fecha).strip(), "%Y-%m-%d")
    except ValueError:
        return "La fecha debe tener el formato YYYY-MM-DD."
    return None


def validar_descripcion(descripcion):
    """Valida que la descripción no esté vacía."""
    if not descripcion or not str(descripcion).strip():
        return "La descripción es obligatoria."
    return None


def validar_valor(valor):
    """Valida que el valor exista, sea un entero y sea mayor a cero (criterio 1.2)."""
    if valor is None or str(valor).strip() == "":
        return "El valor es obligatorio."
    try:
        valor_entero = int(str(valor).strip())
    except ValueError:
        return "El valor debe ser un número entero."
    if valor_entero <= 0:
        return "El valor debe ser mayor a cero."
    return None


def validar_tipo(tipo):
    """Valida que el tipo sea ingreso o gasto."""
    if tipo not in TIPOS_VALIDOS:
        return "Tipo inválido: debe ser ingreso o gasto."
    return None


def validar_categoria(categoria):
    """Valida que la categoría sea una de las válidas para registro manual (criterio 1.3)."""
    if categoria not in CATEGORIAS_MANUALES:
        return "Categoría inválida."
    return None


def validar_movimiento(fecha, descripcion, valor, tipo, categoria):
    """Valida todos los campos de un movimiento.

    Devuelve una lista de mensajes de error. Si está vacía, el movimiento es válido.
    """
    errores = []
    for error in (
        validar_fecha(fecha),
        validar_descripcion(descripcion),
        validar_valor(valor),
        validar_tipo(tipo),
        validar_categoria(categoria),
    ):
        if error:
            errores.append(error)
    return errores


def validar_archivo_importacion(nombre_archivo):
    """Valida que el usuario haya elegido un archivo para importar (criterio 2.2).

    Recibe el nombre del archivo subido (puede ser None si no llegó ninguno).
    """
    if not nombre_archivo or not str(nombre_archivo).strip():
        return "Selecciona un archivo CSV para importar."
    return None


def validar_clasificacion(id_movimiento, categoria):
    """Valida los datos para asignar una categoría a un movimiento por clasificar.

    Devuelve una lista de mensajes de error. Si está vacía, es válida (criterio 2.3).
    """
    errores = []
    if not str(id_movimiento or "").strip().isdigit():
        errores.append("El movimiento no es válido.")
    error_categoria = validar_categoria(categoria)
    if error_categoria:
        errores.append(error_categoria)
    return errores


# ---------------------------------------------------------------------------
# Resumen del mes: regla 50/30/20 y meses de colchón (criterios 3.1, 3.2, 3.3).
# Las funciones reciben los totales ya consultados en models/datos.py y no
# hacen SQL. Los valores son enteros COP.
# ---------------------------------------------------------------------------

CATEGORIA_ESENCIALES = "esenciales"
CATEGORIA_DISFRUTE = "disfrute"
CATEGORIA_COLCHON = "colchón"
CATEGORIAS_AHORRO_INVERSION = ("ahorro", "renta fija", "renta variable")

# Límites de la regla 50/30/20, en porcentaje del ingreso del mes.
LIMITE_ESENCIALES = 50  # máximo
LIMITE_DISFRUTE = 30  # máximo
LIMITE_AHORRO_INVERSION = 20  # mínimo


def total_de_categoria(filas, categoria):
    """Suma el total de una categoría, sin importar el tipo.

    Recibe la lista de sumar_por_categoria_del_mes: [{"categoria", "tipo", "total"}].
    """
    return sum(fila["total"] for fila in filas if fila["categoria"] == categoria)


def gastos_por_categoria(filas):
    """Deja solo los gastos por categoría, con claves categoria y total.

    Recibe la lista de sumar_por_categoria_del_mes. Los ingresos no entran.
    """
    return [
        {"categoria": fila["categoria"], "total": fila["total"]}
        for fila in filas
        if fila["tipo"] == "gasto"
    ]


def calcular_porcentaje(parte, ingreso):
    """Porcentaje de una parte frente al ingreso, con un decimal.

    Si el ingreso es 0 devuelve None: no se divide entre cero.
    Ejemplo: calcular_porcentaje(1100000, 2500000) -> 44.0
    """
    if not ingreso:
        return None
    return round(parte * 100 / ingreso, 1)


def calcular_semaforo(parte, ingreso, limite, tipo_limite):
    """Devuelve "verde" o "rojo" según el límite de la regla 50/30/20.

    tipo_limite: "maximo" (esenciales, disfrute) o "minimo" (ahorro e inversión).
    La comparación se hace con enteros para evitar errores de decimales.
    Si el ingreso es 0 devuelve None: no hay semáforo sin ingreso.
    """
    if not ingreso:
        return None
    if tipo_limite == "maximo":
        cumple = parte * 100 <= limite * ingreso
    else:
        cumple = parte * 100 >= limite * ingreso
    return "verde" if cumple else "rojo"


def promedio_mensual(filas_por_mes):
    """Promedio mensual de una categoría.

    Recibe la lista de sumar_categoria_por_mes: [{"mes", "total"}].
    Promedia solo los meses que tienen movimientos. Sin meses, devuelve 0.
    """
    if not filas_por_mes:
        return 0
    return sum(fila["total"] for fila in filas_por_mes) / len(filas_por_mes)


def calcular_meses_colchon(total_colchon_mes, filas_esenciales_por_mes):
    """Meses de gastos esenciales que cubre el colchón.

    = colchón del mes / promedio mensual de esenciales, con un decimal.
    Si no hay meses de esenciales (promedio 0) devuelve 0.0 y no divide.
    Ejemplo: colchón 3300000 y esenciales promedio 1100000 -> 3.0
    """
    promedio = promedio_mensual(filas_esenciales_por_mes)
    if promedio <= 0:
        return 0.0
    return round(total_colchon_mes / promedio, 1)


def calcular_resumen_mes(mes, anio, totales_tipo, filas_categoria_mes, filas_esenciales_historial):
    """Arma el diccionario del resumen del mes para la plantilla resumen.html.

    Recibe:
        mes, anio: enteros del mes que se muestra.
        totales_tipo: {"ingreso": int, "gasto": int} de sumar_por_tipo_del_mes.
        filas_categoria_mes: lista de sumar_por_categoria_del_mes.
        filas_esenciales_historial: lista de sumar_categoria_por_mes("esenciales").

    Devuelve el diccionario con las claves: mes, ingreso_total, gastos_por_categoria,
    reglas (esenciales, disfrute, ahorro_inversion) y colchon.
    """
    ingreso = totales_tipo.get("ingreso", 0)

    esenciales = total_de_categoria(filas_categoria_mes, CATEGORIA_ESENCIALES)
    disfrute = total_de_categoria(filas_categoria_mes, CATEGORIA_DISFRUTE)
    ahorro_inversion = sum(
        total_de_categoria(filas_categoria_mes, categoria)
        for categoria in CATEGORIAS_AHORRO_INVERSION
    )
    colchon_mes = total_de_categoria(filas_categoria_mes, CATEGORIA_COLCHON)
    promedio_esenciales = promedio_mensual(filas_esenciales_historial)

    return {
        "mes": f"{anio:04d}-{mes:02d}",
        "ingreso_total": ingreso,
        "gastos_por_categoria": gastos_por_categoria(filas_categoria_mes),
        "reglas": {
            "esenciales": {
                "total": esenciales,
                "limite": LIMITE_ESENCIALES,
                "porcentaje": calcular_porcentaje(esenciales, ingreso),
                "semaforo": calcular_semaforo(
                    esenciales, ingreso, LIMITE_ESENCIALES, "maximo"
                ),
            },
            "disfrute": {
                "total": disfrute,
                "limite": LIMITE_DISFRUTE,
                "porcentaje": calcular_porcentaje(disfrute, ingreso),
                "semaforo": calcular_semaforo(
                    disfrute, ingreso, LIMITE_DISFRUTE, "maximo"
                ),
            },
            "ahorro_inversion": {
                "total": ahorro_inversion,
                "limite": LIMITE_AHORRO_INVERSION,
                "porcentaje": calcular_porcentaje(ahorro_inversion, ingreso),
                "semaforo": calcular_semaforo(
                    ahorro_inversion, ingreso, LIMITE_AHORRO_INVERSION, "minimo"
                ),
            },
        },
        "colchon": {
            "total_mes": colchon_mes,
            "promedio_esenciales": round(promedio_esenciales),
            "meses": calcular_meses_colchon(colchon_mes, filas_esenciales_historial),
        },
    }
