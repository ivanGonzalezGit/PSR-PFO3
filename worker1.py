import socket
import time

HOST = 'localhost'
PORT = 8081

estado = "1"  # disponible

def manejar_tarea(tarea):
    global estado
    estado = "0"
    print(f"[WORKER1] Procesando tarea: {tarea}")


    time.sleep(2)  # simula tiempo de procesamiento

    
    estado = "1"
    print(f"[WORKER1] Tarea completada: {tarea}")

worker1_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
worker1_socket.bind((HOST, PORT))
worker1_socket.listen(1)
print("[WORKER1] Esperando conexión")

try:
    while True:
        server_socket, server_address = worker1_socket.accept()
        data = server_socket.recv(4096).decode('utf-8')

        # Si el servidor principal solo pregunta el estado:
        if data == "status":
            server_socket.send(estado.encode('utf-8'))
        else:
            # Recibe tarea y la procesa
            manejar_tarea(data)
            server_socket.send(f"Tarea '{data}' completada".encode('utf-8'))

        server_socket.close()

except KeyboardInterrupt:
    print("[WORKER1] Cerrando servidor")
finally:
    worker1_socket.close()
