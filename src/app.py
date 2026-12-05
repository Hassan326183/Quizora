
from flask import Flask
from database import db
import models

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///quizora.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

@app.route("/")
def home():
    return "Quizora is running!"

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)
