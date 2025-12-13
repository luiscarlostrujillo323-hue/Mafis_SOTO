from flask import Flask, jsonify, request
from flask_cors import CORS
import pymysql

app = Flask(__name__)
CORS(app)  # Permite que React haga llamadas sin bloqueo CORS

# Conexión a la base de datos
def get_connection():
    return pymysql.connect(
        host="127.0.0.2",  # Cambia según tu configuración
        user="root",
        password="1234",
        database="Activos",
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor
    )

# Obtener todos los activos y crear uno nuevo
@app.route("/Activos", methods=["GET", "POST"])
def manage_activos():
    conn = get_connection()
    if request.method == "POST":
        data = request.get_json()
        with conn.cursor() as cursor:
            SQL = "INSERT INTO activos (nombreActivo, Ubicacion, estado) VALUES (%s, %s, %s)"
            cursor.execute(SQL, (data["nombreActivo"], data["ubicacion"], data["estado"]))
        conn.commit()
        conn.close()
        return jsonify({"message": "Activo creado exitosamente"})
    else:  # GET
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM activos")
            rows = cursor.fetchall()
        conn.close()
        return jsonify(rows)

# Editar o eliminar un activo por ID
@app.route("/Activos/<int:id>", methods=["PUT", "DELETE"])
def modify_activo(id):
    conn = get_connection()
    
    if request.method == "PUT":
        data = request.get_json()
        with conn.cursor() as cursor:
            SQL = "UPDATE activos SET nombreActivo=%s, Ubicacion=%s, estado=%s WHERE id=%s"
            cursor.execute(SQL, (data["nombreActivo"], data["ubicacion"], data["estado"], id))
        conn.commit()
        conn.close()
        return jsonify({"message": "Activo actualizado exitosamente"})

    elif request.method == "DELETE":
        with conn.cursor() as cursor:
            SQL = "DELETE FROM activos WHERE id=%s"
            cursor.execute(SQL, (id,))
        conn.commit()
        conn.close()
        return jsonify({"message": "Activo eliminado exitosamente"})


#REPORTE DE FALLAS
# ---------- REPORTES DE FALLA ----------
# 1. Listar con JOIN al nombre del activo
@app.route('/reportes')
def get_reportes():
    conn = get_connection()
    with conn.cursor() as cursor:
        sql = """
            SELECT r.id, r.activo_id, a.nombreActivo, r.descripcion, r.prioridad, r.estado, r.fecha
            FROM reportes_falla r
            JOIN activos a ON a.id = r.activo_id
            ORDER BY r.fecha DESC
        """
        cursor.execute(sql)
        rows = cursor.fetchall()
    conn.close()
    return jsonify(rows)

# 2. Crear reporte (fecha se genera sola)
@app.route('/reportes', methods=['POST'])
def crear_reporte():
    data = request.get_json()
    conn = get_connection()
    with conn.cursor() as cursor:
        sql = "INSERT INTO reportes_falla (activo_id, descripcion, prioridad, estado) VALUES (%s, %s, %s, %s)"
        cursor.execute(sql, (data['activo_id'], data['descripcion'], data['prioridad'], 'Reportado'))
        conn.commit()
    conn.close()
    return jsonify({'msg': 'Reporte creado'}), 201

# 3. Editar reporte
@app.route('/reportes/<int:id>', methods=['PUT'])
def actualizar_reporte(id):
    data = request.get_json()
    conn = get_connection()
    with conn.cursor() as cursor:
        sql = "UPDATE reportes_falla SET activo_id=%s, descripcion=%s, prioridad=%s, estado=%s WHERE id=%s"
        filas = cursor.execute(sql, (data['activo_id'], data['descripcion'], data['prioridad'], data['estado'], id))
        conn.commit()
    conn.close()
    if filas == 0:
        return jsonify({'error': 'Not found'}), 404
    return jsonify({'msg': 'Actualizado'})

# 4. Eliminar reporte (solo si no tiene órdenes asociadas)
@app.route('/reportes/<int:id>', methods=['DELETE'])
def borrar_reporte(id):
    conn = get_connection()
    with conn.cursor() as cursor:
        # Verificar si hay órdenes asociadas (preparado para futuro)
        cursor.execute("SELECT COUNT(*) AS total FROM ordenes_trabajo WHERE reporte_id = %s", (id,))
        count = cursor.fetchone()['total']
        if count > 0:
            conn.close()
            return jsonify({'error': 'No se puede eliminar: tiene órdenes asociadas'}), 409

        filas = cursor.execute("DELETE FROM reportes_falla WHERE id=%s", (id,))
        conn.commit()
    conn.close()
    if filas == 0:
        return jsonify({'error': 'Not found'}), 404
    return jsonify({'msg': 'Borrado'})

# 5. Preflight para evitar bloqueo CORS
@app.route('/reportes/<int:id>', methods=['OPTIONS'])
def options_reporte(id):
    return '', 200


# ---------- USUARIOS -------------
# 1. Listar
@app.route('/usuarios')
def get_usuarios():
    conn = get_connection()
    with conn.cursor() as cursor:
        cursor.execute("SELECT id, nombre, email, rol, fecha_registro FROM usuarios ORDER BY id DESC")
        rows = cursor.fetchall()
    conn.close()
    return jsonify(rows)

# 2. Crear (password en texto plano por ahora, más adelante hash)
@app.route('/usuarios', methods=['POST'])
def crear_usuario():
    data = request.get_json()
    conn = get_connection()
    with conn.cursor() as cursor:
        sql = "INSERT INTO usuarios (nombre, email, password_hash, rol) VALUES (%s, %s, %s, %s)"
        cursor.execute(sql, (data['nombre'], data['email'], data['password'], data['rol']))
        conn.commit()
    conn.close()
    return jsonify({'msg': 'Usuario creado'}), 201

# 3. Editar
@app.route('/usuarios/<int:id>', methods=['PUT'])
def actualizar_usuario(id):
    data = request.get_json()
    conn = get_connection()
    with conn.cursor() as cursor:
        sql = "UPDATE usuarios SET nombre=%s, email=%s, password_hash=%s, rol=%s WHERE id=%s"
        filas = cursor.execute(sql, (data['nombre'], data['email'], data['password'], data['rol'], id))
        conn.commit()
    conn.close()
    if filas == 0:
        return jsonify({'error': 'Not found'}), 404
    return jsonify({'msg': 'Actualizado'})

# 4. Eliminar (solo si no tiene órdenes asociadas)
@app.route('/usuarios/<int:id>', methods=['DELETE'])
def borrar_usuario(id):
    conn = get_connection()
    with conn.cursor() as cursor:
        # Verificar si tiene órdenes asociadas (preparado para futuro)
        cursor.execute("SELECT COUNT(*) AS total FROM ordenes_trabajo WHERE usuario_id = %s", (id,))
        count = cursor.fetchone()['total']
        if count > 0:
            conn.close()
            return jsonify({'error': 'No se puede eliminar: tiene órdenes asociadas'}), 409

        filas = cursor.execute("DELETE FROM usuarios WHERE id=%s", (id,))
        conn.commit()
    conn.close()
    if filas == 0:
        return jsonify({'error': 'Not found'}), 404
    return jsonify({'msg': 'Borrado'})

# 5. Preflight CORS
@app.route('/usuarios/<int:id>', methods=['OPTIONS'])
def options_usuario(id):
    return '', 200


if __name__ == "__main__":
    app.run(debug=True)
