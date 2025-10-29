from flask import Blueprint, render_template, request
import sympy as sp
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import io, base64

parabola_bp = Blueprint('parabola', __name__)

def generar_grafica_base64(a_sym, h_sym, k_sym):
    """
    Genera una imagen PNG (base64) de la parábola y = a(x-h)^2 + k.
    a_sym, h_sym, k_sym son objetos sympy.Rational (o expresiones sympy).
    """
    # Convertir a floats para graficar
    a_f = float(a_sym)
    h_f = float(h_sym)
    k_f = float(k_sym)

    # Elegir rango alrededor de h
    span = 10
    x_vals = np.linspace(h_f - span, h_f + span, 400)
    y_vals = a_f * (x_vals - h_f)**2 + k_f

    # Crear figura
    plt.figure(figsize=(5, 4))
    plt.plot(x_vals, y_vals, label='Parábola')
    plt.scatter([h_f], [k_f], color='red', label='Vértice')

    # Foco y directriz (numéricas)
    p_sym = sp.simplify(sp.Rational(1,1) / (4 * a_sym))
    foco_sym = (h_sym, sp.simplify(k_sym + p_sym))
    foco_f = (float(foco_sym[0]), float(foco_sym[1]))
    directriz_y_f = float(sp.simplify(k_sym - p_sym))

    plt.scatter([foco_f[0]], [foco_f[1]], color='green', label='Foco')
    plt.axhline(y=directriz_y_f, color='orange', linestyle='--', label='Directriz')
    plt.axvline(x=float(h_sym), color='purple', linestyle='--', label='Eje de simetría')

    plt.xlabel('Eje X')
    plt.ylabel('Eje Y')
    plt.title('Parábola: y = a(x - h)^2 + k')
    plt.legend()
    plt.grid(True)
    plt.tight_layout()

    # Guardar figura en memoria y devolver base64
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    img_b64 = base64.b64encode(buf.read()).decode('utf-8')
    buf.close()
    plt.close()
    return img_b64

@parabola_bp.route('/parabola', methods=['GET', 'POST'])
def parabola():
    resultado_html = None
    imagen = None
    ecuacion_str = None

    if request.method == 'POST':
        try:
            # Leer valores (forma de vértice)
            raw_a = request.form.get('a', '').strip()
            raw_h = request.form.get('h', '').strip()
            raw_k = request.form.get('k', '').strip()
            opcion = request.form.get('opcion', '')

            # Validaciones básicas
            if not (raw_a and raw_h and raw_k):
                raise ValueError("Por favor completa los campos a, h y k.")

            # Convertir a sympy.Rational si son números, o a expresiones si vienen así
            # sp.Rational acepta strings como "3/2" o "5"
            a = sp.Rational(raw_a)
            h = sp.Rational(raw_h)
            k = sp.Rational(raw_k)

            if a == 0:
                raise ValueError("El valor de 'a' no puede ser 0 (no sería parábola).")

            # Ecuación en forma canónica
            ecuacion_str = f"y = {sp.simplify(a)}(x - {sp.simplify(h)})² + {sp.simplify(k)}"

            # Cálculos simbólicos
            p = sp.simplify(sp.Rational(1,1) / (4 * a))            # distancia focal
            vertice = (sp.simplify(h), sp.simplify(k))
            foco = (sp.simplify(h), sp.simplify(k + p))
            directriz_expr = sp.simplify(k - p)
            eje_simetria = f"x = {sp.simplify(h)}"

            # Preparar salida según opción seleccionada
            if opcion == "ecuacion":
                resultado = f"Ecuación: <b>{ecuacion_str}</b>"

            elif opcion == "vertice":
                resultado = f"Vértice: <b>({vertice[0]}, {vertice[1]})</b>"

            elif opcion == "foco":
                resultado = f"Foco: <b>({foco[0]}, {foco[1]})</b>"

            elif opcion == "directriz":
                resultado = f"Directriz: <b>y = {directriz_expr}</b>"

            elif opcion == "eje":
                resultado = f"Eje de simetría: <b>{eje_simetria}</b>"

            elif opcion == "grafica":
                # Mostrar todos los datos
                resultado = (
                    f"Ecuación: <b>{ecuacion_str}</b><br>"
                    f"Vértice: <b>({vertice[0]}, {vertice[1]})</b><br>"
                    f"Foco: <b>({foco[0]}, {foco[1]})</b><br>"
                    f"Directriz: <b>y = {directriz_expr}</b><br>"
                    f"Eje de simetría: <b>{eje_simetria}</b><br>"
                    f"Distancia focal (p): <b>{p}</b>"
                )
            else:
                resultado = "Selecciona una opción válida."

            # Convertir resultado a HTML (ya tiene <b> donde corresponde)
            resultado_html = resultado

            # Generar la gráfica (siempre; si no quieres generarla para opciones puntuales,
            # podrías condicionar aquí)
            imagen = generar_grafica_base64(a, h, k)

        except Exception as e:
            resultado_html = f"<b>Error:</b> {e}"

    return render_template("parabola.html", resultado=resultado_html, imagen=imagen, ecuacion_str=ecuacion_str)
