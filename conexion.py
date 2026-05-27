import pymysql

def obtener_conexion():
    try:
        db = pymysql.connect(
            host='127.0.0.1',
            user='root',
            password='',
            db='asistencia_db',
            port=3306,
            cursorclass=pymysql.cursors.DictCursor
        )
        return db
    except Exception as e:
        # Si ves este mensaje al ejecutar el main, es que XAMPP está apagado
        print(f" Error de conexión: {e}")
        return None
