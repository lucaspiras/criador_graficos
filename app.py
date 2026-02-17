from flask import Flask
from models import db
from routes.main import main
from routes.admin import admin

app = Flask(__name__)

import os

database_url = os.environ.get("DATABASE_URL")

if database_url:
    app.config["SQLALCHEMY_DATABASE_URI"] = database_url
else:
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///avaliacoes.db"

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False


db.init_app(app)

with app.app_context():
    db.create_all()

app.register_blueprint(main)
app.register_blueprint(admin)

app.config["SECRET_KEY"] = "123456789"


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
