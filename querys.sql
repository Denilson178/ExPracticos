CREATE DATABASE IF NOT EXISTS examenes_practicos;
USE examenes_practicos;

-- =======================
-- TABLA USUARIOS
CREATE TABLE Usuarios (
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    apellido VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    rol ENUM('alumno', 'maestro') NOT NULL,
    activo BOOLEAN DEFAULT TRUE,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =======================
-- TABLA MATERIAS
CREATE TABLE Materias (
    id_materia INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    descripcion TEXT,
    codigo VARCHAR(20) UNIQUE NOT NULL,
    id_maestro INT NOT NULL,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_maestro) REFERENCES Usuarios(id_usuario)
);

-- =======================
-- TABLA INSCRIPCIONES
CREATE TABLE Inscripciones (
    id_inscripcion INT AUTO_INCREMENT PRIMARY KEY,
    id_alumno INT NOT NULL,
    id_materia INT NOT NULL,
    fecha_inscripcion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_alumno) REFERENCES Usuarios(id_usuario),
    FOREIGN KEY (id_materia) REFERENCES Materias(id_materia)
);

-- =======================
-- TABLA EJERCICIOS
CREATE TABLE Ejercicios (
    id_ejercicio INT AUTO_INCREMENT PRIMARY KEY,
    titulo VARCHAR(150) NOT NULL,
    descripcion TEXT NOT NULL,
    dificultad ENUM('facil', 'medio', 'dificil') DEFAULT 'medio',
    id_maestro INT NOT NULL,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    lenguaje VARCHAR(20) NOT NULL DEFAULT 'python',
    entrada TEXT NULL,
    salida_esperada TEXT NULL,
    plantilla_codigo TEXT NULL,
    FOREIGN KEY (id_maestro) REFERENCES Usuarios(id_usuario)
);

-- =======================
-- TABLA EXAMENES
CREATE TABLE Examenes (
    id_examen INT AUTO_INCREMENT PRIMARY KEY,
    titulo VARCHAR(150) NOT NULL,
    descripcion TEXT,
    fecha_aplicacion DATE NOT NULL,
    limite_intentos INT DEFAULT 1,
    id_materia INT NOT NULL,
    id_maestro INT NOT NULL,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    hora_inicio TIME NULL, -- Añadido con alter table
    tiempo_limite INT NULL, -- Añadido con alter table
    FOREIGN KEY (id_materia) REFERENCES Materias(id_materia),
    FOREIGN KEY (id_maestro) REFERENCES Usuarios(id_usuario)
);

-- =======================
-- TABLA EXAMEN_EJERCICIO (N:M)
CREATE TABLE Examen_Ejercicio (
    id_examen_ejercicio INT AUTO_INCREMENT PRIMARY KEY,
    id_examen INT NOT NULL,
    id_ejercicio INT NOT NULL,
    FOREIGN KEY (id_examen) REFERENCES Examenes(id_examen),
    FOREIGN KEY (id_ejercicio) REFERENCES Ejercicios(id_ejercicio)
);

-- =======================
-- TABLA INTENTOS DE EXAMEN
CREATE TABLE Intentos_Examen (
    id_intento INT AUTO_INCREMENT PRIMARY KEY,
    id_examen INT NOT NULL,
    id_alumno INT NOT NULL,
    fecha_inicio TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_fin TIMESTAMP NULL,
    calificacion_final DECIMAL(5,2) DEFAULT 0.00,
    estado ENUM('en_curso', 'terminado') DEFAULT 'en_curso',
    FOREIGN KEY (id_examen) REFERENCES Examenes(id_examen),
    FOREIGN KEY (id_alumno) REFERENCES Usuarios(id_usuario)
);

-- =======================
-- TABLA RESPUESTAS DE EJERCICIOS
CREATE TABLE Respuestas (
    id_respuesta INT AUTO_INCREMENT PRIMARY KEY,
    id_intento INT NOT NULL,
    id_ejercicio INT NOT NULL,
    codigo_entregado TEXT NOT NULL,
    calificacion DECIMAL(5,2) DEFAULT 0.00,
    retroalimentacion TEXT NULL,
    fecha_envio TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_intento) REFERENCES Intentos_Examen(id_intento),
    FOREIGN KEY (id_ejercicio) REFERENCES Ejercicios(id_ejercicio)
);

-- NUEVA TABLA CREADA
CREATE TABLE Envios_Codigo (
    id_envio INT AUTO_INCREMENT PRIMARY KEY,
    id_intento INT NOT NULL,
    id_ejercicio INT NOT NULL,
    codigo_fuente TEXT NOT NULL,
    salida_usuario TEXT,
    compilo BOOLEAN NOT NULL,
    calificacion INT NOT NULL,
    fecha_envio TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_intento) REFERENCES Intentos_Examen(id_intento),
    FOREIGN KEY (id_ejercicio) REFERENCES Ejercicios(id_ejercicio)
);

ALTER TABLE Ejercicios
  ADD COLUMN lenguaje VARCHAR(20) NOT NULL DEFAULT 'python',
  ADD COLUMN entrada TEXT NULL,
  ADD COLUMN salida_esperada TEXT NULL,
  ADD COLUMN plantilla_codigo TEXT NULL;

ALTER TABLE Examenes
ADD COLUMN hora_inicio TIME NULL, -- Añadido con alter table
ADD COLUMN tiempo_limite INT NULL, -- Añadido con alter table