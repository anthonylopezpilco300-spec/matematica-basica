from flask import Flask, render_template 
from recta import recta_bp
from parabola import parabola_bp
from matrices import matrices_bp
from hiperbola import hiperbola_bp

app = Flask(__name__) 

app.register_blueprint(recta_bp)
app.register_blueprint(parabola_bp)
app.register_blueprint(matrices_bp)
app.register_blueprint(hiperbola_bp)

@app.route('/')
@app.route('/inicio')
def inicio():
    return render_template('inicio.html')

if __name__ == '__main__':
    app.run(debug=True)
if __name__ == '__main__':
    from waitress import serve
    serve(app, host='0.0.0.0', port=8080)
