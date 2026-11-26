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


@app.route("/api/aprendicesPorNivel")
def aprendicesPorNivel():
    resultado = coleccion.aggregate([
        {
            "$group": {
                "_id": "$NIVEL_DE_FORMACION",
                "cantidad": {"$sum": 1}
            }
        }
    ])

    datos = []

    for registro in resultado:
        datos.append({
            "Nivel": registro["_id"],
            "Cantidad": registro["cantidad"]
        })

    return jsonify(datos)




if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)

