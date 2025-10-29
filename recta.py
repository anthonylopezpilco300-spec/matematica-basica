from flask import Blueprint, render_template, request
import math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import io, base64
from sympy import Rational, nsimplify

recta_bp = Blueprint('recta', __name__)

def a_fraccion(valor):
    """Convierte un número decimal o flotante a fracción simplificada."""
    try:
        return str(nsimplify(valor, rational=True))
    except Exception:
        return str(valor)

def generar_grafica(x1, y1, x2, y2, puntos_extra=None, titulo="Gráfica de la recta"):
    """Genera una imagen PNG en base64 con la recta y puntos relevantes."""
    plt.figure(figsize=(5, 4))
    plt.plot([x1, x2], [y1, y2], 'b-', label='Recta / segmento')
    plt.scatter([x1, x2], [y1, y2], color='red', label='Puntos dados')

    if puntos_extra:
        for (x, y, nombre) in puntos_extra:
            plt.scatter(x, y, color='green')
            plt.text(x + 0.1, y + 0.1, nombre, fontsize=9, color='green')

    plt.xlabel("Eje X")
    plt.ylabel("Eje Y")
    plt.title(titulo)
    plt.grid(True)
    plt.legend()
    plt.tight_layout()

    buffer = io.BytesIO()
    plt.savefig(buffer, format='png')
    buffer.seek(0)
    imagen_base64 = base64.b64encode(buffer.read()).decode('utf-8')
    buffer.close()
    plt.close()
    return imagen_base64


@recta_bp.route('/recta', methods=['GET', 'POST'])
def recta():
    resultado = None
    imagen = None

    if request.method == 'POST':
        try:
            opcion = request.form['opcion']
            x1 = float(request.form['x1'])
            y1 = float(request.form['y1'])
            x2 = float(request.form['x2'])
            y2 = float(request.form['y2'])

            if x1 == x2 and opcion in ["pendiente", "ecuacion_general"]:
                raise ValueError("La recta es vertical (pendiente indefinida).")

            puntos_extra = []

            if opcion == "distancia":
                d = math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
                resultado = f"La distancia entre los puntos es: <b>{a_fraccion(d)}</b>"
                imagen = generar_grafica(x1, y1, x2, y2, titulo="Distancia entre dos puntos")

            elif opcion == "pendiente":
                m = (y2 - y1) / (x2 - x1)
                resultado = f"La pendiente es: <b>m = {a_fraccion(m)}</b>"
                imagen = generar_grafica(x1, y1, x2, y2, titulo="Pendiente de la recta")

            elif opcion == "punto_medio":
                xm = (x1 + x2) / 2
                ym = (y1 + y2) / 2
                resultado = f"El punto medio es: <b>M({a_fraccion(xm)}, {a_fraccion(ym)})</b>"
                puntos_extra.append((xm, ym, "M"))
                imagen = generar_grafica(x1, y1, x2, y2, puntos_extra, titulo="Punto medio")

            elif opcion == "division_segmento":
                razon = request.form.get('razon', '1:1')
                try:
                    m, n = map(float, razon.split(':'))
                    if m + n == 0:
                        raise ValueError("La suma de m y n no puede ser cero.")
                    x = (n * x1 + m * x2) / (m + n)
                    y = (n * y1 + m * y2) / (m + n)
                    resultado = f"Punto que divide en razón {m}:{n}: <b>P({a_fraccion(x)}, {a_fraccion(y)})</b>"
                    puntos_extra.append((x, y, f"P({m}:{n})"))
                    imagen = generar_grafica(x1, y1, x2, y2, puntos_extra, titulo="División del segmento")
                except ValueError:
                    resultado = "Error: escribe la razón en formato m:n (ej. 2:3)."

            elif opcion == "ecuacion_general":
                m = (y2 - y1) / (x2 - x1)
                b = y1 - m * x1
                resultado = f"Ecuación de la recta: <b>y = {a_fraccion(m)}x + {a_fraccion(b)}</b>"
                imagen = generar_grafica(x1, y1, x2, y2, titulo="Ecuación de la recta")

            else:
                resultado = "Selecciona una opción válida."

        except Exception as e:
            resultado = f"<b>Error:</b> revisa los valores ingresados. ({e})"

    return render_template('recta.html', resultado=resultado, imagen=imagen)
