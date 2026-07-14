from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    send_from_directory,
    session
)

from werkzeug.utils import secure_filename
import os
import uuid

app = Flask(__name__)
app.secret_key = "fittrack-secret-key"

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

activities = []

users = [
    {
        "username": "admin",
        "password": "admin123",
        "role": "admin"
    }
]


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        for user in users:

            if (
                user["username"] == username
                and user["password"] == password
            ):

                session["username"] = username
                session["role"] = user["role"]

                return redirect(url_for("index"))

        flash("Username atau password salah")

    return render_template("login.html")


@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))


@app.route("/")
def index():

    if "username" not in session:
        return redirect(url_for("login"))

    return render_template(
        "index.html",
        activities=activities
    )


@app.route("/add", methods=["GET", "POST"])
def add():

    if "username" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        duration = request.form.get("duration", "").strip()

        if not name:
            flash("Nama aktivitas wajib diisi.")
            return redirect(url_for("add"))

        if not duration.isdigit():
            flash("Durasi harus berupa angka.")
            return redirect(url_for("add"))

        photo_url = ""

        file = request.files.get("photo")

        if file and file.filename:

            filename = secure_filename(file.filename)

            ext = os.path.splitext(filename)[1]

            unique_name = f"{uuid.uuid4().hex}{ext}"

            save_path = os.path.join(
                UPLOAD_FOLDER,
                unique_name
            )

            file.save(save_path)

            photo_url = url_for(
                "uploaded_file",
                filename=unique_name
            )

        activities.append({
            "name": name,
            "duration": duration,
            "photo": photo_url
        })

        flash("Data berhasil ditambahkan.")
        return redirect(url_for("index"))

    return render_template("add.html")


@app.route("/uploads/<filename>")
def uploaded_file(filename):

    return send_from_directory(
        UPLOAD_FOLDER,
        filename
    )


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )