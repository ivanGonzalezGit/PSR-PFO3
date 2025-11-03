import socket
import json
import db
import sqlite3

HOST = 'localhost'
PORT = 8083

estado = "1"

def manejar_tarea(tarea_dict):
    global estado
    estado = "0"
    tarea = tarea_dict.get("tarea", "")
    opcion = tarea_dict.get("opcion", "")

    print(f"[WORKER3] Procesando tarea: {tarea}")

    match opcion:
        case "1":
            try:
                with sqlite3.connect('tareasDB.db') as conn:
                    cursor = conn.cursor()
                    cursor.execute("INSERT INTO tareas (tarea) VALUES (?)", (tarea,))
                    conn.commit()
                    msg = f"Tarea agendada: {tarea}"
            except sqlite3.Error as e:
                msg = f"Error al guardar tarea: {e}"

        case "2":
            try:
                with sqlite3.connect('tareasDB.db') as conn:
                    cursor = conn.cursor()
                    cursor.execute("SELECT * FROM tareas")
                    tareas = cursor.fetchall()
                    msg = f"Listado de tareas: {tareas}"
            except sqlite3.Error as e:
                msg = f"Error al listar tareas: {e}"

        case "3":
            try:
                with sqlite3.connect('tareasDB.db') as conn:
                    cursor = conn.cursor()
                    cursor.execute("DELETE FROM tareas WHERE id_tarea = ?", (int(tarea),))
                    conn.commit()
                    msg = f"Tarea eliminada: {tarea}"
            except sqlite3.Error as e:
                msg = f"Error al eliminar tarea: {e}"
        
        case _:
            msg = "Opción no válida"

    estado = "1"
    print(f"[WORKER3] Tarea completada: {tarea}")
    return msg

worker3_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
worker3_socket.bind((HOST, PORT))
worker3_socket.listen(5)
print("[WORKER3] Esperando conexión")

try:
    while True:
        server_socket, server_address = worker3_socket.accept()
        server_socket.send(estado.encode('utf-8'))

        data = server_socket.recv(4096).decode('utf-8')
        if data:
            tarea_dict = json.loads(data)
            respuesta = manejar_tarea(tarea_dict)
            server_socket.send(respuesta.encode('utf-8'))

        server_socket.close()

except KeyboardInterrupt:
    print("[WORKER3] Cerrando servidor")
finally:
    worker3_socket.close()