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
materia de merín 2: MAT7952

para actualizar en repositorio de github:
git bash here en carpeta de proyecto, git add . , git commit "", git push -u origin main
git log para revisar los commit
para actualizar el repo: git status (checa los últimos cambios), git add ., git commit -m "", git push

Hola! Hagamos algo simple hoy con nuestro proyecto, en nuestra pantalla de "presentar_examen.html" 
nuestro alumno puede escribir texto, pero eso no es ejecutar ni compilar código, por lo tanto tengo 
esta propuesta, hagamos que al momento de que el maestro esté creando los ejercicios tenga la opción
 de elegir si el problema va a ser teórico (un txt como el que ya tenemos) o de código (con un editor de código)
  para que pueda entregarlos de esas dos formas, y también necesito que el ejercicio de código tenga una forma de
   correr el código en la misma aplicación, algo parecido a lo que hace la página de omegaUp, puedes ayudarme a 
   hacer eso? Me gustaría que el front tuviera: El nombre del ejercicio, y un cronómetro arriba a la derecha que 
   vaya contando lo que falta para que el examen termine (por default una hora), que el ejercicio tenga una descripción, 
   entrada, salida esperada y  un ejemplo, y que debajo de ella exista un editor de código que simule un entorno como 
   visual studio o vs code, que ya tenga terminal integrada debajo de él, un selectbox para cambiar el tamaño del texto 
   del editor del código y un botón de "Ejecutar" para correr el código, y al final de la pantalla una tabla que se 
   llenará cuando el usuario envíe el ejercicio, que registre y muestre al usuario la fecha y hora de envío, la 
   calificación que sacó (100 si compiló con las salidas esperadas y 0 si no compiló), el resultado de ejecución 
   (si compiló o no) y las salidas del usuario. Podrías hacer todo eso con bootstrap? Nuestra base de datos aún
    no está preparada para guardar algunos datos de los que te estoy pidiendo pero eso lo solucionaremos más 
    adelante con alter tables, te paso mi archivo presentar_examen.html para que lo uses como base para esto? 
    Si es más fácil implementar el editor de código en otra pantalla y no en la misma hazlo de ser necesario,
     y el diseño y estilo del editor de código lo dejo en tus manos, no tiene que ser igual al que hemos estado 
     llevando en el proyecto, eso sí, me gustaría que fuera muy similar al vs code.


#Ejercicios guardados en la bd
#PYTHON
Ejercicio 1: Sumatoria de dos numeros enteros
# Lee dos números y muestra su suma
a = int(input())
b = int(input())

# tu código aquí

Ejercicio 2: Numero impar o par
# Lee un número entero
n = int(input())

# Determinar si es par o impar
if n % 2 == 0:
    print("par")
else:
    print("impar")

Ejercicio 3: Números pares
#Devuelve los números pares debajo de n
n = int(input())
for i in range (2, n + 1, 2):
    print(i, end="")

Ejercicio 4: Factorial
#Recibe un entero y calcula su Factorial
n = int(input())
factorial = 1
for i in range(1, n + 1):
    factorial *= i
print(factorial)

#JAVASCRIPT
Ejercicio 1: Leer la entrada de un número y devolver el doble del valor
// Leer de la entrada estándar (stdin)
const fs = require("fs");
const input = fs.readFileSync(0, "utf8").trim();

// Convertir a número
const n = parseInt(input);

// Imprimir el doble
console.log(n * 2);

TESTING de los lenguajes de programación EN MI DISPOSITIVO ----------------------

Python // Suma de dos numeros - El programa debe leer dos números enteros
Entrada 3 7
Salida La suma es: 10
Codigo base 
a = int(input())
b = int(input())

# Tu código aquí
Codigo correcto
print("La suma es:", a + b)

C++ // Calcular el cuadrado de un número - Imprimir el cuadrado del numero
Entrada int n = 5;
Salida El cuadrado es: 25
Codigo base
#include <iostream>
using namespace std;

int main() {
    int n = 5;
    // Tu código aquí
    return 0;
}
Codigo correcto
#include <iostream>
using namespace std;

int main() {
    int n = 5;
    cout << "El cuadrado es: " << n * n;
    return 0;
}

C# // Multiplicar dos números - Calcular el producto de dos números predefinid
Entrada int a = 4;
int b = 6;
Salida El producto es: 24
codigo base
using System;

class Program {
    static void Main() {
        int a = 4;
        int b = 6;
        // Tu código aquí
    }
}
codigo correcto
using System;

class Program {
    static void Main() {
        int a = 4;
        int b = 6;
        Console.WriteLine("El producto es: " + (a * b));
    }
}

Java // Mostrar el nombre de un alumno - Mostrar el nombre guardado en variable
Entrada String nombre = "Denilson";
Salida Hola Denilson
codigo base
public class Main {
    public static void main(String[] args) {
        String nombre = "Denilson";
        // Tu código aquí
    }
}
codigo correcto
public class Main {
    public static void main(String[] args) {
        String nombre = "Denilson";
        System.out.println("Hola " + nombre);
    }
}


