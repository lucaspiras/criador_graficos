from collections import defaultdict
from flask import Blueprint, render_template
from models import Avaliacao, Historico
from models import db

admin = Blueprint("admin", __name__)

from flask import session, redirect, url_for, request

USUARIO_ADMIN = "admin"
SENHA_ADMIN = "1234"

@admin.route("/admin")
def painel_admin():

    if not session.get("admin_logado"):
        return redirect(url_for("admin.login"))

    avaliacoes = Avaliacao.query.order_by(Avaliacao.data.desc()).all()
    historico = Historico.query.order_by(Historico.data.desc()).all()

    total = len(avaliacoes)

    if total > 0:
        media = sum(a.estrelas for a in avaliacoes) / total
        total_curtidas = sum(1 for a in avaliacoes if a.curtida)
        total_comentarios = sum(1 for a in avaliacoes if a.comentario)
    else:
        media = total_curtidas = total_comentarios = 0
    
    # =========================
    # DISTRIBUIÇÃO DAS NOTAS
    # =========================

    notas_contagem = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}

    for a in avaliacoes:
        notas_contagem[a.estrelas] += 1


    # =========================
    # GRÁFICOS GERADOS POR DIA
    # =========================

    from collections import defaultdict

    graficos_por_dia = defaultdict(int)

    for h in historico:
        dia = h.data.strftime("%d/%m")
        graficos_por_dia[dia] += 1

    dias = list(graficos_por_dia.keys())
    quantidades = list(graficos_por_dia.values())


    return render_template(
        "admin.html",
        avaliacoes=avaliacoes,
        historico=historico,
        total=total,
        media=media,
        total_curtidas=total_curtidas,
        total_comentarios=total_comentarios,
        notas_contagem=notas_contagem,
        dias=dias,
        quantidades=quantidades
    )

@admin.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        usuario = request.form.get("usuario")
        senha = request.form.get("senha")

        if usuario == USUARIO_ADMIN and senha == SENHA_ADMIN:
            session["admin_logado"] = True
            return redirect(url_for("admin.painel_admin"))

        return render_template("login.html", erro="Usuário ou senha incorretos")

    return render_template("login.html")

@admin.route("/logout")
def logout():
    session.pop("admin_logado", None)
    return redirect(url_for("admin.login"))



# =========================
# APROVAR COMENTÁRIO
# =========================

@admin.route("/aprovar/<int:id>", methods=["POST"])
def aprovar(id):

    if not session.get("admin_logado"):
        return redirect(url_for("admin.login"))

    avaliacao = Avaliacao.query.get_or_404(id)
    avaliacao.aprovado = True
    db.session.commit()

    return redirect(url_for("admin.painel_admin"))


# =========================
# EXCLUIR COMENTÁRIO
# =========================

@admin.route("/excluir/<int:id>", methods=["POST"])
def excluir(id):

    if not session.get("admin_logado"):
        return redirect(url_for("admin.login"))

    avaliacao = Avaliacao.query.get_or_404(id)
    db.session.delete(avaliacao)
    db.session.commit()

    return redirect(url_for("admin.painel_admin"))