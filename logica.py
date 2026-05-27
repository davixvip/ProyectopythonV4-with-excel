from conexion import obtener_conexion 
from datetime import datetime
import pymysql


# 1. FUNCIÓN PARA EL LOGIN
def verificar_acceso(usuario, password):
    db = obtener_conexion()
    if db:
        try:
            with db.cursor() as cursor:
                # Buscamos en la tabla de usuarios_sistema
                sql = "SELECT * FROM usuarios_login WHERE usuario = %s AND password = %s"
                cursor.execute(sql, (usuario, password))
                resultado = cursor.fetchone()
                return resultado is not None # Retorna True si existe, False si no
        except Exception as e:
            print(f" Error en Login: {e}")
            return False
        finally:
            db.close()
    return False

# 2. REGISTRAR ALUMNO (Ahora con Apellido)
def registrar_alumno(cedula, nombre, apellido):
    db = obtener_conexion()
    if db:
        try:
            with db.cursor() as cursor:
                # Agregamos apellido_alumno según los cambios en la DB
                sql = "INSERT INTO alumnos (cedula, nombre_alumno, apellido_alumno) VALUES (%s, %s, %s)"
                cursor.execute(sql, (cedula, nombre, apellido))
            db.commit()
            return "ok"
        except pymysql.err.IntegrityError as e:
            if e.args[0]==1062:
                return"duplicado"
            return"error"
        except Exception as e:
            print(f"Error al registrar alumno : {e}")
            return "Error"
        finally:
            db.close()
    return "error"

# 3. MARCAR ASISTENCIA (Con estado Asistió/Faltó)
def marcar_asistencia(cedula, asistio_valor):
    db = obtener_conexion()
    if db:
        try:
            ahora = datetime.now()
            fecha = ahora.strftime('%Y-%m-%d')
            hora = ahora.strftime('%H:%M:%S')
            
            with db.cursor() as cursor:
                # Agregamos la columna 'asistio' (1 o 0)
                sql = "INSERT INTO asistencia (cedula_alumno, fecha, hora, asistio) VALUES (%s, %s, %s, %s)"
                cursor.execute(sql, (cedula, fecha, hora, asistio_valor))
            db.commit()
            print(f" Asistencia registrada para la cédula: {cedula}")
            return True
        except Exception as e:
            print(f" Error en asistencia: {e}")
            return False
        finally:
            db.close()

#4 actualizar lista asistencia
def actualizar_asistencia_rapida(cedula, estado):
    db = obtener_conexion()
    if db:
        try:
            with db.cursor() as cursor:
                # Actualizamos el estado para la cédula seleccionada
                # Nota: Esto asume que buscas actualizar el registro del día actual
                sql = "UPDATE asistencia SET estado_asistencia = %s WHERE cedula_alumno = %s"
                cursor.execute(sql, (estado, cedula))
            db.commit()
            return True
        except Exception as e:
            print(f"Error al actualizar: {e}")
            return False
        finally:
            db.close()
    return False

#5 registrar nuevo usuario 
def registrar_usuario(usuario,password):
    db = obtener_conexion()
    if db:
        try:
            with db.cursor() as cursor:
                sql="INSERT INTO usuarios_login(usuario,password)VALUES(%s,%s)"
                cursor.execute(sql,(usuario,password))
            db.commit()
            print(f"Usuario '{usuario}' registrado correctamente")
            return True
        except Exception as e:
            print(f"Error al registrar el usuario: {e}")
            return False
        finally:
            db.close()
    return False

#6 obtener lista de alumnos para mostrar en el menu
def obtener_lista_alumnos():
    db = obtener_conexion()

    if db is None:
        return []

    try:
        with db.cursor(pymysql.cursors.DictCursor) as cursor:

            sql = """
            SELECT 
                a.cedula,
                a.nombre_alumno,
                a.apellido_alumno,
                s.fecha,
                s.asistio
            FROM alumnos a
            LEFT JOIN asistencia s 
                ON a.cedula = s.cedula_alumno
                AND s.fecha = CURDATE()
            """

            cursor.execute(sql)

            resultados = cursor.fetchall()

            return resultados

    except Exception as e:
        print(f"Error detallado: {e}")
        return []

    finally:
        db.close()
#7 actualizar lista de asistencia
def actualizar_asistencia_rapida(cedula, nuevo_estado):
    db = obtener_conexion()
    if db:
        try:
            ahora = datetime.now()
            fecha = ahora.strftime('%Y-%m-%d')
            hora = ahora.strftime('%H:%M:%S')
            with db.cursor() as cursor:
                # Usamos REPLACE o una lógica de INSERT ... ON DUPLICATE KEY si quieres actualizar el registro del día
                sql = """INSERT INTO asistencia (cedula_alumno, fecha, hora, asistio) 
                         VALUES (%s, %s, %s, %s) 
                         ON DUPLICATE KEY UPDATE asistio = %s, hora = %s"""
                cursor.execute(sql, (cedula, fecha, hora, nuevo_estado, nuevo_estado, hora))
            db.commit()
            return True
        except Exception as e:
            print(f"Error al actualizar: {e}")
            return False
        finally:
            db.close()
    return False


