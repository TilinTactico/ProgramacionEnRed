import socket
import threading
import time

# Variables globales compartidas
contador_turnos = 0
lock_turnos = threading.Lock()

def atender_cliente_tcp(conexion, direccion):
    """Subhilo para procesar un cliente individual (TURNO>apodo)."""
    global contador_turnos
    with conexion:  # Garantiza que el socket se cierre al salir
        buffer = ""
        while True:
            datos = conexion.recv(1024)  # Bloqueante: espera datos
            if not datos:
                break  # Devuelve bytes vacíos si el cliente cierra la conexión

            buffer += datos.decode("utf-8")

            # Extracción de mensajes por delimitador \n (Framing)
            while "\n" in buffer:
                linea, buffer = buffer.split("\n", 1)

                if linea.startswith("TURNO>"):
                    # --- INICIO DE SECCIÓN CRÍTICA ---
                    with lock_turnos:
                        contador_turnos += 1
                        turno_actual = contador_turnos
                    # --- FIN DE SECCIÓN CRÍTICA ---

                    # Construcción y envío de la respuesta
                    respuesta = f"turno>{turno_actual}\n"
                    conexion.sendall(respuesta.encode("utf-8"))

        print(f"Conexión cerrada: {direccion}")

def servidor_tcp():
    """Hilo principal para escuchar conexiones TCP (Puerto 5000)."""
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind(("0.0.0.0", 5000))
    servidor.listen()
    print("Servidor TCP escuchando en el puerto 5000")

    while True:
        conexion, direccion = servidor.accept()
        hilo = threading.Thread(
            target=atender_cliente_tcp,
            args=(conexion, direccion),
            daemon=True
        )
        hilo.start()

def servidor_udp():
    """Hilo secundario para escuchar consultas UDP (Puerto 5001)."""
    global contador_turnos
    servidor = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)  # Socket UDP
    servidor.bind(("0.0.0.0", 5001))  # Sin listen() ni accept()
    print("Servidor UDP escuchando en el puerto 5001")

    while True:
        # Bloquea hasta recibir un datagrama completo
        datos, direccion = servidor.recvfrom(1024)

        # Se decodifica y limpia el mensaje recibido
        mensaje = datos.decode("utf-8").strip()

        # Lógica del protocolo de aplicación UDP
        if mensaje == "CUANTOS":
            # Lectura del estado actual de la fila
            total_turnos = contador_turnos

            # Construcción y envío inmediato al remitente
            respuesta = f"van>{total_turnos}\n"
            servidor.sendto(respuesta.encode("utf-8"), direccion)

def main():
    # Arrancamos el servidor UDP en su propio hilo demonio
    hilo_udp = threading.Thread(target=servidor_udp, daemon=True)
    hilo_udp.start()

    # Lanzamos el servidor TCP en el hilo principal para mantener el programa vivo
    servidor_tcp()

if __name__ == "__main__":
    main()