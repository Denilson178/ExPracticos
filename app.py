from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, abort
import mysql.connector, random, subprocess, tempfile, os
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation

app = Flask(__name__)
app.secret_key = "supersecretkey"  # Cambiar esto en producción

# Conexión a MySQL
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Larosadelfrio85",  
    database="examenes_practicos"
)

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Larosadelfrio85",
        database="examenes_practicos"
    )

# Función para obtener cursor
def get_cursor():
    return db.cursor(dictionary=True)

#pantalla inicial
@app.route("/")
def index():
    return redirect(url_for("login"))

# ===============================
# RUTA LOGIN
# ===============================
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        rol = request.form["rol"]
        email = request.form["email"]
        password = request.form["password"]

        cursor = get_cursor()
        cursor.execute("SELECT * FROM Usuarios WHERE email=%s AND rol=%s AND activo=1", (email, rol))
        usuario = cursor.fetchone()

        if usuario:
            # Verificar contraseña
            if check_password_hash(usuario["password"], password):
                # Guardar sesión
                session["id_usuario"] = usuario["id_usuario"]
                session["nombre"] = usuario["nombre"]
                session["rol"] = usuario["rol"]

                # Imprime la sesión para depurar
                print("SESSION DESPUÉS DEL LOGIN:", session)

                # Redirigir según rol
                if usuario["rol"] == "maestro":
                    return redirect(url_for("pantalla_maestro"))
                else:
                    return redirect(url_for("pantalla_alumno"))
            else:
                flash("Contraseña incorrecta ❌", "danger")
        else:
            flash("Correo no encontrado o usuario inactivo ❌", "danger")

    return render_template("login.html")

# ===============================
# REGISTRO
# ===============================
@app.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "POST":
        rol = request.form["tipo_usuario"]
        nombre = request.form["nombre"]
        apellido = request.form["apellido"]
        email = request.form["correo"]
        matricula = request.form.get("matricula") or None  # opcional para maestro
        password = request.form["contrasena"]

        # Validación matrícula para alumnos
        if rol == "alumno" and (not matricula or matricula.strip() == ""):
            flash("La matrícula es obligatoria para alumnos.", "danger")
            return redirect(url_for("registro"))

        # Hashear contraseña
        password_hash = generate_password_hash(password)

        try:
            cursor = get_cursor()
            cursor.execute(
                "INSERT INTO Usuarios (nombre, apellido, email, password, rol, activo) VALUES (%s,%s,%s,%s,%s,1)",
                (nombre, apellido, email, password_hash, rol)
            )
            db.commit()
            flash("Usuario registrado correctamente ✅", "success")
            return redirect(url_for("login"))
        except mysql.connector.Error as err:
            flash(f"Error al registrar usuario: {err}", "danger")
            return redirect(url_for("registro"))

    return render_template("registro.html")




# ===============================
# DASHBOARD MAESTRO
# ===============================
@app.route("/pantalla_maestro")
def pantalla_maestro():
    if "id_usuario" not in session or session.get("rol") != "maestro":
        return redirect(url_for("login"))

    maestro_id = session["id_usuario"]

    # Obtener datos del maestro
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT nombre, apellido FROM Usuarios WHERE id_usuario = %s", (maestro_id,))
    maestro = cursor.fetchone()

    # Obtener materias creadas por el maestro
    cursor.execute("""
        SELECT id_materia, nombre, descripcion, codigo 
        FROM Materias 
        WHERE id_maestro = %s
    """, (maestro_id,))
    materias = cursor.fetchall()

    return render_template("pantalla_maestro.html", maestro=maestro, materias=materias)

# ===============================
# Creacion de materias
@app.route("/crear_materia", methods=["POST"])
def crear_materia():
    if "id_usuario" not in session or session.get("rol") != "maestro":
        return redirect(url_for("login"))

    nombre = request.form["nombreMateria"]
    descripcion = request.form["descMateria"]
    codigo = "MAT" + str(random.randint(1000, 9999))  # código aleatorio
    maestro_id = session["id_usuario"]

    cursor = db.cursor()
    cursor.execute("""
        INSERT INTO Materias (nombre, descripcion, codigo, id_maestro)
        VALUES (%s, %s, %s, %s)
    """, (nombre, descripcion, codigo, maestro_id))
    db.commit()

    flash("Materia creada con éxito", "success")
    return redirect(url_for("pantalla_maestro"))

# =====================================================
# --- Detalle de materia ---
@app.route("/detalle_materia/<int:id_materia>")
def detalle_materia(id_materia):
    if "id_usuario" not in session or session.get("rol") != "maestro":
        return redirect(url_for("login"))

    maestro_id = session["id_usuario"]
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Info de la materia
    cursor.execute("SELECT * FROM Materias WHERE id_materia=%s AND id_maestro=%s", (id_materia, maestro_id))
    materia = cursor.fetchone()
    if not materia:
        cursor.close(); conn.close()
        abort(404)

    # Exámenes ya asignados a esta materia
    cursor.execute("""
        SELECT id_examen, titulo, fecha_aplicacion AS fecha, hora_inicio AS hora, tiempo_limite AS tiempo, limite_intentos AS intentos
        FROM Examenes
        WHERE id_materia=%s AND id_maestro=%s
        ORDER BY fecha_aplicacion DESC
    """, (id_materia, maestro_id))
    examenes = cursor.fetchall()

    # Alumnos inscritos
    cursor.execute("""
        SELECT u.id_usuario, u.nombre, u.apellido, u.email
        FROM Inscripciones i
        JOIN Usuarios u ON i.id_alumno = u.id_usuario
        WHERE i.id_materia=%s
        ORDER BY u.nombre, u.apellido
    """, (id_materia,))
    alumnos = cursor.fetchall()

    # Exámenes disponibles para asignar (del maestro actual, que aún no estén asignados a esta materia)
    cursor.execute("""
        SELECT id_examen, titulo 
        FROM Examenes
        WHERE id_maestro=%s AND id_materia!=%s
        ORDER BY titulo
    """, (maestro_id, id_materia))
    examenes_disponibles = cursor.fetchall()

    cursor.close(); conn.close()
    return render_template("detalle_materia.html",
                           materia=materia,
                           examenes=examenes,
                           alumnos=alumnos,
                           examenes_disponibles=examenes_disponibles)


# --- Agregar alumno a materia ---
@app.route("/materia/<int:id_materia>/agregar_alumno", methods=["POST"])
def agregar_alumno_materia(id_materia):
    correo = request.form["correo"]
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT id_usuario FROM Usuarios WHERE email=%s AND rol='alumno'", (correo,))
    alumno = cursor.fetchone()
    if alumno:
        # Verifica que no esté ya inscrito
        cursor.execute("SELECT id_inscripcion FROM Inscripciones WHERE id_alumno=%s AND id_materia=%s",
                       (alumno["id_usuario"], id_materia))
        if not cursor.fetchone():
            cursor.execute("INSERT INTO Inscripciones (id_alumno, id_materia) VALUES (%s, %s)",
                           (alumno["id_usuario"], id_materia))
            conn.commit()
            flash("Alumno agregado correctamente ✅", "success")
        else:
            flash("El alumno ya está inscrito ❌", "warning")
    else:
        flash("El alumno no existe ❌", "danger")

    cursor.close(); conn.close()
    return redirect(url_for("detalle_materia", id_materia=id_materia))


# --- Asignar examen a materia ---
@app.route("/materia/<int:id_materia>/asignar_examen", methods=["POST"])
def asignar_examen(id_materia):
    id_examen = request.form["id_examen"]

    # Opcionales: fecha, hora, tiempo e intentos pueden actualizar el examen
    fecha = request.form.get("fecha")
    hora = request.form.get("hora")
    tiempo = request.form.get("tiempo")
    intentos = request.form.get("intentos")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Actualiza los campos de la tabla Examenes para esta materia
    cursor.execute("""
        UPDATE Examenes
        SET id_materia=%s,
            fecha_aplicacion=%s,
            hora_inicio=%s,
            tiempo_limite=%s,
            limite_intentos=%s
        WHERE id_examen=%s AND id_maestro=%s
    """, (id_materia, fecha, hora, tiempo, intentos, id_examen, session["id_usuario"]))
    conn.commit()

    flash("Examen asignado correctamente ✅", "success")
    cursor.close(); conn.close()
    return redirect(url_for("detalle_materia", id_materia=id_materia))
# =================


# --- Calificaciones por examen (maestro) ---
@app.route("/materia/<int:materia_id>/examen/<int:examen_id>/calificaciones", methods=["GET", "POST"])
def ver_examen_calif(materia_id, examen_id):
    if "id_usuario" not in session or session.get("rol") != "maestro":
        return redirect(url_for("login"))

    maestro_id = session["id_usuario"]
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Verifica que el examen pertenezca a ese maestro y materia
    cursor.execute("""
        SELECT e.*, m.nombre AS materia_nombre
        FROM Examenes e
        JOIN Materias m ON m.id_materia = e.id_materia
        WHERE e.id_examen = %s AND e.id_materia = %s AND e.id_maestro = %s
    """, (examen_id, materia_id, maestro_id))
    examen = cursor.fetchone()
    if not examen:
        cursor.close(); conn.close()
        abort(404)

    # POST: actualizar calificación manual
    if request.method == "POST":
        intento_id = request.form.get("intento_id")
        nueva_calif_raw = request.form.get("nueva_calificacion")

        if not intento_id:
            flash("Falta el intento a actualizar.", "danger")
            return redirect(url_for("ver_examen_calif", materia_id=materia_id, examen_id=examen_id))

        try:
            nueva_calif = Decimal(nueva_calif_raw)
        except (InvalidOperation, TypeError):
            flash("La calificación debe ser numérica.", "danger")
            return redirect(url_for("ver_examen_calif", materia_id=materia_id, examen_id=examen_id))

        if nueva_calif < 0 or nueva_calif > 100:
            flash("La calificación debe estar entre 0 y 100.", "danger")
            return redirect(url_for("ver_examen_calif", materia_id=materia_id, examen_id=examen_id))

        cursor.execute("""
            SELECT ie.id_intento
            FROM Intentos_Examen ie
            JOIN Examenes e ON e.id_examen = ie.id_examen
            WHERE ie.id_intento = %s AND ie.id_examen = %s AND e.id_maestro = %s
        """, (intento_id, examen_id, maestro_id))
        if not cursor.fetchone():
            flash("No se encontró el intento a actualizar.", "danger")
            return redirect(url_for("ver_examen_calif", materia_id=materia_id, examen_id=examen_id))

        cursor.execute("""
            UPDATE Intentos_Examen
            SET calificacion_final = %s
            WHERE id_intento = %s
        """, (str(nueva_calif), intento_id))
        conn.commit()
        flash("Calificación actualizada ✅", "success")
        return redirect(url_for("ver_examen_calif", materia_id=materia_id, examen_id=examen_id))

    # GET: lista de alumnos inscritos y su último intento
    cursor.execute("""
        SELECT u.id_usuario, u.nombre, u.apellido, u.email,
               ie.id_intento, ie.calificacion_final, ie.estado
        FROM Inscripciones i
        JOIN Usuarios u ON u.id_usuario = i.id_alumno
        LEFT JOIN (
            SELECT t.*
            FROM Intentos_Examen t
            JOIN (
                SELECT id_alumno, MAX(fecha_inicio) AS max_inicio
                FROM Intentos_Examen
                WHERE id_examen = %s
                GROUP BY id_alumno
            ) last_attempt ON last_attempt.id_alumno = t.id_alumno AND last_attempt.max_inicio = t.fecha_inicio
            WHERE t.id_examen = %s
        ) ie ON ie.id_alumno = u.id_usuario
        WHERE i.id_materia = %s
        ORDER BY u.nombre, u.apellido
    """, (examen_id, examen_id, materia_id))
    alumnos_rows = cursor.fetchall()

    if not alumnos_rows:
        cursor.close(); conn.close()
        return render_template("ver_examen_calif.html",
                               examen=examen,
                               materia_id=materia_id,
                               alumnos=[])

    alumno_ids = [r["id_usuario"] for r in alumnos_rows]

    # Traer total de ejercicios del examen
    cursor.execute("SELECT COUNT(*) AS total FROM Examen_Ejercicio WHERE id_examen=%s", (examen_id,))
    total_ejercicios = cursor.fetchone()["total"]

    # Envios de código por alumno
    envios_por_alumno = {}
    if alumno_ids:
        placeholders_al = ",".join(["%s"] * len(alumno_ids))
        params = [examen_id] + alumno_ids
        cursor.execute(f"""
            SELECT ie.id_alumno,
                   ec.id_envio, ec.id_intento, ec.id_ejercicio, ej.titulo AS ejercicio_titulo,
                   ec.codigo_fuente, ec.salida_usuario, ec.compilo, ec.calificacion, ec.fecha_envio
            FROM Envios_Codigo ec
            JOIN Intentos_Examen ie ON ec.id_intento = ie.id_intento
            JOIN Ejercicios ej ON ec.id_ejercicio = ej.id_ejercicio
            WHERE ie.id_examen = %s AND ie.id_alumno IN ({placeholders_al})
            ORDER BY ie.id_alumno, ec.id_ejercicio, ec.fecha_envio DESC
        """, params)

        for row in cursor.fetchall():
            envios_por_alumno.setdefault(row["id_alumno"], []).append(row)

    # Armar lista de alumnos y calcular calificación automática
    alumnos = []
    for r in alumnos_rows:
        nombre_completo = f"{r['nombre']} {r['apellido']}".strip()
        envios_codigo = envios_por_alumno.get(r["id_usuario"], [])

        ejercicios_correctos = set()
        for envio in envios_codigo:
            if envio["compilo"] and envio["calificacion"] == 100:
                ejercicios_correctos.add(envio["id_ejercicio"])

        calif_auto = None
        if total_ejercicios > 0 and r["id_intento"]:
            calif_auto = round((len(ejercicios_correctos) / total_ejercicios) * 100, 2)

            # Guardar siempre la calificación automática
            cursor.execute("""
                UPDATE Intentos_Examen
                SET calificacion_final=%s
                WHERE id_intento=%s
            """, (calif_auto, r["id_intento"]))
            conn.commit()

        alumnos.append({
            "id_usuario": r["id_usuario"],
            "nombre": nombre_completo,
            "email": r["email"],
            "presento": bool(r["id_intento"]),
            "calificacion": calif_auto,
            "intento_id": r["id_intento"],
            "envios_codigo": envios_codigo
        })

    cursor.close(); conn.close()
    return render_template(
        "ver_examen_calif.html",
        examen=examen,
        materia_id=materia_id,
        alumnos=alumnos
    )



# ===================



# =====================
# ejercicios dashboard
@app.route("/ejercicios")
def ejercicios():
    # Verificar si hay un maestro logueado
    if "id_usuario" not in session or session.get("rol") != "maestro":
        return redirect(url_for("login"))

    id_usuario = session["id_usuario"]

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Obtener ejercicios propios del maestro
    cursor.execute("""
        SELECT * FROM Ejercicios
        WHERE id_maestro = %s
        ORDER BY fecha_creacion DESC
    """, (id_usuario,))
    ejercicios_propios = cursor.fetchall()

    # Obtener ejercicios de otros maestros
    cursor.execute("""
        SELECT e.*, u.nombre AS maestro_nombre, u.apellido AS maestro_apellido
        FROM Ejercicios e
        JOIN Usuarios u ON e.id_maestro = u.id_usuario
        WHERE e.id_maestro != %s
        ORDER BY fecha_creacion DESC
    """, (id_usuario,))
    ejercicios_otros = cursor.fetchall()

    cursor.close()
    conn.close()

    # Obtener nombre completo del maestro logueado
    nombre_maestro = session.get("nombre_completo", "Maestro")  # Puedes setearlo al hacer login

    return render_template(
        "ejercicios.html",
        ejercicios_propios=ejercicios_propios,
        ejercicios_otros=ejercicios_otros,
        nombre_maestro=nombre_maestro
    )

# Ruta para la pantalla de crear ejer
# Ruta para la pantalla de crear ejercicios
@app.route('/crear_ejercicio', methods=['GET', 'POST'])
def crear_ejercicio():
    if 'id_usuario' not in session or session.get('rol') != 'maestro':
        return redirect(url_for('login'))

    if request.method == 'POST':
        titulo = request.form['titulo']
        descripcion = request.form['descripcion']
        dificultad = request.form['dificultad']
        lenguaje = request.form['lenguaje']
        entrada = request.form.get('entrada')
        salida_esperada = request.form.get('salida_esperada')
        plantilla_codigo = request.form.get('plantilla_codigo')
        id_maestro = session['id_usuario']  # Tomamos el maestro desde la sesión

        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO Ejercicios 
                (titulo, descripcion, dificultad, id_maestro, entrada, salida_esperada, plantilla_codigo, lenguaje)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (titulo, descripcion, dificultad, id_maestro, entrada, salida_esperada, plantilla_codigo, lenguaje))
            conn.commit()
            mensaje = f'Ejercicio "{titulo}" creado correctamente.'
        except Exception as e:
            conn.rollback()
            mensaje = f'Error al crear el ejercicio: {str(e)}'
        finally:
            cursor.close()
            conn.close()

        return render_template('crear_ejercicio.html', mensaje=mensaje)

    # Si es GET, solo mostramos el formulario
    return render_template('crear_ejercicio.html')


#ruta crear examen
@app.route('/crear_examen', methods=['GET', 'POST'])
def crear_examen():
    if 'id_usuario' not in session or session.get('rol') != 'maestro':
        return redirect(url_for('login'))

    maestro_id = session['id_usuario']

    if request.method == 'POST':
        nombre = request.form['nombreExamen']
        ejercicios = request.form.getlist('ejercicios')
        grupo_id = request.form['grupo']
        fecha = request.form['fechaExamen']
        hora = request.form['horaExamen']
        tiempo = request.form['tiempoLimite']
        intentos = request.form['intentosExamen']
        descripcion = request.form['descripcion']

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO examenes (id_maestro, id_materia, titulo, descripcion, fecha_aplicacion, hora_inicio, tiempo_limite, limite_intentos)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (maestro_id, grupo_id, nombre, descripcion, fecha, hora, tiempo, intentos))

        examen_id = cursor.lastrowid

        # Insertar ejercicios vinculados
        for ej in ejercicios:
            cursor.execute("INSERT INTO examen_ejercicio (id_examen, id_ejercicio) VALUES (%s, %s)", (examen_id, ej))

        conn.commit()
        cursor.close()
        conn.close()

        flash("Examen creado con éxito", "success")
        return redirect(url_for('pantalla_maestro',mensaje="creado"))

    # GET: mostrar formulario
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM ejercicios WHERE id_maestro = %s", (maestro_id,))
    ejercicios = cursor.fetchall()
    cursor.execute("SELECT * FROM materias WHERE id_maestro = %s", (maestro_id,))
    materias = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template('crear_examen.html', ejercicios=ejercicios, materias=materias)


#Ruta perfil del maestro
@app.route('/perfil_maestro', methods=['GET','POST'])
def perfil_maestro():
    if 'id_usuario' not in session or session.get('rol') != 'maestro':
        return redirect(url_for('login'))

    maestro_id = session['id_usuario']
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':
        if 'editar' in request.form:
            nombre = request.form['nombre']
            email = request.form['email']
            password = request.form['password']

            if password:  # si escribió nueva contraseña
                hashed_pw = generate_password_hash(password)
                cursor.execute(
                    "UPDATE usuarios SET nombre=%s, email=%s, password=%s WHERE id_usuario=%s",
                    (nombre, email, hashed_pw, maestro_id)
                )
            else:
                cursor.execute(
                    "UPDATE usuarios SET nombre=%s, email=%s WHERE id_usuario=%s",
                    (nombre, email, maestro_id)
                )
            conn.commit()
            flash("Perfil actualizado correctamente ✅", "success")

        elif 'baja' in request.form:
            cursor.execute("UPDATE usuarios SET activo=FALSE WHERE id_usuario=%s", (maestro_id,))
            conn.commit()
            cursor.close()
            conn.close()
            flash("Tu cuenta ha sido desactivada ❌", "danger")
            return redirect(url_for('logout'))

    cursor.execute("SELECT * FROM usuarios WHERE id_usuario=%s", (maestro_id,))
    maestro = cursor.fetchone()
    cursor.close()
    conn.close()
    return render_template('perfil_maestro.html', maestro=maestro)





# =================================================
# DASHBOARD ALUMNO
@app.route("/pantalla_alumno")
def pantalla_alumno():
    print("SESSION EN PANTALLA ALUMNO:", session)  # <--- debug

    if "id_usuario" not in session or session.get("rol") != "alumno":
        return redirect(url_for("login"))

    alumno_id = session["id_usuario"]

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    # Obtener datos del alumno
    cursor.execute("SELECT nombre, apellido FROM Usuarios WHERE id_usuario = %s", (alumno_id,))
    alumno = cursor.fetchone()

    # Obtener materias del alumno (join con inscripciones)
    cursor.execute("""
        SELECT m.nombre, m.codigo
        FROM Materias m
        JOIN Inscripciones i ON i.id_materia = m.id_materia
        WHERE i.id_alumno = %s
    """, (alumno_id,))
    materias = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("pantalla_alumno.html", alumno=alumno, materias=materias)

# ==================== ruta inscripción con código
@app.route("/inscribirse_materia", methods=["POST"])
def inscribirse_materia():
    if "id_usuario" not in session or session.get("rol") != "alumno":
        return redirect(url_for("login"))

    alumno_id = session["id_usuario"]
    codigo = request.form.get("codigo")

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    # Buscar materia por código
    cursor.execute("SELECT id_materia FROM Materias WHERE codigo = %s", (codigo,))
    materia = cursor.fetchone()

    if not materia:
        cursor.close()
        db.close()
        return jsonify({"status": "error", "message": "El código ingresado no corresponde a ninguna materia."})

    # Validar que no esté ya inscrito
    cursor.execute("SELECT * FROM Inscripciones WHERE id_alumno = %s AND id_materia = %s", (alumno_id, materia["id_materia"]))
    ya_inscrito = cursor.fetchone()
    if ya_inscrito:
        cursor.close()
        db.close()
        return jsonify({"status": "error", "message": "Ya estás inscrito en esta materia."})

    # Insertar inscripción
    cursor.execute("INSERT INTO Inscripciones (id_alumno, id_materia) VALUES (%s, %s)", (alumno_id, materia["id_materia"]))
    db.commit()

    cursor.close()
    db.close()

    return jsonify({"status": "success", "message": "Inscripción realizada correctamente."})

# Ver detalles de la materia ALUMNO
@app.route("/detalle_materia_alumno/<codigo>")
def detalle_materia_alumno(codigo):
    if "id_usuario" not in session or session.get("rol") != "alumno":
        return redirect(url_for("login"))

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT m.nombre, m.descripcion, u.nombre AS maestro_nombre, u.apellido AS maestro_apellido
        FROM Materias m
        JOIN Usuarios u ON u.id_usuario = m.id_maestro
        WHERE m.codigo = %s
    """, (codigo,))
    materia = cursor.fetchone()

    cursor.execute("""
        SELECT titulo, fecha_aplicacion
        FROM Examenes
        WHERE id_materia = (SELECT id_materia FROM Materias WHERE codigo = %s)
    """, (codigo,))
    examenes = cursor.fetchall()

    cursor.close()
    db.close()

    return jsonify({"materia": materia, "examenes": examenes})


# ======================= Termina dashboard alumno

# ===============================
# RUTA LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    flash("Sesión cerrada ✅", "success")
    return redirect(url_for("login"))

# =================================
#ruta examenes del alumno
@app.route("/examenes_alumno")
def examenes_alumno():
    if "id_usuario" not in session or session.get("rol") != "alumno":
        return redirect(url_for("login"))

    id_alumno = session["id_usuario"]

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
        SELECT 
            m.id_materia, 
            m.nombre AS materia_nombre, 
            m.codigo, 
            e.id_examen, 
            e.titulo, 
            e.fecha_aplicacion,
            CASE 
                WHEN e.fecha_aplicacion >= CURDATE() THEN 'Activo'
                ELSE 'Inactivo'
            END AS estado_examen,
            COALESCE(ie.estado, 'no_intentado') AS estado_intento
        FROM Inscripciones i
        JOIN Materias m ON i.id_materia = m.id_materia
        JOIN Examenes e ON m.id_materia = e.id_materia
        LEFT JOIN Intentos_Examen ie 
            ON ie.id_examen = e.id_examen AND ie.id_alumno = i.id_alumno
        WHERE i.id_alumno = %s
        ORDER BY m.nombre, e.fecha_aplicacion
    """
    cursor.execute(query, (id_alumno,))
    examenes = cursor.fetchall()

    conn.close()

    # Agrupar por materia para que en el HTML se vea ordenado
    materias_dict = {}
    for ex in examenes:
        materia_id = ex["id_materia"]
        if materia_id not in materias_dict:
            materias_dict[materia_id] = {
                "nombre": ex["materia_nombre"],
                "codigo": ex["codigo"],
                "examenes": []
            }
        materias_dict[materia_id]["examenes"].append(ex)

    return render_template("examenes_alumno.html",
                           alumno=session["nombre"], 
                           materias=list(materias_dict.values()))

# ----------------------
# Ruta: presentar examen
# ----------------------
@app.route("/presentar_examen/<int:id_examen>")
def presentar_examen(id_examen):
    if "id_usuario" not in session or session.get("rol") != "alumno":
        return redirect(url_for("login"))

    id_alumno = session["id_usuario"]
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True, buffered=True)

    # Verificar intentos existentes
    cursor.execute("""
        SELECT COUNT(*) AS total 
        FROM Intentos_Examen 
        WHERE id_examen=%s AND id_alumno=%s
    """, (id_examen, id_alumno))
    total_intentos = cursor.fetchone()["total"]

    cursor.execute("SELECT id_examen, limite_intentos, titulo, descripcion FROM Examenes WHERE id_examen=%s", (id_examen,))
    examen = cursor.fetchone()
    if not examen:
        return "Examen no encontrado", 404

    if total_intentos >= examen["limite_intentos"]:
        conn.close()
        return f"Ya alcanzaste el límite de intentos para este examen ({examen['limite_intentos']})"

    # Crear intento nuevo si no existe en curso
    cursor.execute("""
        SELECT * FROM Intentos_Examen 
        WHERE id_examen=%s AND id_alumno=%s AND estado='en_curso'
    """, (id_examen, id_alumno))
    intento = cursor.fetchone()

    cursor.execute("""
        SELECT * FROM Intentos_Examen 
        WHERE id_examen=%s AND id_alumno=%s
        ORDER BY fecha_inicio DESC
        LIMIT 1
    """, (id_examen, id_alumno))
    intento = cursor.fetchone()

    # Verificar si ya fue finalizado
    if intento and intento["estado"] == "terminado":
        conn.close()
        flash(f"Ya has finalizado este examen. Calificación: {intento.get('calificacion_final', 'N/A')}", "info")
        return redirect(url_for("examenes_alumno"))

    # Si no hay intento en curso, crear uno nuevo
    if not intento or intento["estado"] != "en_curso":
        cursor.execute("INSERT INTO Intentos_Examen (id_examen, id_alumno) VALUES (%s, %s)", (id_examen, id_alumno))
        conn.commit()
        intento_id = cursor.lastrowid
    else:
        intento_id = intento["id_intento"]



    # Traer ejercicios del examen
    cursor.execute("""
        SELECT ee.id_examen_ejercicio, e.id_ejercicio, e.titulo, e.descripcion
        FROM Examen_Ejercicio ee
        JOIN Ejercicios e ON ee.id_ejercicio = e.id_ejercicio
        WHERE ee.id_examen = %s
    """, (id_examen,))
    ejercicios = cursor.fetchall()

    # Revisar qué ejercicios ya fueron respondidos en Envios_Codigo
    for ej in ejercicios:
        cursor.execute("""
            SELECT COUNT(*) as respondido
            FROM Envios_Codigo
            WHERE id_intento=%s AND id_ejercicio=%s
        """, (intento_id, ej["id_ejercicio"]))
        ej["respondido"] = cursor.fetchone()["respondido"] > 0

    conn.close()

    return render_template("presentar_examen.html",
                           alumno=session["nombre"],
                           examen=examen,
                           ejercicios=ejercicios,
                           intento_id=intento_id)


# ===========================
#Ruta Finalizar examen
# ===========================
@app.route("/finalizar_examen/<int:id_intento>", methods=["POST"])
def finalizar_examen(id_intento):
    if "id_usuario" not in session or session.get("rol") != "alumno":
        return jsonify({"ok": False, "mensaje": "No autorizado."}), 403

    id_alumno = session["id_usuario"]
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Verificar que el intento pertenece al alumno
    cursor.execute("""
        SELECT id_examen FROM Intentos_Examen
        WHERE id_intento = %s AND id_alumno = %s
    """, (id_intento, id_alumno))
    intento = cursor.fetchone()

    if not intento:
        conn.close()
        return jsonify({"ok": False, "mensaje": "Intento no válido."})

    # Calcular calificación final
    cursor.execute("""
        SELECT COUNT(*) AS total FROM Envios_Codigo WHERE id_intento = %s
    """, (id_intento,))
    total = cursor.fetchone()["total"]

    cursor.execute("""
        SELECT COUNT(*) AS correctos 
        FROM Envios_Codigo 
        WHERE id_intento = %s AND calificacion >= 70
    """, (id_intento,))
    correctos = cursor.fetchone()["correctos"]

    calificacion_final = round((correctos / total) * 100, 2) if total > 0 else 0.0

    # Actualizar intento
    cursor.execute("""
        UPDATE Intentos_Examen
        SET calificacion_final = %s,
            fecha_fin = NOW(),
            estado = 'terminado'
        WHERE id_intento = %s
    """, (calificacion_final, id_intento))

    conn.commit()
    conn.close()

    # ✅ Respuesta JSON esperada por tu JS
    return jsonify({
        "ok": True,
        "mensaje": f"Examen enviado correctamente. Calificación final: {calificacion_final}"
    })




# ruta para calificaciones del alumno
@app.route("/calificaciones_alumno")
def calif_alumno():
    if "id_usuario" not in session or session.get("rol") != "alumno":
        return redirect(url_for("login"))

    alumno_id = session["id_usuario"]
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Obtener exámenes presentados por el alumno, con info de la materia
    cursor.execute("""
        SELECT m.id_materia, m.nombre AS materia, e.id_examen, e.titulo AS examen,
               ie.calificacion_final AS calificacion, e.fecha_aplicacion AS fecha, e.hora_inicio AS hora
        FROM Intentos_Examen ie
        JOIN Examenes e ON e.id_examen = ie.id_examen
        JOIN Materias m ON m.id_materia = e.id_materia
        WHERE ie.id_alumno = %s
        ORDER BY m.nombre, e.fecha_aplicacion DESC
    """, (alumno_id,))
    examenes_rows = cursor.fetchall()
    cursor.close()
    conn.close()

    # Agrupar exámenes por materia
    materias = {}
    for row in examenes_rows:
        materia = row['materia']
        if materia not in materias:
            materias[materia] = []
        materias[materia].append(row)

    return render_template("calif_alumno.html", materias=materias)

#ruta perfil del alumno
@app.route('/perfil_alumno', methods=['GET','POST'])
def perfil_alumno():
    if 'id_usuario' not in session or session.get('rol') != 'alumno':
        return redirect(url_for('login'))

    alumno_id = session['id_usuario']
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':
        if 'editar' in request.form:
            nombre = request.form['nombre']
            email = request.form['email']
            password = request.form['password']

            if password:  # si escribió nueva contraseña
                hashed_pw = generate_password_hash(password)
                cursor.execute(
                    "UPDATE usuarios SET nombre=%s, email=%s, password=%s WHERE id_usuario=%s",
                    (nombre, email, hashed_pw, alumno_id)
                )
            else:
                cursor.execute(
                    "UPDATE usuarios SET nombre=%s, email=%s WHERE id_usuario=%s",
                    (nombre, email, alumno_id)
                )
            conn.commit()
            flash("Perfil actualizado correctamente ✅", "success")

        elif 'baja' in request.form:
            cursor.execute("UPDATE usuarios SET activo=FALSE WHERE id_usuario=%s", (alumno_id,))
            conn.commit()
            cursor.close()
            conn.close()
            flash("Tu cuenta ha sido desactivada ❌", "danger")
            return redirect(url_for('logout'))

    cursor.execute("SELECT * FROM usuarios WHERE id_usuario=%s", (alumno_id,))
    alumno = cursor.fetchone()
    cursor.close()
    conn.close()
    return render_template('perfil_alumno.html', alumno=alumno)

# =========================
# Ruta editor de código
@app.route("/editor_codigo/<int:id_examen>/<int:id_ejercicio>")
def editor_codigo(id_examen, id_ejercicio):
    if "id_usuario" not in session:
        return redirect(url_for("login"))

    id_alumno = session["id_usuario"]

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True, buffered=True)

    try:
        # Obtener ejercicio
        cursor.execute("""
            SELECT *
            FROM Ejercicios
            WHERE id_ejercicio = %s
        """, (id_ejercicio,))
        ejercicio = cursor.fetchone()
        if not ejercicio:
            return "Ejercicio no encontrado", 404
        
        # Obtener examen (solo límite de intentos)
        cursor.execute("SELECT limite_intentos FROM Examenes WHERE id_examen=%s", (id_examen,))
        examen = cursor.fetchone()

        # Verificar intento en curso
        cursor.execute("""
            SELECT * FROM Intentos_Examen
            WHERE id_examen = %s AND id_alumno = %s AND estado = 'en_curso'
        """, (id_examen, id_alumno))
        intento = cursor.fetchone()

        if not intento:
            # Si no existe intento, crear uno
            cursor.execute("""
                INSERT INTO Intentos_Examen (id_examen, id_alumno, fecha_inicio)
                VALUES (%s, %s, NOW())
            """, (id_examen, id_alumno))
            conn.commit()
            intento_id = cursor.lastrowid
        else:
            intento_id = intento["id_intento"]

        # Traer historial de envíos del alumno para este intento y ejercicio
        cursor.execute("""
            SELECT id_envio, fecha_envio AS fecha, calificacion, compilo, salida_usuario
            FROM Envios_Codigo
            WHERE id_intento = %s AND id_ejercicio = %s
            ORDER BY fecha_envio DESC
        """, (intento_id, id_ejercicio)) 
        envios = cursor.fetchall()

            # Contar envíos realizados por este alumno en este ejercicio
        cursor.execute("""
            SELECT COUNT(*) AS usados
            FROM Envios_Codigo
            WHERE id_intento=%s AND id_ejercicio=%s
        """, (intento_id, id_ejercicio))
        usados = cursor.fetchone()["usados"]

        # Plantilla por defecto si no hay
        if not ejercicio.get("plantilla_codigo"):
            default_templates = {
                "python": "# escribe tu solución\n",
                "javascript": "// escribe tu solución\n",
                "java": "// escribe tu solución\n",
                "csharp": "// escribe tu solución\n",
                "cpp": "// escribe tu solución\n",
                "php": "<?php\n// escribe tu solución\n?>"
            }
            ejercicio["plantilla_codigo"] = default_templates.get(ejercicio.get("lenguaje","python"), "")


        cursor.execute("""
            SELECT id_examen, titulo, descripcion, fecha_aplicacion, hora_inicio, tiempo_limite, limite_intentos
            FROM Examenes
            WHERE id_examen = %s
        """, (id_examen,))
        examen = cursor.fetchone()
        if not examen: return "Examen no encontrado" , 404
        #Calculo del tiempo restante
        if examen['hora_inicio'] is None or examen['tiempo_limite'] is None:
            remaining = 0  # o algún valor por defecto
        else:
            # hora_inicio viene como timedelta desde MySQL, sumarlo a la fecha
            hora_inicio = datetime.combine(examen['fecha_aplicacion'], datetime.min.time()) + examen['hora_inicio']
            fin = hora_inicio + timedelta(minutes=examen['tiempo_limite'])
            ahora = datetime.now()
            remaining = max(0, int((fin - ahora).total_seconds()))  # en segundos

    except Exception as e:
        conn.rollback()
        return f"Error: {str(e)}", 500
    finally:
        cursor.close()
        conn.close()

    return render_template(
        "editor_codigo.html",
        ejercicio=ejercicio,
        intento_id=intento_id,
        id_examen=id_examen,  # lo mandamos para poder volver al examen
        limite_intentos=examen["limite_intentos"],
        envios=envios,
        usados=usados,
        remaining=remaining
    )



@app.route("/guardar_envio_codigo", methods=["POST"])
def guardar_envio_codigo():
    data = request.get_json()

    required_keys = ["id_intento", "id_ejercicio", "codigo_fuente", "salida_usuario", "compilo", "calificacion"]
    if not all(k in data for k in required_keys):
        return jsonify({"error": "Faltan datos"}), 400

    id_intento = data["id_intento"]
    id_ejercicio = data["id_ejercicio"]
    codigo_fuente = data["codigo_fuente"]
    salida_usuario = data["salida_usuario"]
    compilo = data["compilo"]
    calificacion = data["calificacion"]

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # 1️⃣ Insertar en Envios_Codigo
        cursor.execute("""
            INSERT INTO Envios_Codigo
            (id_intento, id_ejercicio, codigo_fuente, salida_usuario, compilo, calificacion)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (id_intento, id_ejercicio, codigo_fuente, salida_usuario, compilo, calificacion))

        nuevo_id = cursor.lastrowid


        cursor.execute("""
            SELECT id_envio, fecha_envio, calificacion, compilo, salida_usuario
            FROM Envios_Codigo
            WHERE id_envio = %s
        """, (nuevo_id,))
        nuevo_envio = cursor.fetchone()

        conn.commit()
        cursor.close()
        conn.close()
        return jsonify(nuevo_envio), 200

    except Exception as e:
        print("Error:", e)
        return jsonify({"error": "No se pudo guardar el envío"}), 400

# Ruta para lenguajes variables
@app.route("/ejecutar_codigo", methods=["POST"])
def ejecutar_codigo():
    data = request.get_json()
    codigo = data.get("codigo", "")
    lenguaje = data.get("lenguaje", "")
    entrada = data.get("entrada", "")

    # Crear carpeta temporal segura
    with tempfile.TemporaryDirectory() as tmpdir:
        try:
            # === 🐍 PYTHON ===
            if lenguaje == "python":
                archivo = os.path.join(tmpdir, "main.py")
                with open(archivo, "w", encoding="utf-8") as f:
                    f.write(codigo)

                result = subprocess.run(
                    ["python", archivo],
                    input=entrada,
                    text=True,
                    capture_output=True,
                    timeout=10
                )

            # === ☕ JAVA ===
            elif lenguaje == "java":
                archivo = os.path.join(tmpdir, "Main.java")
                with open(archivo, "w", encoding="utf-8") as f:
                    f.write(codigo)

                # Rutas correctas
                javac_path = r"C:\Users\denil\AppData\Local\Programs\Eclipse Adoptium\jdk-21.0.9.10-hotspot\bin\javac.exe"
                java_path  = r"C:\Users\denil\AppData\Local\Programs\Eclipse Adoptium\jdk-21.0.9.10-hotspot\bin\java.exe"

                # 🟢 Compilar
                compilacion = subprocess.run(
                    [javac_path, archivo],
                    capture_output=True,
                    text=True,
                    timeout=10
                )

                if compilacion.returncode != 0:
                    return jsonify({"stdout": "", "stderr": compilacion.stderr})

                # 🟢 Ejecutar
                result = subprocess.run(
                    [java_path, "-cp", tmpdir, "Main"],
                    input=entrada,
                    text=True,
                    capture_output=True,
                    timeout=10
                )



            # === ⚙️ JAVASCRIPT (NODE) ===
            elif lenguaje == "javascript":
                archivo = os.path.join(tmpdir, "main.js")
                with open(archivo, "w", encoding="utf-8") as f:
                    f.write(codigo)

                result = subprocess.run(
                    ["node", archivo],
                    text=True,
                    capture_output=True,
                    timeout=10
                )

            # === 💻 C++ ===
            elif lenguaje == "cpp":
                archivo = os.path.join(tmpdir, "main.cpp")
                exe_name = "main_cpp.exe"
                exe_path = os.path.join(tmpdir, exe_name)

                # Guardar el código del alumno
                with open(archivo, "w", encoding="utf-8") as f:
                    f.write(codigo)

                # 🟢 Compilar dentro del directorio temporal (soluciona WinError 2)
                compilacion = subprocess.run(
                    ["C:\\msys64\\mingw64\\bin\\g++.exe", "main.cpp", "-o", exe_name],
                    cwd=tmpdir,               # 🔥 clave: trabajar dentro del tmpdir
                    capture_output=True,
                    text=True,
                    timeout=10
                )

                if compilacion.returncode != 0:
                    return jsonify({"stdout": "", "stderr": compilacion.stderr})

                # 🟢 Ejecutar el .exe ya generado dentro del tmpdir
                result = subprocess.run(
                    [exe_path],
                    text=True,
                    capture_output=True,
                    timeout=10,
                    env={"PATH": "C:\\msys64\\mingw64\\bin;" + os.environ["PATH"]}
                )



            # === 🧱 C# (.NET SDK 9) ===
            elif lenguaje == "csharp":
                proj_dir = os.path.join(tmpdir, "csproj")
                os.makedirs(proj_dir, exist_ok=True)

                # Crear proyecto de consola temporal
                subprocess.run(
                    ["dotnet", "new", "console", "-n", "App", "-o", proj_dir, "--force"],
                    capture_output=True
                )

                # Reemplazar el contenido del Program.cs con el código del alumno
                ruta_program = os.path.join(proj_dir, "Program.cs")
                with open(ruta_program, "w", encoding="utf-8") as f:
                    f.write(codigo)

                # Compilar
                compilacion = subprocess.run(
                    ["dotnet", "build", proj_dir, "-c", "Release", "-v", "q"],
                    capture_output=True,
                    text=True
                )
                if compilacion.returncode != 0:
                    return jsonify({"stdout": "", "stderr": compilacion.stderr})

                # Ejecutar binario compilado
                exe_path = os.path.join(proj_dir, "bin", "Release", "net9.0", "App.dll")
                result = subprocess.run(
                    ["dotnet", exe_path],
                    text=True,
                    capture_output=True,
                    timeout=10
                )

            else:
                return jsonify({"stdout": "", "stderr": "Lenguaje no soportado."})

            # === Enviar salida al frontend ===
            return jsonify({
                "stdout": result.stdout,
                "stderr": result.stderr
            })

        except subprocess.TimeoutExpired:
            return jsonify({
                "stdout": "",
                "stderr": "Error: Tiempo máximo de ejecución excedido (10 segundos)."
            })

        except Exception as e:
            return jsonify({
                "stdout": "",
                "stderr": f"Error interno: {str(e)}"
            })



if __name__ == "__main__":
    app.run(debug=True)

