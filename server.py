import socket
import threading
import json

HOST = 'localhost'
PORT = 8080

worker_ports = [8081, 8082, 8083]

def manejar_cliente(client_socket, client_address): 
    # cuando una función en un hilo termina, el hilo se destruye solo. Por eso no es necesario cerrar los hilos
    print(f"[SERVER] Cliente conectado: {client_address}")
    client_socket.send("Conexión establecida desde Servidor".encode('utf-8'))

    while True:
        try:
            data = client_socket.recv(4096).decode('utf-8')
            if not data:
                break  # conexión cerrada inesperadamente

            mensaje = json.loads(data) # decodificar JSON - convierte el texto JSON en un diccionario
            opcion = mensaje.get("opcion") # extrae datos de diccionario clave - valor
            tarea = mensaje.get("tarea", "")# valor por defecto si no existe la clave

            if opcion == "4":
                respuesta = {"status": "bye", "mensaje": "Conexión cerrada por el cliente"}
                client_socket.send(json.dumps(respuesta).encode('utf-8'))
                break  # sale del bucle principal

            mensaje_worker = "No hay workers disponibles en este momento."  # mensaje por defecto

            # Se conecta a los workers de a uno y al primero que esté libre le pasa la opción y la tarea
            for worker in worker_ports:
                try: # Se crea una conexión nueva para llamar a cada worker
                    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as ws:
                        ws.connect(('localhost', worker))
                        # el worker envía su estado automáticamente al conectarse
                        estado_worker = ws.recv(1024).decode('utf-8')

                        if estado_worker == "1":  # disponible
                            ws.send(json.dumps({"opcion": opcion, "tarea": tarea}).encode('utf-8'))
                            respuesta_worker = ws.recv(1024).decode('utf-8')
                            mensaje_worker = respuesta_worker
                            print(f"[SERVER] Tarea '{tarea}' enviada al worker {worker}")
                            break
                        else:
                            # Si el worker está ocupado, se pasa al siguiente
                            print(f"[SERVER] Worker {worker} está ocupado, probando siguiente...")

                except ConnectionRefusedError:
                    # Si el worker no está corriendo, saltar al siguiente
                    print(f"[SERVER] Worker {worker} no disponible (no conectado)")
                    continue

            # Enviar respuesta al cliente
            respuesta = {"status": "ok", "mensaje": mensaje_worker}
            client_socket.send(json.dumps(respuesta).encode('utf-8'))

        except (ConnectionResetError, ConnectionAbortedError, OSError) as e:
            print(f"[SERVER] Cliente {client_address} desconectado inesperadamente ({e})")
            break

        except Exception as e:
            print(f"[SERVER] Error con {client_address}: {e}")
            break

    client_socket.close()
    print(f"[SERVER] Conexión cerrada con {client_address}")


def servidor():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind((HOST, PORT))
    server_socket.listen(5)
    print("[SERVER] Esperando conexiones...")
    
    threads = [] # acumula los hilos creados para cerrarlos con .join() si el servidor se cierra
    
    try:
        while True:
            client_socket, client_address = server_socket.accept() 
            hilo = threading.Thread(target=manejar_cliente, args=(client_socket, client_address))
            hilo.start()
            threads.append(hilo)
            print(f"[SERVER] Cliente {client_address} atendido en hilo {hilo.name}")
    except KeyboardInterrupt:
        print("\n[SERVER] Cerrando servidor...")
    finally:
        server_socket.close()
        print("[SERVER] Socket servidor cerrado")
        for t in threads:
            t.join()
        print("[SERVER] Todos los hilos cerrados")        

servidor()
# el servidor no se cierra por que el bucle infinito lo deja en escucha permanente
