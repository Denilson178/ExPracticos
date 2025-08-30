Pantallas necesarias::
Login
Registro
template/alumno-> pantalla_alumno - examenes_alumno - presentar_examen - resolver_ejercicio

template/maestro-> pantalla_maestro - ejercicios - crear_ejercicio - crear_examen - detalle_materia - alumnos_materia - calificaciones_materia - ver_examen_calif - ver_editar_examen_calif - asignar_examen - calificaciones

Requisitos para las pantallas, todos deben tener sus navbar, excepto login y registro (y algunas pantallas que son exclusivas para algunos usuarios?


Texto utilizado para dar una idea general del proyecto

maestros->pueden registrarse e iniciar sesión, pueden crear grupos para las materias y dentro de ellas agregar alumnos que ya sean usuarios, pueden ver las calificaciones de los exámenes y agregar exámenes a las materias(junto con la fecha de aplicación y limite de intentos), también pueden crear ejercicios los cuales serán indispensables para crear exámenes (no puede haber exámenes sin ejercicios), pueden ver el código de cada alumno en cada ejercicio de cada examen, así como editar la calificación del alumno si se desea, pueden crear ejercicios sin asignarlos a los exámenes(los pueden crear para asignarlos después a algún examen o a varios exámenes a la vez) y pueden ver todos los ejercicios creados por los maestros que estén registrados en la aplicación y hayan creado ejercicios.
alumnos->pueden registrarse e iniciar sesión, deben poder ver a qué materias están inscritos así como los exámenes por materia y pueden inscribirse a cualquier grupo que deseen con el código de la materia, pueden presentar los exámenes que les son asignados por el maestro en sus respectivas materias, pueden responder cada ejercicio de los exámenes en un editor de código y pueden ver sus calificaciones por examen.
Ambos usuarios pueden ver su perfil y editar su información o darse de baja(baja lógica)



#pantalla inicial
@app.route("/")
def index():
    return redirect(url_for("login"))

usuarios ALUMNOS:
Denilson Mata
denilson@gmail.com
2076290
password123

Usuario de prueba N.2 alumno
Shrek Tercero
shrek@gmail.com
2020202
pass123

usuarios MAESTROS:
Profesor Docente
profesor@gmail.com
2040600
password123

Usuario de prueba N.2 maestro
Mago Merlin
merlin@gmail.com
2010201
pass123

código de materia de merlín: MAT2588

para actualizar en repositorio de github:
git bash here en carpeta de proyecto, git add . , git commit "", git push -u origin main
git log para revisar los commit
para actualizar el repo: git status (checa los últimos cambios), git add ., git commit -m "", git push