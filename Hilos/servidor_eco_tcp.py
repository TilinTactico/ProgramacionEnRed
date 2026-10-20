import socket
import threading

def atender_cliente(conexion, direccion):
    """Reenvía al cliente cada línea que recibe (servidor de eco)."""
    with conexion:
        buffer = ""
        while True:
            datos = conexion.recv(1024)
            if not datos:
                break
            buffer += datos.decode("utf-8")
            while "\n" in buffer:
                linea, buffer = buffer.split("\n", 1)
                conexion.sendall((linea + "\n").encode("utf-8"))
    print(f"Conexión cerrada: {direccion}")


def main():
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind(("0.0.0.0", 5000))
    servidor.listen()
    print("Servidor TCP escuchando en el puerto 5000")
    while True:
        conexion, direccion = servidor.accept()
        hilo = threading.Thread(target=atender_cliente,
                                args=(conexion, direccion),
                                daemon=True)
        hilo.start()

main()
