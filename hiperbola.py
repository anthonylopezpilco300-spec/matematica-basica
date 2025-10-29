from flask import Blueprint, render_template, request
import sympy as sp
import io
import base64
import matplotlib.pyplot as plt
import numpy as np

hiperbola_bp = Blueprint('hiperbola', __name__)

@hiperbola_bp.route('/hiperbola', methods=["GET", "POST"])
def hiperbola():
    imagen = None
    resultados = {}

    if request.method == "POST":
        try:
            A = float(request.form["A"])
            B = float(request.form["B"])
            C = float(request.form["C"])
            D = float(request.form["D"])
            E = float(request.form["E"])
            F = float(request.form["F"])

            x, y = sp.symbols('x y')

            eq = A*x**2 + B*x*y + C*y**2 + D*x + E*y + F
            resultados["ecuacion"] = sp.latex(eq)

            # Cálculo del centro general (con xy)
            denom = 4*A*C - B**2
            cx = (B*E - 2*C*D) / denom
            cy = (B*D - 2*A*E) / denom
            resultados["centro"] = f"({cx:.2f}, {cy:.2f})"

            # Clasificación: Hipérbola si B^2 - 4AC > 0
            if B**2 - 4*A*C > 0:
                resultados["clase"] = "Es una Hipérbola"
            else:
                resultados["clase"] = "No es una hipérbola"
                return render_template("hiperbola.html", resultados=resultados, imagen=None)

            # ========================
            # Calculo de a, b, vértices y focos (solo si B = 0)
            # ========================
            if B == 0:
                # Traslado al centro
                X, Y = sp.symbols('X Y')
                eq_t = eq.subs({x: X + cx, y: Y + cy})
                eq_t = sp.expand(eq_t)

                A1 = float(eq_t.coeff(X**2))
                C1 = float(eq_t.coeff(Y**2))
                F1 = float(eq_t.subs({X: 0, Y: 0}))

                # Forma: A1X² + C1Y² + F1 = 0
                if A1 < 0:  # intercambiar para que X sea positivo
                    A1, C1 = C1, A1

                a2 = abs(F1 / A1)
                b2 = abs(F1 / C1)
                a = np.sqrt(a2)
                b = np.sqrt(b2)

                resultados["a"] = f"{a:.2f}"
                resultados["b"] = f"{b:.2f}"

                # Vértices → eje transversal
                v1 = (cx + a, cy)
                v2 = (cx - a, cy)
                resultados["vertices"] = [
                    f"({v1[0]:.2f}, {v1[1]:.2f})",
                    f"({v2[0]:.2f}, {v2[1]:.2f})"
                ]

                # Focos → c² = a² + b²
                c = np.sqrt(a2 + b2)
                f1 = (cx + c, cy)
                f2 = (cx - c, cy)
                resultados["focos"] = [
                    f"({f1[0]:.2f}, {f1[1]:.2f})",
                    f"({f2[0]:.2f}, {f2[1]:.2f})"
                ]

            else:
                resultados["a"] = "Requiere rotación"
                resultados["b"] = "Requiere rotación"
                resultados["vertices"] = ["Requiere rotación"]
                resultados["focos"] = ["Requiere rotación"]

            # ========================
            # Gráfica
            # ========================
            fig, ax = plt.subplots()
            X = np.linspace(cx-10, cx+10, 400)
            Y = np.linspace(cy-10, cy+10, 400)
            Xg, Yg = np.meshgrid(X, Y)
            Z = A*Xg**2 + B*Xg*Yg + C*Yg**2 + D*Xg + E*Yg + F

            ax.contour(Xg, Yg, Z, levels=[0])
            ax.scatter(cx, cy, color="red", label="Centro")

            ax.grid(True)
            ax.set_aspect("equal")
            ax.set_title("Gráfica de la Hipérbola")

            buffer = io.BytesIO()
            plt.savefig(buffer, format="png")
            buffer.seek(0)
            imagen = base64.b64encode(buffer.getvalue()).decode('utf-8')
            plt.close()

        except Exception as e:
            resultados["error"] = f"⚠️ Error: {e}"

    return render_template("hiperbola.html", imagen=imagen, resultados=resultados)