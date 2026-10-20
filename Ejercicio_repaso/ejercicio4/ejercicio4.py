import socket
import threading


def atender_cliente(conexion, direccion):
    print(f"[NUEVA CONEXIÓN] Hilo iniciado para {direccion}")
    buffer = b""
    try:
        while True:
            datos = conexion.recv(1024)
            if not datos:
                print(f"[DESCONEXIÓN] El cliente {direccion} cerró la conexión.")
                break

            buffer += datos
            while b'\n' in buffer:
                linea, buffer = buffer.split(b'\n', 1)
                mensaje = linea.decode('utf-8')
                print(f"[{direccion}] Mensaje: {mensaje}")

                respuesta = (mensaje + '\n').encode('utf-8')
                conexion.sendall(respuesta)
    finally:
        conexion.close()


def servidor_tcp_multicliente():
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind(('0.0.0.0', 5000))
    servidor.listen(5)
    print("Servidor TCP multicliente escuchando en el puerto 5000...")

    while True:
        # El hilo principal solo acepta conexiones
        conexion, direccion = servidor.accept()

        # Cada conexión se atiende en su propio hilo
        hilo = threading.Thread(target=atender_cliente, args=(conexion, direccion), daemon=True)
        hilo.start()


if __name__ == "__main__":
    servidor_tcp_multicliente()