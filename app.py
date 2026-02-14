from flask import Flask, request, render_template
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import sympy as sp
import io
import base64

app = Flask(__name__)

def avaliar_expr(expr, xs, x):
    func = sp.lambdify(x, expr, "numpy")
    ys = func(xs)
    ys = np.array(ys, dtype=float)

    if ys.ndim == 0:
        ys = np.full(xs.shape, ys)

    return ys.flatten()

@app.route("/", methods=["GET", "POST"])
def index():

    imagem = None
    erro = None

    if request.method == "POST":
        try:
            xmin = float(request.form.get("xmin", -10))
            xmax = float(request.form.get("xmax", 10))
            titulo = request.form.get("titulo", "Gráfico")
            eixo_x = request.form.get("eixo_x", "x")
            eixo_y = request.form.get("eixo_y", "y")
            proporcao = request.form.get("proporcao", "16:9")
            grade = "grade" in request.form
            transparente = "transparente" in request.form
            mostrar_legenda = "mostrar_legenda" in request.form

            x = sp.symbols('x')
            xs = np.linspace(xmin, xmax, 600)

            proporcoes = {
                "1:1": (6, 6),
                "4:3": (8, 6),
                "16:9": (10, 5.6)
            }

            figsize = proporcoes.get(proporcao, (8, 5))

            plt.figure(figsize=figsize)

            tem_legenda = False

            for i in range(1, 4):

                f_str = request.form.get(f"funcao{i}")
                cor = request.form.get(f"cor{i}", "#1e88e5")

                if f_str:

                    expressao = sp.sympify(f_str)
                    ys = avaliar_expr(expressao, xs, x)

                    if mostrar_legenda:
                        plt.plot(
                            xs,
                            ys,
                            linewidth=2.5,
                            label=f"${sp.latex(expressao)}$",
                            color=cor
                        )
                        tem_legenda = True
                    else:
                        plt.plot(
                            xs,
                            ys,
                            linewidth=2.5,
                            color=cor
                        )

            plt.axhline(0, color='black', linewidth=1)
            plt.axvline(0, color='black', linewidth=1)

            if grade:
                plt.grid(True, linestyle="--", alpha=0.6)

            plt.title(titulo, fontsize=16)
            plt.xlabel(eixo_x, fontsize=12)
            plt.ylabel(eixo_y, fontsize=12)

            if tem_legenda:
                plt.legend(fontsize=10)

            buffer = io.BytesIO()
            plt.savefig(
                buffer,
                format="png",
                bbox_inches="tight",
                dpi=150,
                transparent=transparente
            )
            buffer.seek(0)
            plt.close()

            imagem = base64.b64encode(buffer.getvalue()).decode()

        except Exception as e:
            erro = str(e)

    return render_template("index.html", imagem=imagem, erro=erro)


if __name__ == "__main__":
    app.run(debug=True)
