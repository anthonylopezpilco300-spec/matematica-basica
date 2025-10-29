from flask import Blueprint, render_template, request
import sympy as sp

matrices_bp = Blueprint('matrices', __name__)

@matrices_bp.route('/matrices', methods=['GET', 'POST'])
def matrices():
    resultado_str = None
    filas = columnas = 2  # tamaño por defecto

    if request.method == 'POST':
        try:
            filas = int(request.form['filas'])
            columnas = int(request.form['columnas'])

            # Crear matriz A
            A = []
            for i in range(filas):
                fila = []
                for j in range(columnas):
                    valor = sp.Rational(request.form[f"A_{i}_{j}"])
                    fila.append(valor)
                A.append(fila)

            A = sp.Matrix(A)
            operacion = request.form['operacion']

            # Operaciones que requieren matriz B
            if operacion in ['suma', 'resta', 'multiplicacion']:
                B = []
                for i in range(filas):
                    fila = []
                    for j in range(columnas):
                        val = request.form.get(f"B_{i}_{j}", "0")
                        valor = sp.Rational(val)
                        fila.append(valor)
                    B.append(fila)
                B = sp.Matrix(B)

                if operacion == 'suma':
                    R = A + B
                elif operacion == 'resta':
                    R = A - B
                elif operacion == 'multiplicacion':
                    if A.cols != B.rows:
                        raise ValueError("El número de columnas de A debe coincidir con las filas de B para multiplicar.")
                    R = A * B

            elif operacion == 'inversa':
                if filas != columnas:
                    raise ValueError("La matriz debe ser cuadrada para calcular la inversa.")
                if A.det() == 0:
                    raise ValueError("La matriz no tiene inversa porque su determinante es 0.")
                R = A.inv()

            elif operacion == 'transpuesta':
                R = A.T

            elif operacion == 'determinante':
                R = A.det()

            elif operacion == 'cofactores':
                if filas != columnas:
                    raise ValueError("La matriz debe ser cuadrada para calcular cofactores.")
                R = A.cofactor_matrix()

            elif operacion == 'adjunta':
                if filas != columnas:
                    raise ValueError("La matriz debe ser cuadrada para calcular la adjunta.")
                R = A.adjugate()

            else:
                raise ValueError("Operación no válida.")

            # Mostrar resultados en formato legible
            if isinstance(R, sp.Matrix):
                resultado_str = [[str(sp.simplify(elem)) for elem in fila] for fila in R.tolist()]
            else:
                resultado_str = [[str(sp.simplify(R))]]

        except Exception as e:
            resultado_str = [[f"Error: {e}"]]

    return render_template('matrices.html', resultado_str=resultado_str, filas=filas, columnas=columnas)
