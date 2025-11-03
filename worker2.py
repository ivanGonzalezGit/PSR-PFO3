import socket
import json
import time

HOST = 'localhost'
PORT = 8082

estado = "1"  # disponible

def manejar_tarea(tarea_dict):
    # cuando el worker recibe una tarea, se marca como ocupado
    global estado
    estado = "0"
    tarea = tarea_dict.get("tarea", "")
    opcion = tarea_dict.get("opcion", "")

    print(f"[WORKER2] Procesando tarea: {tarea}")

    # Simular procesamiento según la opción
    match opcion:
        case "1":
            msg = f"Tarea agendada: {tarea}"
        case "2":
            msg = "Listado de tareas (simulado)"
        case "3":
            msg = f"Tarea eliminada: {tarea}"
        case _:
            msg = "Opción no válida"

    time.sleep(2)  # simula tiempo de procesamiento

    estado = "1"  # vuelve a estar disponible
    print(f"[WORKER2] Tarea completada: {tarea}")
    return msg

worker2_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
worker2_socket.bind((HOST, PORT))
worker2_socket.listen(5)
print("[WORKER2] Esperando conexión")

try:
    while True:
        server_socket, server_address = worker2_socket.accept()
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
    print("[WORKER2] Cerrando servidor")
finally:
    worker2_socket.close()
