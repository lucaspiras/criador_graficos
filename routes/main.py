from flask import Blueprint, render_template, request, redirect, url_for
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

            # =========================
            # PARÂMETROS DO FORMULÁRIO
            # =========================

            xmin = float(request.form.get("xmin", -10))
            xmax = float(request.form.get("xmax", 10))

            titulo = request.form.get("titulo")
            eixo_x = request.form.get("eixo_x")
            eixo_y = request.form.get("eixo_y")

            var_legenda = request.form.get("var_legenda", "x")

            mostrar_legenda = request.form.get("mostrar_legenda")
            grade = request.form.get("grade")
            transparente = request.form.get("transparente")
            proporcao = request.form.get("proporcao")

            # =========================
            # PROPORÇÃO
            # =========================

            proporcoes = {
                "1:1": (6, 6),
                "4:3": (8, 6),
                "16:9": (10, 5.6)
            }

            figsize = proporcoes.get(proporcao, (8, 5))

            # =========================
            # ESTILO PROFISSIONAL
            # =========================

            plt.style.use("seaborn-v0_8-whitegrid")

            plt.rcParams.update({
                "font.family": "DejaVu Sans",
                "axes.titlesize": 18,
                "axes.labelsize": 14,
                "xtick.labelsize": 12,
                "ytick.labelsize": 12,
                "legend.fontsize": 12
            })

            fig, ax = plt.subplots(figsize=figsize)

            x = sp.symbols("x")
            xs = np.linspace(xmin, xmax, 600)

            funcoes = [
                (request.form.get("funcao1"), request.form.get("cor1")),
                (request.form.get("funcao2"), request.form.get("cor2")),
                (request.form.get("funcao3"), request.form.get("cor3")),
            ]

            # =========================
            # PLOTAR FUNÇÕES
            # =========================

            for f, cor in funcoes:
                if f:
                    expr = sp.sympify(f)
                    func = sp.lambdify(x, expr, "numpy")
                    ys = func(xs)

                    expr_legenda = expr.subs(sp.symbols("x"), sp.symbols(var_legenda))

                    ax.plot(
                        xs,
                        ys,
                        linewidth=2.5,
                        label=f"${sp.latex(expr_legenda)}$",
                        color=cor
                    )

            # =========================
            # TÍTULO E EIXOS
            # =========================

            if titulo:
                ax.set_title(titulo, pad=20, weight="bold")

            if eixo_x:
                ax.set_xlabel(eixo_x, labelpad=12)

            if eixo_y:
                ax.set_ylabel(eixo_y, labelpad=12)

            # =========================
            # EIXOS CENTRAIS
            # =========================

            ax.axhline(0, linewidth=1.2, alpha=0.6)
            ax.axvline(0, linewidth=1.2, alpha=0.6)

            # =========================
            # GRADE
            # =========================

            if grade:
                ax.grid(True, linestyle="--", linewidth=0.6, alpha=0.5)
            else:
                ax.grid(False)

            # =========================
            # LEGENDA
            # =========================

            if mostrar_legenda:
                ax.legend(loc="best", frameon=True, fancybox=True)

            # =========================
            # AJUSTES FINAIS
            # =========================

            ax.tick_params(axis='both', which='major', length=6)

            plt.tight_layout(pad=2.0)

            # =========================
            # SALVAR IMAGEM
            # =========================

            buffer = io.BytesIO()
            plt.savefig(buffer, format="png", transparent=bool(transparente))
            buffer.seek(0)

            imagem = base64.b64encode(buffer.getvalue()).decode()
            plt.close()

            # =========================
            # SALVAR HISTÓRICO
            # =========================

            novo = Historico(
                funcao1=request.form.get("funcao1"),
                funcao2=request.form.get("funcao2"),
                funcao3=request.form.get("funcao3")
            )

            db.session.add(novo)
            db.session.commit()

        except Exception as e:
            erro = str(e)

    # =========================
    # ESTATÍSTICAS
    # =========================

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
        total_curtidas=total_curtidas,
        avaliacoes=avaliacoes
    )


# ==========================================
# ROTA AVALIAÇÃO
# ==========================================

@main.route("/avaliar", methods=["POST"])
def avaliar():

    estrelas = int(request.form.get("estrelas"))
    comentario = request.form.get("comentario")
    curtida = True if request.form.get("curtida") else False

    nova = Avaliacao(
        estrelas=estrelas,
        comentario=comentario,
        curtida=curtida,
        aprovado=False
    )

    db.session.add(nova)
    db.session.commit()

    return redirect(url_for("main.index"))
