import socket
import threading

# Variables globales compartidas
contador_turnos = 0
lock_turnos = threading.Lock()


def atender_cliente_tcp(conexion, direccion):
    global contador_turnos
    buffer = b""
    try:
        while True:
            datos = conexion.recv(1024)
            if not datos:
                break

            buffer += datos
            while b'\n' in buffer:
                linea, buffer = buffer.split(b'\n', 1)
                mensaje = linea.decode('utf-8').strip()

                if mensaje.startswith("TURNO>"):
                    apodo = mensaje.split(">", 1)[1]

                    # Proteger la sección crítica con el Lock
                    with lock_turnos:
                        contador_turnos += 1
                        turno_asignado = contador_turnos

                    print(f"[TCP] Turno {turno_asignado} asignado a {apodo} ({direccion})")
                    respuesta = f"turno>{turno_asignado}\n".encode('utf-8')
                    conexion.sendall(respuesta)
    except ConnectionResetError:
        print(f"[TCP ERROR] El cliente {direccion} se desconectó abruptamente.")
    except Exception as e:
        print(f"[TCP ERROR] Error inesperado con {direccion}: {e}")
    finally:
        conexion.close()


def servidor_tcp():
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind(('0.0.0.0', 5000))
    servidor.listen(5)
    print("Servidor TCP (Turnos) en puerto 5000...")

    while True:
        conexion, direccion = servidor.accept()
        hilo = threading.Thread(target=atender_cliente_tcp, args=(conexion, direccion), daemon=True)
        hilo.start()


def servidor_udp():
    global contador_turnos
    servidor = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    servidor.bind(('0.0.0.0', 5001))
    print("Servidor UDP (Consultas) en puerto 5001...")

    while True:
        try:
            datos, direccion = servidor.recvfrom(1024)
            mensaje = datos.decode('utf-8').strip()

            if mensaje == "CUANTOS":
                # Leer el contador de forma segura
                with lock_turnos:
                    total = contador_turnos

                print(f"[UDP] Consulta de total desde {direccion}: van {total}")
                respuesta = f"van>{total}\n".encode('utf-8')
                servidor.sendto(respuesta, direccion)
        except Exception as e:
            print(f"[UDP ERROR] Error en consulta UDP: {e}")


if __name__ == "__main__":
    # Iniciar el servidor UDP en su propio hilo
    hilo_udp = threading.Thread(target=servidor_udp, daemon=True)
    hilo_udp.start()

    # El hilo principal ejecuta el ciclo del servidor TCP
    servidor_tcp()