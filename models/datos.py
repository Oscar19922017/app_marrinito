"""Modelo de datos: tabla movimientos y consultas SQLite.

Es el único archivo de la app que usa sqlite3. Los demás módulos
llaman a estas funciones para guardar y consultar la información.
"""

import csv
import io
import os
import re
import sqlite3
import unicodedata
from datetime import datetime

if os.environ.get("VERCEL"):
    BASE_DE_DATOS = os.path.join("/tmp", "datos.db")
else:
    BASE_DE_DATOS = "datos.db"

COLUMNAS_CSV = ("fecha", "descripcion", "valor", "saldo")

CATEGORIA_POR_CLASIFICAR = "Por clasificar"

CATEGORIAS_VALIDAS = (
    "ingresos",
    "esenciales",
    "disfrute",
    "ahorro",
    "colchón",
    "renta fija",
    "renta variable",
    "imprevistos",
    "Por clasificar",
)

TIPOS_VALIDOS = ("ingreso", "gasto")


def _conectar():
    """Abre una conexión a SQLite y devuelve filas como diccionarios."""
    conexion = sqlite3.connect(BASE_DE_DATOS)
    conexion.row_factory = sqlite3.Row
    return conexion


def crear_tabla_si_no_existe():
    """Crea la tabla movimientos si no existe en la base de datos."""
    sentencia = """
        CREATE TABLE IF NOT EXISTS movimientos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            descripcion TEXT NOT NULL,
            valor INTEGER NOT NULL,
            tipo TEXT NOT NULL,
            categoria TEXT NOT NULL
        )
    """
    with _conectar() as conexion:
        conexion.execute(sentencia)
        conexion.commit()


def insertar_movimiento(fecha, descripcion, valor, tipo, categoria):
    """Guarda un movimiento en la tabla movimientos.

    Recibe:
        fecha: texto en formato YYYY-MM-DD.
        descripcion: texto del movimiento.
        valor: entero COP, siempre positivo.
        tipo: "ingreso" o "gasto".
        categoria: una de las categorías válidas.

    Devuelve el id del movimiento insertado.
    """
    sentencia = """
        INSERT INTO movimientos (fecha, descripcion, valor, tipo, categoria)
        VALUES (?, ?, ?, ?, ?)
    """
    with _conectar() as conexion:
        cursor = conexion.execute(
            sentencia, (fecha, descripcion, valor, tipo, categoria)
        )
        conexion.commit()
        return cursor.lastrowid


def obtener_movimientos():
    """Devuelve todos los movimientos ordenados por fecha descendente.

    Cada movimiento es un diccionario con claves:
    id, fecha, descripcion, valor, tipo, categoria.
    """
    sentencia = """
        SELECT id, fecha, descripcion, valor, tipo, categoria
        FROM movimientos
        ORDER BY fecha DESC, id DESC
    """
    with _conectar() as conexion:
        filas = conexion.execute(sentencia).fetchall()
        return [dict(fila) for fila in filas]


def obtener_movimientos_por_mes(mes, anio):
    """Devuelve los movimientos de un mes y año dados, ordenados por fecha.

    Recibe:
        mes: número del mes (1 a 12).
        anio: año (por ejemplo 2026).

    Devuelve una lista de diccionarios.
    """
    patron_fecha = f"{anio:04d}-{mes:02d}-%"
    sentencia = """
        SELECT id, fecha, descripcion, valor, tipo, categoria
        FROM movimientos
        WHERE fecha LIKE ?
        ORDER BY fecha DESC, id DESC
    """
    with _conectar() as conexion:
        filas = conexion.execute(sentencia, (patron_fecha,)).fetchall()
        return [dict(fila) for fila in filas]


def obtener_movimientos_sin_categoria():
    """Devuelve los movimientos con categoria "Por clasificar".

    Devuelve una lista de diccionarios ordenada por fecha descendente.
    """
    sentencia = """
        SELECT id, fecha, descripcion, valor, tipo, categoria
        FROM movimientos
        WHERE categoria = ?
        ORDER BY fecha DESC, id DESC
    """
    with _conectar() as conexion:
        filas = conexion.execute(sentencia, ("Por clasificar",)).fetchall()
        return [dict(fila) for fila in filas]


def sumar_por_tipo_del_mes(mes, anio):
    """Suma los valores del mes indicado agrupados por tipo.

    Recibe:
        mes: número del mes (1 a 12).
        anio: año (por ejemplo 2026).

    Devuelve un diccionario siempre con las dos claves, en enteros COP:
        {"ingreso": 3000000, "gasto": 1200000}
    Si no hay movimientos de un tipo en el mes, su valor es 0.
    """
    periodo = f"{anio:04d}-{mes:02d}"
    sentencia = """
        SELECT tipo, COALESCE(SUM(valor), 0) AS total
        FROM movimientos
        WHERE substr(fecha, 1, 7) = ?
        GROUP BY tipo
    """
    totales = {tipo: 0 for tipo in TIPOS_VALIDOS}
    with _conectar() as conexion:
        for fila in conexion.execute(sentencia, (periodo,)).fetchall():
            totales[fila["tipo"]] = fila["total"]
    return totales


def sumar_por_categoria_del_mes(mes, anio):
    """Suma los valores del mes indicado agrupados por categoría y tipo.

    Recibe:
        mes: número del mes (1 a 12).
        anio: año (por ejemplo 2026).

    Devuelve una lista de diccionarios con claves categoria, tipo y total,
    ordenada por categoría. Ejemplo:
        [{"categoria": "esenciales", "tipo": "gasto", "total": 1000000},
         {"categoria": "ingresos", "tipo": "ingreso", "total": 3000000}]
    Si el mes no tiene movimientos, devuelve una lista vacía.
    """
    periodo = f"{anio:04d}-{mes:02d}"
    sentencia = """
        SELECT categoria, tipo, COALESCE(SUM(valor), 0) AS total
        FROM movimientos
        WHERE substr(fecha, 1, 7) = ?
        GROUP BY categoria, tipo
        ORDER BY categoria
    """
    with _conectar() as conexion:
        filas = conexion.execute(sentencia, (periodo,)).fetchall()
        return [dict(fila) for fila in filas]


def sumar_categoria_por_mes(categoria):
    """Suma una categoría mes a mes, en todo el historial.

    Recibe:
        categoria: nombre de la categoría (por ejemplo "esenciales").

    Devuelve una lista de diccionarios con claves mes y total, ordenada del
    mes más antiguo al más reciente. El mes tiene formato YYYY-MM. Ejemplo:
        [{"mes": "2026-10", "total": 900000},
         {"mes": "2026-11", "total": 1100000}]
    Si la categoría no tiene movimientos, devuelve una lista vacía.
    """
    sentencia = """
        SELECT substr(fecha, 1, 7) AS mes, COALESCE(SUM(valor), 0) AS total
        FROM movimientos
        WHERE categoria = ?
        GROUP BY mes
        ORDER BY mes
    """
    with _conectar() as conexion:
        filas = conexion.execute(sentencia, (categoria,)).fetchall()
        return [dict(fila) for fila in filas]


class ErrorImportacion(Exception):
    """El extracto CSV no se pudo importar. Cuando se lanza, no se guardó nada."""


def _quitar_tildes(texto):
    """Quita tildes y pasa a minúsculas, para comparar nombres de columnas."""
    descompuesto = unicodedata.normalize("NFKD", texto)
    sin_tildes = "".join(c for c in descompuesto if not unicodedata.combining(c))
    return sin_tildes.strip().lower()


def _texto_del_archivo(contenido):
    """Convierte el contenido (bytes o texto) del CSV en texto.

    Acepta UTF-8 (con o sin BOM) y, si no decodifica, Latin-1, que usan
    algunos bancos al exportar.
    """
    if isinstance(contenido, str):
        return contenido
    try:
        return contenido.decode("utf-8-sig")
    except UnicodeDecodeError:
        return contenido.decode("latin-1")


def _leer_fecha_csv(texto):
    """Devuelve la fecha en YYYY-MM-DD, o None si no es válida.

    Acepta YYYY-MM-DD y DD/MM/YYYY.
    """
    for formato in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(texto, formato).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return None


def _leer_valor_csv(texto):
    """Devuelve el valor entero COP con su signo, o None si no es válido.

    Acepta -1500000, -1.500.000 y $ -1.500.000. No acepta decimales.
    """
    limpio = texto.strip().replace("$", "").replace(" ", "")
    if not re.fullmatch(r"-?(\d+|\d{1,3}([.,]\d{3})+)", limpio):
        return None
    return int(re.sub(r"[.,]", "", limpio))


def importar_csv_movimientos(contenido):
    """Importa un extracto bancario CSV a la tabla movimientos.

    Recibe:
        contenido: el archivo CSV, en bytes (como llega al subir) o en texto.
            Separador punto y coma (;). Columnas requeridas: fecha,
            descripcion, valor y saldo (en cualquier orden; la columna saldo
            se valida que exista pero no se guarda).

    Reglas:
        - Valor negativo se guarda en positivo con tipo "gasto".
        - Valor positivo se guarda con tipo "ingreso".
        - Todos quedan con categoria "Por clasificar".
        - Es atómica: si una sola fila o la estructura falla, no se guarda nada.

    Devuelve el número de movimientos importados (entero).
    Lanza ErrorImportacion con un mensaje en español si el archivo no sirve.
    """
    texto = _texto_del_archivo(contenido)
    filas = [
        fila
        for fila in csv.reader(io.StringIO(texto), delimiter=";")
        if any(celda.strip() for celda in fila)
    ]
    if not filas:
        raise ErrorImportacion("El archivo está vacío.")

    encabezado = [_quitar_tildes(celda) for celda in filas[0]]
    if len(encabezado) < 2:
        raise ErrorImportacion(
            "El archivo debe usar punto y coma (;) como separador."
        )

    faltantes = [c for c in COLUMNAS_CSV if c not in encabezado]
    if faltantes:
        raise ErrorImportacion(
            "Faltan columnas: " + ", ".join(faltantes) + ". "
            "Las columnas requeridas son fecha, descripcion, valor y saldo."
        )
    posicion = {c: encabezado.index(c) for c in COLUMNAS_CSV}
    ultima_posicion = max(posicion.values())

    movimientos = []
    for numero, fila in enumerate(filas[1:], start=2):
        if len(fila) <= ultima_posicion:
            raise ErrorImportacion(f"Fila {numero}: faltan datos.")

        fecha = _leer_fecha_csv(fila[posicion["fecha"]].strip())
        if fecha is None:
            raise ErrorImportacion(
                f"Fila {numero}: la fecha no es válida. "
                "Use AAAA-MM-DD o DD/MM/AAAA."
            )

        descripcion = fila[posicion["descripcion"]].strip()
        if not descripcion:
            raise ErrorImportacion(f"Fila {numero}: falta la descripción.")

        valor_con_signo = _leer_valor_csv(fila[posicion["valor"]])
        if valor_con_signo is None or valor_con_signo == 0:
            raise ErrorImportacion(
                f"Fila {numero}: el valor no es válido. Use un número entero."
            )

        tipo = "gasto" if valor_con_signo < 0 else "ingreso"
        movimientos.append(
            (fecha, descripcion, abs(valor_con_signo), tipo, CATEGORIA_POR_CLASIFICAR)
        )

    if not movimientos:
        raise ErrorImportacion("El archivo no tiene movimientos para importar.")

    sentencia = """
        INSERT INTO movimientos (fecha, descripcion, valor, tipo, categoria)
        VALUES (?, ?, ?, ?, ?)
    """
    conexion = _conectar()
    try:
        conexion.executemany(sentencia, movimientos)
        conexion.commit()
    except sqlite3.Error:
        conexion.rollback()
        raise ErrorImportacion(
            "No se pudo guardar el extracto. No se importó ningún movimiento."
        )
    finally:
        conexion.close()
    return len(movimientos)


def asignar_categoria_movimiento(id_movimiento, categoria):
    """Asigna una categoría a un movimiento que está "Por clasificar".

    Recibe:
        id_movimiento: id del movimiento (entero).
        categoria: una categoría válida distinta de "Por clasificar".

    Devuelve True si lo actualizó. Devuelve False si el id no existe o el
    movimiento ya tenía categoría (solo cambia los "Por clasificar").
    Lanza ValueError si la categoría no existe o es "Por clasificar".
    """
    if categoria not in CATEGORIAS_VALIDAS or categoria == CATEGORIA_POR_CLASIFICAR:
        raise ValueError(f"Categoría no válida para asignar: {categoria}")
    sentencia = """
        UPDATE movimientos
        SET categoria = ?
        WHERE id = ? AND categoria = ?
    """
    with _conectar() as conexion:
        cursor = conexion.execute(
            sentencia, (categoria, id_movimiento, CATEGORIA_POR_CLASIFICAR)
        )
        conexion.commit()
        return cursor.rowcount == 1
