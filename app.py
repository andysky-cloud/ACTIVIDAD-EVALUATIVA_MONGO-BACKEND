"""API Flask para las consultas de la actividad de MongoDB."""

import os
import re
import unicodedata

from dotenv import load_dotenv
from flask import Flask, jsonify, request
from pymongo import DESCENDING, MongoClient

load_dotenv()

PROJECTION_DATOS_PERSONA = {
    "_id": 0,
    "FICHA": 1,
    "PROGRAMA": 1,
    "NUMERO_DOCUMENTO": 1,
    "NOMBRE": 1,
    "PRIMER_APELLIDO": 1,
    "SEGUNDO_APELLIDO": 1,
}
PROJECTION_ADSO_CERTIFICADOS = {
    "_id": 0,
    "FICHA": 1,
    "NOMBRE": 1,
    "PRIMER_APELLIDO": 1,
    "SEGUNDO_APELLIDO": 1,
}
PROJECTION_IDENTIFICACION = {
    "_id": 0,
    "FICHA": 1,
    "NUMERO_DOCUMENTO": 1,
    "NOMBRE": 1,
    "PRIMER_APELLIDO": 1,
    "SEGUNDO_APELLIDO": 1,
}
PROJECTION_POWER_BI = {
    "_id": 0,
    "PROGRAMA": 1,
    "FICHA": 1,
    "NOMBRE": 1,
    "PRIMER_APELLIDO": 1,
    "SEGUNDO_APELLIDO": 1,
}
ESTADOS_ACTIVIDAD = [
    "Formacion",
    "Por certificar",
    "Certificado",
    "Retiro voluntario",
    "Traslado",
    "Aplazado",
    "Cancelado",
]
PROGRAMA_POWER_BI = "VISUALIZACION DE DATOS USANDO POWER BI"
PROGRAMA_ADSO_REGEX = r"ANALISIS\s+Y\s+DESARROLLO\s+DE\s+SOFTWARE"


def normalizar_texto(texto):
    """Compara texto ignorando mayúsculas, espacios y tildes."""
    normalizado = unicodedata.normalize("NFD", texto.strip().casefold())
    return "".join(caracter for caracter in normalizado if not unicodedata.combining(caracter))


def coincidencia_exacta_insensible(texto):
    """Construye una expresión regular exacta, sin distinguir mayúsculas."""
    return {"$regex": f"^{re.escape(texto.strip())}$", "$options": "i"}


def crear_filtro_programa(nombre):
    """Permite buscar un programa por nombre exacto o por la sigla ADSO."""
    if nombre.strip().casefold() == "adso":
        return {"$regex": PROGRAMA_ADSO_REGEX, "$options": "i"}
    return coincidencia_exacta_insensible(nombre)


def create_app(collection=None):
    """Crea Flask; permite inyectar una colección en pruebas sin Atlas."""
    app = Flask(__name__)
    client = None

    if collection is None:
        uri = os.getenv("MONGO_URI", "").strip()
        database_name = os.getenv("MONGO_DB", "").strip()
        collection_name = os.getenv("MONGO_COLLECTION", "").strip()
        if not uri or not database_name or not collection_name:
            raise RuntimeError(
                "Configura MONGO_URI, MONGO_DB y MONGO_COLLECTION en el archivo .env"
            )
        client = MongoClient(uri, serverSelectionTimeoutMS=8000)
        collection = client[database_name][collection_name]

    app.extensions["mongo_client"] = client
    app.extensions["aprendices_collection"] = collection

    @app.get("/")
    def inicio():
        return jsonify({
            "mensaje": "API de consultas de aprendices CTPI",
            "documentacion": "Consulta README.md para ver rutas y ejemplos.",
        })

    @app.get("/api/aprendices/cantidad")
    def cantidad_aprendices():
        return jsonify({"cantidad": collection.count_documents({})})

    @app.get("/api/aprendices/cantidad-por-nivel")
    def cantidad_por_nivel():
        pipeline = [
            {"$match": {"NIVEL_DE_FORMACION": {"$nin": [None, ""]}}},
            {"$group": {
                "_id": "$NIVEL_DE_FORMACION",
                "cantidad": {"$sum": 1},
            }},
            {"$sort": {"_id": 1}},
        ]
        resultados = collection.aggregate(pipeline)
        return jsonify([
            {"nivel_formacion": fila["_id"], "cantidad": fila["cantidad"]}
            for fila in resultados
        ])

    @app.get("/api/programas/nivel/<path:nivel>")
    def programas_por_nivel(nivel):
        filtro = {"NIVEL_DE_FORMACION": coincidencia_exacta_insensible(nivel)}
        nombres = collection.distinct("PROGRAMA", filtro)
        return jsonify(sorted(set(nombre for nombre in nombres if nombre)))

    @app.get("/api/programas/complementaria-virtual")
    def programas_complementaria_virtual():
        filtro = {
            "NIVEL_DE_FORMACION": coincidencia_exacta_insensible(
                "COMPLEMENTARIA VIRTUAL"
            )
        }
        nombres = collection.distinct("PROGRAMA", filtro)
        return jsonify(sorted(set(nombre for nombre in nombres if nombre)))

    @app.get("/api/aprendices/adso/certificados")
    def aprendices_adso_certificados():
        filtro = {
            "PROGRAMA": {"$regex": PROGRAMA_ADSO_REGEX, "$options": "i"},
            "ESTADO_APRENDIZ": "Certificado",
        }
        filas = list(collection.find(filtro, PROJECTION_ADSO_CERTIFICADOS))
        return jsonify(filas)

    @app.get("/api/aprendices/ficha/<ficha>/por-certificar/<int:cantidad>")
    def aprendices_por_certificar(ficha, cantidad):
        if cantidad < 1 or cantidad > 500:
            return jsonify({"error": "La cantidad debe estar entre 1 y 500."}), 400
        filtro = {
            "FICHA": ficha,
            "ESTADO_APRENDIZ": coincidencia_exacta_insensible("Por certificar"),
        }
        cursor = collection.find(filtro, PROJECTION_DATOS_PERSONA)
        filas = list(cursor.sort([
            ("PRIMER_APELLIDO", DESCENDING),
            ("SEGUNDO_APELLIDO", DESCENDING),
        ]).limit(cantidad))
        return jsonify(filas)

    @app.get("/api/aprendices/terminada-unificacion")
    def aprendices_ficha_terminada_unificacion():
        nombre_programa = request.args.get("programa", "ADSO")
        filtro = {
            "ESTADO_FICHA": coincidencia_exacta_insensible(
                "Terminada por unificación"
            ),
            "PROGRAMA": crear_filtro_programa(nombre_programa),
        }
        filas = list(collection.find(filtro, PROJECTION_IDENTIFICACION))
        return jsonify(filas)

    @app.get("/api/aprendices/programa/power-bi")
    def aprendices_power_bi():
        filtro = {"PROGRAMA": coincidencia_exacta_insensible(PROGRAMA_POWER_BI)}
        filas = list(collection.find(filtro, PROJECTION_POWER_BI))
        return jsonify(filas)

    @app.get("/api/aprendices/programa/power-bi/certificados/cantidad")
    def cantidad_power_bi_certificados():
        filtro = {
            "PROGRAMA": coincidencia_exacta_insensible(PROGRAMA_POWER_BI),
            "ESTADO_APRENDIZ": "Certificado",
        }
        return jsonify({"cantidad": collection.count_documents(filtro)})

    @app.get("/api/aprendices/ficha/<ficha>/estado/<path:estado>")
    def aprendices_ficha_por_estado(ficha, estado):
        estado_valido = next(
            (opcion for opcion in ESTADOS_ACTIVIDAD
             if normalizar_texto(opcion) == normalizar_texto(estado)),
            None,
        )
        if estado_valido is None:
            return jsonify({"error": "Estado no válido.", "estados": ESTADOS_ACTIVIDAD}), 400
        filtro = {
            "FICHA": ficha,
            "ESTADO_APRENDIZ": coincidencia_exacta_insensible(estado_valido),
        }
        filas = list(collection.find(filtro, PROJECTION_IDENTIFICACION))
        return jsonify(filas)

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="127.0.0.1", port=5000, debug=True)
