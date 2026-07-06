from flask import Flask, render_template, request, redirect, url_for
from pymongo import MongoClient
import os
from dotenv import load_dotenv
from bson.objectid import ObjectId

load_dotenv()
uri = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
cliente = MongoClient(uri)

db = cliente["sena_clientes"]
coleccion = db["aprendices"]

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        nombre = request.form.get('nombre')
        edad = request.form.get('edad')
        ciudad = request.form.get('ciudad')
        programa = request.form.get('programa')
        estado = request.form.get('estado')
        if nombre and edad:
            try:
                edad_int = int(edad)
                nuevo = {
                    "nombre": nombre,
                    "edad": edad_int,
                    "ciudad": ciudad or "No especificada",
                    "programa": programa or "No especificado",
                    "estado": estado or "Activo"
                }
                coleccion.insert_one(nuevo)
            except ValueError:
                pass
        return redirect(url_for('index'))

    documentos = list(coleccion.find())

    # Cálculo de estadísticas
    total = len(documentos)
    activos = len([doc for doc in documentos if doc.get('estado', '').lower() == 'activo'])
    edades = [doc['edad'] for doc in documentos if 'edad' in doc]
    edad_max = max(edades) if edades else 0
    edad_min = min(edades) if edades else 0
    ciudad_palmira = len([doc for doc in documentos if doc.get('ciudad', '').lower() == 'palmira'])
    ciudad_cali = len([doc for doc in documentos if doc.get('ciudad', '').lower() == 'cali'])

    return render_template(
        'index.html',
        documentos=documentos,
        total=total,
        activos=activos,
        edad_max=edad_max,
        edad_min=edad_min,
        ciudad_palmira=ciudad_palmira,
        ciudad_cali=ciudad_cali
    )

@app.route('/eliminar/<id>')
def eliminar(id):
    coleccion.delete_one({"_id": ObjectId(id)})
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)