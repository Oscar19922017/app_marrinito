"""Controlador de movimientos: rutas de /movimientos.

Recibe la petición, llama a las reglas y a los datos, y devuelve una plantilla
o redirige. No lleva SQL.
"""

from flask import Blueprint, request, render_template, redirect, url_for

from models import datos, reglas

movimientos_bp = Blueprint("movimientos", __name__)


@movimientos_bp.route("/movimientos", methods=["GET", "POST"])
def movimientos():
    """Página de movimientos: formulario para guardar a mano y lista de movimientos.

    GET: muestra el formulario y la lista de movimientos.
    POST: valida y guarda el movimiento a mano; si hay error, vuelve a mostrar
    el formulario con el mensaje; si es válido, guarda y redirige para mostrar
    la lista actualizada (criterio 1.1).
    """
    error = None
    errores = []
    valores = {
        "fecha": "",
        "descripcion": "",
        "valor": "",
        "tipo": "",
        "categoria": "",
    }

    if request.method == "POST":
        valores = {
            "fecha": request.form.get("fecha", ""),
            "descripcion": request.form.get("descripcion", ""),
            "valor": request.form.get("valor", ""),
            "tipo": request.form.get("tipo", ""),
            "categoria": request.form.get("categoria", ""),
        }
        errores = reglas.validar_movimiento(
            valores["fecha"],
            valores["descripcion"],
            valores["valor"],
            valores["tipo"],
            valores["categoria"],
        )
        if errores:
            error = "; ".join(errores)
        else:
            datos.insertar_movimiento(
                valores["fecha"],
                valores["descripcion"],
                int(valores["valor"]),
                valores["tipo"],
                valores["categoria"],
            )
            return redirect(url_for("movimientos.movimientos"))

    lista_movimientos = datos.obtener_movimientos()
    return render_template(
        "movimientos.html",
        movimientos=lista_movimientos,
        error=error,
        errores=errores,
        valores=valores,
        categorias=reglas.CATEGORIAS_MANUALES,
        tipos=reglas.TIPOS_VALIDOS,
    )


def _mostrar_movimientos(error=None, errores=None):
    """Muestra la página /movimientos con un mensaje de error y sin datos en el formulario manual."""
    return render_template(
        "movimientos.html",
        movimientos=datos.obtener_movimientos(),
        error=error,
        errores=errores or [],
        valores={"fecha": "", "descripcion": "", "valor": "", "tipo": "", "categoria": ""},
        categorias=reglas.CATEGORIAS_MANUALES,
        tipos=reglas.TIPOS_VALIDOS,
    )


@movimientos_bp.route("/movimientos/importar", methods=["POST"])
def importar():
    """Importa un extracto bancario CSV subido en el campo de formulario "archivo" (criterios 2.1, 2.2).

    Si falta el archivo o no sirve, muestra el error en /movimientos y no importa nada.
    Si sale bien, redirige a /movimientos.
    """
    archivo = request.files.get("archivo")
    nombre = archivo.filename if archivo else None
    error = reglas.validar_archivo_importacion(nombre)
    if error:
        return _mostrar_movimientos(error=error)

    try:
        datos.importar_csv_movimientos(archivo.read())
    except datos.ErrorImportacion as fallo:
        return _mostrar_movimientos(error=str(fallo))
    return redirect(url_for("movimientos.movimientos"))


@movimientos_bp.route("/movimientos/clasificar", methods=["POST"])
def clasificar():
    """Asigna categoría a un movimiento "Por clasificar", desde la lista (criterio 2.3).

    Recibe los campos de formulario "id" y "categoria". Si hay error, lo muestra
    en /movimientos; si sale bien, redirige a /movimientos.
    """
    id_movimiento = request.form.get("id", "")
    categoria = request.form.get("categoria", "")
    errores = reglas.validar_clasificacion(id_movimiento, categoria)
    if errores:
        return _mostrar_movimientos(error="; ".join(errores), errores=errores)

    try:
        asignado = datos.asignar_categoria_movimiento(int(id_movimiento), categoria)
    except ValueError as fallo:
        return _mostrar_movimientos(error=str(fallo))
    if not asignado:
        mensaje = "El movimiento no existe o ya tiene categoría."
        return _mostrar_movimientos(error=mensaje, errores=[mensaje])
    return redirect(url_for("movimientos.movimientos"))
