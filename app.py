"""App Flask de Marranito.

Crea la aplicación, registra los controladores e inicializa la base de datos
datos.db al arrancar si no existe.
"""

from flask import Flask

from models.datos import crear_tabla_si_no_existe
from controllers.movimientos import movimientos_bp
from controllers.resumen import resumen_bp

app = Flask(__name__)

app.register_blueprint(movimientos_bp)
app.register_blueprint(resumen_bp)

# La base de datos se crea sola al arrancar si no existe.
crear_tabla_si_no_existe()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
