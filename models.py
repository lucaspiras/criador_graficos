from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Avaliacao(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    estrelas = db.Column(db.Integer, nullable=False)
    comentario = db.Column(db.Text)
    curtida = db.Column(db.Boolean, default=False)
    aprovado = db.Column(db.Boolean, default=False)
    data = db.Column(db.DateTime, default=datetime.utcnow)


class Historico(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    funcao1 = db.Column(db.String(200))
    funcao2 = db.Column(db.String(200))
    funcao3 = db.Column(db.String(200))
    data = db.Column(db.DateTime, default=datetime.utcnow)
