from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import joblib

from fertilizer import get_fertilizer
from soil_health import calculate_soil_health
from pdf_report import generate_report
app = Flask(__name__)

app.secret_key = "soilhealthproject"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# Load ML model
model = joblib.load("model.pkl")


# ---------------- USER TABLE ---------------- #

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)


# ---------------- PREDICTION TABLE ---------------- #

class Prediction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100))
    nitrogen = db.Column(db.Float)
    phosphorus = db.Column(db.Float)
    potassium = db.Column(db.Float)
    temperature = db.Column(db.Float)
    humidity = db.Column(db.Float)
    ph = db.Column(db.Float)
    rainfall = db.Column(db.Float)
    crop = db.Column(db.String(100))


# ---------------- CREATE DATABASE ---------------- #

with app.app_context():
    db.create_all()


# ---------------- HOME ---------------- #

@app.route("/")
def home():

    if "user" not in session:
        return redirect("/login")

    return render_template("index.html")


# ---------------- REGISTER ---------------- #

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        email = request.form["email"]
        password = generate_password_hash(request.form["password"])

        existing = User.query.filter_by(email=email).first()

        if existing:
            return "Email already registered."

        new_user = User(
            username=username,
            email=email,
            password=password
        )

        db.session.add(new_user)
        db.session.commit()

        return redirect("/login")

    return render_template("register.html")


# ---------------- LOGIN ---------------- #

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):

            session["user"] = user.username

            return redirect("/dashboard")

        return "Invalid Email or Password"

    return render_template("login.html")


# ---------------- DASHBOARD ---------------- #

@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/login")

    return render_template(
        "dashboard.html",
        username=session["user"]
    )


# ---------------- LOGOUT ---------------- #

@app.route("/logout")
def logout():

    session.pop("user", None)

    return redirect("/login")
    # ---------------- PREDICT CROP ---------------- #

@app.route("/predict", methods=["POST"])
def predict():

    if "user" not in session:
        return redirect("/login")

    N = float(request.form["N"])
    P = float(request.form["P"])
    K = float(request.form["K"])
    temperature = float(request.form["temperature"])
    humidity = float(request.form["humidity"])
    ph = float(request.form["ph"])
    rainfall = float(request.form["rainfall"])

    prediction = model.predict(
        [[N, P, K, temperature, humidity, ph, rainfall]]
    )

    crop = prediction[0]

    fertilizer = get_fertilizer(crop)

    score, status = calculate_soil_health(
        ph,
        N,
        P,
        K
    )

    generate_report(
    crop,
    fertilizer,
    score,
    status
)

    record = Prediction(
        username=session["user"],
        nitrogen=N,
        phosphorus=P,
        potassium=K,
        temperature=temperature,
        humidity=humidity,
        ph=ph,
        rainfall=rainfall,
        crop=crop
    )

    db.session.add(record)
    db.session.commit()

    return render_template(
        "result.html",
        crop=crop,
        fertilizer=fertilizer,
        score=score,
        status=status
    )


# ---------------- HISTORY ---------------- #

@app.route("/history")
def history():

    if "user" not in session:
        return redirect("/login")

    records = Prediction.query.filter_by(
        username=session["user"]
    ).all()

    return render_template(
        "history.html",
        records=records
    )


# ---------------- DELETE HISTORY ---------------- #

@app.route("/delete/<int:id>")
def delete(id):

    if "user" not in session:
        return redirect("/login")

    record = Prediction.query.get(id)

    if record:
        db.session.delete(record)
        db.session.commit()

    return redirect("/history")


# ---------------- ABOUT ---------------- #

@app.route("/about")
def about():
    return "<h2>AI Based Soil Health Detection and Crop Recommendation System</h2>"


# ---------------- CONTACT ---------------- #

@app.route("/contact")
def contact():
    return "<h2>Email : admin@soilhealth.com</h2>"


# ---------------- RUN APPLICATION ---------------- #
from flask import send_file

@app.route("/download")
def download():

    return send_file(
        "Soil_Report.pdf",
        as_attachment=True
    )
import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)