from flask import Flask, jsonify
from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)
app.json.ensure_ascii = False


MONGO_URI = os.getenv("MONGO_URI")

conexion = MongoClient(MONGO_URI)

db = conexion["CURSOS_CTPI_2026-ANDREA"]

coleccion = db["APRENDICES_MONTERO"]


@app.route("/api/cantidadAprendices")
def cantidadAprendices():

    cantidad = coleccion.count_documents({})

    return jsonify({
        "CantidadAprendices": cantidad
    })


@app.route("/api/campos")
def campos():

    documento = coleccion.find_one()

    return jsonify(list(documento.keys()))


@app.route("/api/cantidadAprendices/<nivel>")
def cantidadAprendicesNivel(nivel):

    cantidad = coleccion.count_documents({
        "NIVEL_DE_FORMACION": nivel
    })

    return jsonify({
        "CantidadAprendices": cantidad,
        "Nivel de formación": nivel
    })


@app.route("/api/programas/<nivel>")
def programasPorNivel(nivel):

    programas = coleccion.distinct(
        "PROGRAMA",
        {"NIVEL_DE_FORMACION": nivel}
    )

    return jsonify(programas)


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)