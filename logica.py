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

def registrar_o_actualizar_asistencia(cedula, estado_asistencia):
    db = obtener_conexion()
    if not db: return False
    
    try:
        fecha_hoy = datetime.now().strftime('%Y-%m-%d')
        cursor = db.cursor()
        
        # 1. Verificar si ya existe un registro para este alumno hoy
        sql_check = "SELECT id_asistencia FROM asistencia WHERE cedula_alumno = %s AND fecha = %s"
        cursor.execute(sql_check, (cedula, fecha_hoy))
        registro = cursor.fetchone()
        
        if registro:
            # 2. Si existe, ACTUALIZAR
            sql_update = "UPDATE asistencia SET asistio = %s WHERE cedula_alumno = %s AND fecha = %s"
            cursor.execute(sql_update, (estado_asistencia, cedula, fecha_hoy))
        else:
            # 3. Si no existe, INSERTAR
            sql_insert = "INSERT INTO asistencia (cedula_alumno, fecha, hora, asistio) VALUES (%s, %s, %s, %s)"
            hora_actual = datetime.now().strftime('%H:%M:%S')
            cursor.execute(sql_insert, (cedula, fecha_hoy, hora_actual, estado_asistencia))
            
        db.commit()
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        db.close()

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


