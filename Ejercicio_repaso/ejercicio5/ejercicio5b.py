import socket
import threading


def atender_cliente_robusto(conexion, direccion):
    print(f"[NUEVA CONEXIÓN] Hilo iniciado para {direccion}")
    buffer = b""
    try:
        while True:
            # Si el cliente cierra de golpe, recv arroja ConnectionResetError
            datos = conexion.recv(1024)
            if not datos:
                print(f"[DESCONEXIÓN] El cliente {direccion} cerró limpiamente.")
                break

            buffer += datos
            while b'\n' in buffer:
                linea, buffer = buffer.split(b'\n', 1)
                mensaje = linea.decode('utf-8')
                print(f"[{direccion}] Mensaje: {mensaje}")

                respuesta = (mensaje + '\n').encode('utf-8')
                conexion.sendall(respuesta)

    except ConnectionResetError:
        print(f"[ERROR] El cliente {direccion} se desconectó abruptamente.")
    finally:
        # Se asegura el cierre de la conexión pase lo que pase
        print(f"[CIERRE] Liberando socket para {direccion}")
        conexion.close()


def servidor_tcp_persistente():
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind(('0.0.0.0', 5000))
    servidor.listen(5)
    print("Servidor TCP persistente escuchando en el puerto 5000...")

    while True:
        conexion, direccion = servidor.accept()
        hilo = threading.Thread(target=atender_cliente_robusto, args=(conexion, direccion), daemon=True)
        hilo.start()


if __name__ == "__main__":
    servidor_tcp_persistente()