#importar flask 
# flask cors para conectar con el sevidro 
# pymysql para concentar con la base de datos 
from flask import Flask,jsonify , request
from flask_cors import CORS
import pymysql

app = Flask(__name__)
CORS(app) #permite que react llame sin bloqueos (a la appi)

# conection de base de datos 
def get_connection():
    return pymysql.connect(
        host="127.0.0.2",
        user="root",
        password="1234",
        database="Activos",
        charset="utf8mb4",
        cursorclass= pymysql.cursors.DictCursor #cursors me permite hacer ssentencias en pymysql 
    ) 


# Enetpoint : es una URL de tu appi que ejecuta una funcion y devulve una tespuesta en nuestro caso el primer enetponint /Activos 
# with : reprensenta un content manayer, (crea un contexto/inicia un codigo y lo cierra)

# endpoint para obtener todos los activos 
@app.route("/Activos", methods=["GET", "POST"])
def manage_activos():
    conn = get_connection()
    if request.method == 'POST':
        data = request.get_json()
        with conn.cursor() as cursor:
            # Note: Assuming DB column is 'nombreActivo' based on previous GET response, 
            # but user code used 'nombre'. I will use 'nombreActivo' to match the JSON key 
            # and likely the DB schema if it matches the GET response keys.
            # If DB column is actually 'nombre', I'll need to change the SQL column name but keep data["nombreActivo"]
            # Let's assume DB column is 'nombreActivo' for now.
            SQL = "INSERT INTO activos (nombreActivo, Ubicacion, estado) VALUES (%s, %s, %s)"
            cursor.execute(SQL, (data["nombreActivo"], data["ubicacion"], data["estado"]))
        conn.commit()
        conn.close()
        return jsonify({"message": "Activo creado exitosamente"})
    else:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM activos")
            rows = cursor.fetchall()
        conn.close()
        return jsonify(rows)


if __name__ == "__main__":
    app.run(debug=True)