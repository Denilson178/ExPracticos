Texto utilizado para dar una idea general del proyecto

maestros->pueden registrarse e iniciar sesión, pueden crear grupos para las materias y dentro de ellas agregar alumnos que ya sean usuarios, pueden ver las calificaciones de los exámenes y agregar exámenes a las materias(junto con la fecha de aplicación y limite de intentos), también pueden crear ejercicios los cuales serán indispensables para crear exámenes (no puede haber exámenes sin ejercicios), pueden ver el código de cada alumno en cada ejercicio de cada examen, así como editar la calificación del alumno si se desea, pueden crear ejercicios sin asignarlos a los exámenes(los pueden crear para asignarlos después a algún examen o a varios exámenes a la vez) y pueden ver todos los ejercicios creados por los maestros que estén registrados en la aplicación y hayan creado ejercicios.
alumnos->pueden registrarse e iniciar sesión, deben poder ver a qué materias están inscritos así como los exámenes por materia y pueden inscribirse a cualquier grupo que deseen con el código de la materia, pueden presentar los exámenes que les son asignados por el maestro en sus respectivas materias, pueden responder cada ejercicio de los exámenes en un editor de código y pueden ver sus calificaciones por examen.
Ambos usuarios pueden ver su perfil y editar su información o darse de baja(baja lógica)

IMPORANTE Instalar estos compiladores en el servidor:
python -> Python 3.x

node -> Node.js

javac -> JDK

java

g++ -> MingW o GCC

dotnet -> .NET SDK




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


