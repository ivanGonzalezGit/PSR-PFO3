import socket
import threading
import json

HOST = 'localhost'
PORT = 8080

def manejar_cliente(client_socket, client_address): # cuando una función en un hilo termina, el hilo se destruye solo. Por eso no es necesario cerrar los hilos
    print(f"[SERVER] Cliente conectado: {client_address}")
    client_socket.send("Conexión establecida desde Servidor".encode('utf-8'))

    while True:
        try:
            data = client_socket.recv(4096).decode('utf-8')
            if not data:
                break  # conexión cerrada inesperadamente

            mensaje = json.loads(data) # decodificar JSON - convierte el texto JSON en un diccionario
            opcion = mensaje.get("opcion") # extrae datos de diccionario clave - valor
            tarea = mensaje.get("tarea", "")# .get(par1, par2) => par1=clave, par2= valor por defecto que devuelve si la clave no existe. entonces manda json al servidor con o sin tarea sin que se rompa

            if opcion == "4":
                respuesta = {"status": "bye", "mensaje": "Conexión cerrada por el cliente"}
                client_socket.send(json.dumps(respuesta).encode('utf-8'))
                break  # sale del bucle principal

            match opcion:
                case "1":
                    msg = f"Tarea agendada: {tarea}"
                case "2":
                    msg = "Listado de tareas (simulado)"
                case "3":
                    msg = f"Tarea eliminada: {tarea}"
                case _:
                    msg = "Opción no válida"

            respuesta = {"status": "ok", "mensaje": msg}
            client_socket.send(json.dumps(respuesta).encode('utf-8')) # convierte el diccionario en texto JSON.(json es todo texto)

        except (ConnectionResetError, ConnectionAbortedError, OSError) as e:
            print(f"[SERVER] Cliente {client_address} desconectado inesperadamente ({e})")
            break        # estos catch manejan el error de cliente que se desconecta y vuelve a conectar. el hilo queda ocupado un instante y al entrar la nueva conexión rompe el servidor

        except Exception as e:
            print(f"[SERVER] Error con {client_address}: {e}")
            break

    client_socket.close()
    print(f"[SERVER] Conexión cerrada con {client_address}")

def asignar_worker():
    return

def servidor():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind((HOST, PORT))
    server_socket.listen(5)
    print("[SERVER] Esperando conexiones...")
    
    threads = [] # acumula los hilos creados para después cerrarlos con .join() y que finalicen aunque cierre el servidor
    try:
        while True:
            client_socket, client_address = server_socket.accept() # accept() traba el flujo hasta que se produce una conexión, en este caso traba el bucle.
            hilo = threading.Thread(target=manejar_cliente, args=(client_socket, client_address))
            hilo.start()
            threads.append(hilo)
            print(f"[SERVER] Cliente {client_address} atendido en hilo {hilo.name}")
    except KeyboardInterrupt:
        print("\n[SERVER] Cerrando servidor...")
    finally:
        server_socket.close()
        print("[SERVER] Socket servidor cerrado")
        # esperar que terminen todos los hilos
        for t in threads:
            t.join()
        print("[SERVER] Todos los hilos cerrados")        


servidor()
# el servidor no se cierra por que el bucle infinito lo deja en escucha permanente, esperando a que se conecte otro cliente
