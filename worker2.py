import socket
import json
import db
import sqlite3

HOST = 'localhost'
PORT = 8082

estado = "1"

def manejar_tarea(tarea_dict):
    global estado
    estado = "0"
    tarea = tarea_dict.get("tarea", "")
    opcion = tarea_dict.get("opcion", "")

    print(f"[WORKER2] Procesando tarea: {tarea}")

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
    print(f"[WORKER2] Tarea completada: {tarea}")
    return msg

worker2_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
worker2_socket.bind((HOST, PORT))
worker2_socket.listen(5)
print("[WORKER2] Esperando conexión")

try:
    while True:
        server_socket, server_address = worker2_socket.accept()
        server_socket.send(estado.encode('utf-8'))

        data = server_socket.recv(4096).decode('utf-8')
        if data:
            tarea_dict = json.loads(data)
            respuesta = manejar_tarea(tarea_dict)
            server_socket.send(respuesta.encode('utf-8'))

        server_socket.close()

except KeyboardInterrupt:
    print("[WORKER2] Cerrando servidor")
finally:
    worker2_socket.close()