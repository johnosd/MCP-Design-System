"""One loopback listener per port, including Windows' socket reuse semantics."""
import socket
import sys

from werkzeug.serving import ThreadedWSGIServer


class LocalServer(ThreadedWSGIServer):
    # SO_REUSEADDR on Windows permits competing listeners, not just quick restart.
    allow_reuse_address = not hasattr(socket, 'SO_EXCLUSIVEADDRUSE')

    def server_bind(self):
        if hasattr(socket, 'SO_EXCLUSIVEADDRUSE'):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def create_local_server(app, host='127.0.0.1', port=5001):
    try:
        return LocalServer(host, port, app)
    except SystemExit:
        print(f'Não foi possível iniciar em http://{host}:{port}. '
              'Confira se outra instância já está aberta e encerre-a antes de reiniciar.',
              file=sys.stderr)
        raise
