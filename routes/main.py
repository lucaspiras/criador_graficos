from flask import Blueprint, render_template, request
from models import db, Avaliacao, Historico
import numpy as np
import sympy as sp
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import io
import base64

main = Blueprint("main", __name__)

@main.route("/", methods=["GET", "POST"])
def index():

    imagem = None
    erro = None

    if request.method == "POST":
        try:
            x = sp.symbols('x')
            xs = np.linspace(-10, 10, 600)

            f1 = request.form.get("funcao1")
            f2 = request.form.get("funcao2")
            f3 = request.form.get("funcao3")

            plt.figure(figsize=(8, 5))

            for f in [f1, f2, f3]:
                if f:
                    expr = sp.sympify(f)
                    func = sp.lambdify(x, expr, "numpy")
                    ys = func(xs)
                    plt.plot(xs, ys)

            buffer = io.BytesIO()
            plt.savefig(buffer, format="png")
            buffer.seek(0)
            imagem = base64.b64encode(buffer.getvalue()).decode()
            plt.close()

            # salvar histórico
            novo = Historico(funcao1=f1, funcao2=f2, funcao3=f3)
            db.session.add(novo)
            db.session.commit()

        except Exception as e:
            erro = str(e)

    avaliacoes = Avaliacao.query.filter_by(aprovado=True).all()
    total = len(avaliacoes)

    if total > 0:
        media = sum(a.estrelas for a in avaliacoes) / total
        total_curtidas = sum(1 for a in avaliacoes if a.curtida)
    else:
        media = 0
        total_curtidas = 0

    return render_template(
        "index.html",
        imagem=imagem,
        erro=erro,
        media=media,
        total=total,
        total_curtidas=total_curtidas
    )
