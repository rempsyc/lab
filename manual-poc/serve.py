"""Serve Quarto's parallel stylesheet and script requests on loopback only."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import sys


class PreviewServer(ThreadingHTTPServer):
    request_queue_size = 128


if __name__ == "__main__":
    directory, port = sys.argv[1:]
    handler = partial(SimpleHTTPRequestHandler, directory=directory)
    with PreviewServer(("127.0.0.1", int(port)), handler) as server:
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
