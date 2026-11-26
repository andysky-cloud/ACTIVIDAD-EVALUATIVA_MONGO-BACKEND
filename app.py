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


@app.route("/api/aprendicesADSO")
def aprendicesADSO():

    aprendices = list(coleccion.find(
        {
            "PROGRAMA": "ANALISIS Y DESARROLLO DE SOFTWARE.",
            "ESTADO_APRENDIZ": "Certificado"
        },
        {
            "_id": 0,
            "FICHA": 1,
            "NOMBRE": 1,
            "PRIMER_APELLIDO": 1,
            "SEGUNDO_APELLIDO": 1
        }
    ))


@app.route("/api/aprendicesFicha/<int:ficha>/<int:cantidad>")
def aprendicesFicha(ficha, cantidad):

    aprendices = list(coleccion.find(
        {
            "FICHA": ficha,
            "ESTADO_APRENDIZ": "Por certificar"
        },
        {
            "_id": 0,
            "FICHA": 1,
            "PROGRAMA": 1,
            "NUMERO_DOCUMENTO": 1,
            "NOMBRE": 1,
            "PRIMER_APELLIDO": 1,
            "SEGUNDO_APELLIDO": 1
        }
    ).sort("PRIMER_APELLIDO", -1).limit(cantidad))

    return jsonify(aprendices)


@app.route("/api/aprendicesUnificacion")
def aprendicesUnificacion():

    aprendices = list(coleccion.find(
        {
            "ESTADO_FICHA": "Terminada por unificación"
        },
        {
            "_id": 0,
            "FICHA": 1,
            "NUMERO_DOCUMENTO": 1,
            "NOMBRE": 1,
            "PRIMER_APELLIDO": 1,
            "SEGUNDO_APELLIDO": 1
        }
    ))


@app.route("/api/aprendicesPowerBI")
def aprendicesPowerBI():

    aprendices = list(coleccion.find(
        {
            "PROGRAMA": "VISUALIZACION DE DATOS USANDO POWER BI"
        },
        {
            "_id": 0,
            "PROGRAMA": 1,
            "FICHA": 1,
            "NOMBRE": 1,
            "PRIMER_APELLIDO": 1,
            "SEGUNDO_APELLIDO": 1
        }
    ))

    return jsonify(aprendices)


@app.route("/api/cantidadAprendicesPowerBI")
def cantidadAprendicesPowerBI():

    cantidad = coleccion.count_documents({
        "PROGRAMA": "VISUALIZACION DE DATOS USANDO POWER BI",
        "ESTADO_APRENDIZ": "Certificado"
    })

    return jsonify({
        "CantidadAprendices": cantidad
    })


@app.route("/aprendicesPorEstado")
def aprendicesPorEstado():

    estados = coleccion.aggregate([
        {
            "$match": {
                "FICHA": 3312932
            }
        },
        {
            "$group": {
                "_id": "$ESTADO_APRENDIZ",
                "Cantidad": {"$sum": 1}
            }
        },
        {
            "$sort": {"_id": 1}
        }
    ])
    return jsonify(list(estados))


@app.route("/api/programasComplementaria")
def programasComplementaria():

    programas = coleccion.distinct(
        "PROGRAMA",
        {"NIVEL_DE_FORMACION": "COMPLEMENTARIA VIRTUAL"}
    )

    return jsonify(programas)

if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)