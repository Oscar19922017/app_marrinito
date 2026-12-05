"""Controlador del resumen: ruta / con el resumen del mes actual.

Recibe la petición, pide los totales a models/datos.py, pasa esos totales a
models/reglas.py y devuelve la plantilla. No hace cálculos ni lleva SQL.
"""

from datetime import date

from flask import Blueprint, render_template

from models import datos, reglas

resumen_bp = Blueprint("resumen", __name__)


@resumen_bp.route("/", methods=["GET"])
def resumen():
    """Página de inicio: resumen del mes actual (criterios 3.1, 3.2 y 3.3)."""
    hoy = date.today()
    totales_tipo = datos.sumar_por_tipo_del_mes(hoy.month, hoy.year)
    filas_categoria_mes = datos.sumar_por_categoria_del_mes(hoy.month, hoy.year)
    filas_esenciales_historial = datos.sumar_categoria_por_mes(
        reglas.CATEGORIA_ESENCIALES
    )
    datos_resumen = reglas.calcular_resumen_mes(
        hoy.month,
        hoy.year,
        totales_tipo,
        filas_categoria_mes,
        filas_esenciales_historial,
    )
    return render_template("resumen.html", resumen=datos_resumen)
