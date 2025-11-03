import socket
import json
import db
import sqlite3

HOST = 'localhost'
PORT = 8081

estado = "1"  # disponible

def manejar_tarea(tarea_dict):
    # cuando el worker recibe una tarea, se marca como ocupado
    global estado
    estado = "0"
    tarea = tarea_dict.get("tarea", "")
    opcion = tarea_dict.get("opcion", "")

    print(f"[WORKER1] Procesando tarea: {tarea}")

    match opcion:
        case "1":
            try:
                # with ya cierra la conexión al terminar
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

    estado = "1"  # vuelve a estar disponible
    print(f"[WORKER1] Tarea completada: {tarea}")
    return msg

worker1_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
worker1_socket.bind((HOST, PORT))
worker1_socket.listen(5)
print("[WORKER1] Esperando conexión")

try:
    while True:
        server_socket, server_address = worker1_socket.accept()
        # al conectarse, el worker envía su estado automáticamente
        server_socket.send(estado.encode('utf-8'))

        # Recibe datos del servidor (la tarea) si está disponible
        data = server_socket.recv(4096).decode('utf-8')
        if data:
            tarea_dict = json.loads(data)
            respuesta = manejar_tarea(tarea_dict)
            # Enviar respuesta al servidor
            server_socket.send(respuesta.encode('utf-8'))

        server_socket.close()

except KeyboardInterrupt:
    print("[WORKER1] Cerrando servidor")
finally:
    worker1_socket.close()