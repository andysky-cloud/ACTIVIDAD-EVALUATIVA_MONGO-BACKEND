from flask import Flask, jsonify
from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)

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


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)


