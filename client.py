import socket
import json
import os
import time

def borrar_pantalla():
    os.system('cls' if os.name == 'nt' else 'clear')

def titulo():
    borrar_pantalla()
    print("======================")
    print("|| Agenda de Tareas ||")
    print("======================")
    print()

def header():
    titulo()
    print("1) Agendar una Tarea")
    print("2) Consultar Tareas")
    print("3) Eliminar Tarea")
    print("4) Salir")
    print()
    return input("Elija un número de opción: ")

client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

try:
    client_socket.connect(('localhost', 8080))
    mensaje_conexion = client_socket.recv(1024).decode('utf-8')
    print(f"[CLIENTE] {mensaje_conexion}")
    time.sleep(1.5)


    while True:
        opcion = header()
        tarea = ""

        if opcion in ["1", "3"]:
            tarea = input("Ingrese la tarea: ")

        mensaje = json.dumps({  # Crea un json con la opción y la tarea, lo codifica y lo envía.
            "opcion": opcion,
            "tarea": tarea
        })

        client_socket.send(mensaje.encode('utf-8'))
        data = client_socket.recv(4096).decode('utf-8')
        respuesta = json.loads(data)

        print(f"[SERVIDOR] {respuesta['mensaje']}")

        if respuesta["status"] == "bye":
            break

        input("\nPresione Enter para continuar...")

except Exception as e:
    print(f"[ERROR] {e}")

finally:
    client_socket.close()
    print("[CLIENTE] Conexión cerrada")
