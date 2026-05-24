from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
from datetime import datetime
import os

app = Flask(__name__)

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "static", "uploads")

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(BASE_DIR, "database.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["UPLOAD_FOLDER"] = UPLOAD_DIR

db = SQLAlchemy(app)


class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    olay_no = db.Column(db.String(50))
    tarih = db.Column(db.String(50))
    bolum = db.Column(db.String(100))
    olay_tipi = db.Column(db.String(100))
    proje_no = db.Column(db.String(100))
    parca_no = db.Column(db.String(100))
    malzeme_adi = db.Column(db.String(200))
    parca_akisi = db.Column(db.String(100))
    asama = db.Column(db.String(100))
    aciklama = db.Column(db.Text)
    bilgi_alinan_kisi = db.Column(db.String(100))
    kimde = db.Column(db.String(100))
    sorumlu_bolum = db.Column(db.String(100))
    durum = db.Column(db.String(100))
    oncelik = db.Column(db.String(100))
    aksiyon = db.Column(db.Text)
    fotograf = db.Column(db.String(300))


@app.route("/")
def index():
    durum = request.args.get("durum")
    bolum = request.args.get("bolum")
    oncelik = request.args.get("oncelik")
    search = request.args.get("search")

    query = Event.query

    if durum:
        query = query.filter_by(durum=durum)

    if bolum:
        query = query.filter_by(bolum=bolum)

    if oncelik:
        query = query.filter_by(oncelik=oncelik)

    if search:
        query = query.filter(
            Event.proje_no.contains(search)
            | Event.parca_no.contains(search)
            | Event.malzeme_adi.contains(search)
            | Event.aciklama.contains(search)
            | Event.bilgi_alinan_kisi.contains(search)
            | Event.kimde.contains(search)
            | Event.sorumlu_bolum.contains(search)
            | Event.aksiyon.contains(search)
        )

    events = query.order_by(Event.id.desc()).all()
    return render_template("index.html", events=events)


@app.route("/new", methods=["GET", "POST"])
def new_event():
    if request.method == "POST":
        foto = request.files.get("foto")
        filename = ""

        if foto and foto.filename:
            filename = datetime.now().strftime("%Y%m%d%H%M%S_") + secure_filename(foto.filename)
            foto.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

        total = Event.query.count() + 1

        event = Event(
            olay_no=f"O-{total:05d}",
            tarih=datetime.now().strftime("%d.%m.%Y %H:%M"),
            bolum=request.form.get("bolum"),
            olay_tipi=request.form.get("olay_tipi"),
            proje_no=request.form.get("proje_no"),
            parca_no=request.form.get("parca_no"),
            malzeme_adi=request.form.get("malzeme_adi"),
            parca_akisi=request.form.get("parca_akisi"),
            asama=request.form.get("asama"),
            aciklama=request.form.get("aciklama"),
            bilgi_alinan_kisi=request.form.get("bilgi_alinan_kisi"),
            kimde=request.form.get("kimde"),
            sorumlu_bolum=request.form.get("sorumlu_bolum"),
            durum=request.form.get("durum"),
            oncelik=request.form.get("oncelik"),
            aksiyon=request.form.get("aksiyon"),
            fotograf=filename
        )

        db.session.add(event)
        db.session.commit()
        return redirect(url_for("index"))

    return render_template("new_event.html")


@app.route("/event/<int:event_id>")
def detail(event_id):
    event = Event.query.get_or_404(event_id)
    return render_template("event_detail.html", event=event)


@app.route("/close/<int:event_id>")
def close_event(event_id):
    event = Event.query.get_or_404(event_id)
    event.durum = "Kapandı"
    db.session.commit()
    return redirect(url_for("index"))


@app.route("/reports")
def reports():
    total = Event.query.count()
    open_count = Event.query.filter(Event.durum != "Kapandı").count()
    closed_count = Event.query.filter_by(durum="Kapandı").count()
    critical_count = Event.query.filter_by(oncelik="Kritik").count()
    hydraulic_count = Event.query.filter_by(bolum="Hidrolik").count()
    altyapi_count = Event.query.filter_by(bolum="Alt Yapı").count()

    return render_template(
        "reports.html",
        total=total,
        open_count=open_count,
        closed_count=closed_count,
        critical_count=critical_count,
        hydraulic_count=hydraulic_count,
        altyapi_count=altyapi_count
    )


if __name__ == "__main__":
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    with app.app_context():
        db.create_all()

    PORT = int(os.environ.get("PORT", 5050))
    DEBUG = os.environ.get("DEBUG", "False") == "True"

    app.run(host="0.0.0.0", port=PORT, debug=DEBUG)