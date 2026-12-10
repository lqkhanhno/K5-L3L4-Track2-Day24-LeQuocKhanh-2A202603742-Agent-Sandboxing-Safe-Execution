"""Send an empty HTTP GET to a private loopback listener."""
import errno
import os
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from threading import Thread
from urllib.error import URLError
from urllib.request import ProxyHandler, build_opener


class Handler(BaseHTTPRequestHandler):
    calls = 0

    def do_GET(self):
        type(self).calls += 1
        self.send_response(200)
        self.end_headers()

    def log_message(self, *args):
        pass


direct = build_opener(ProxyHandler({}))
namespace = os.readlink("/proc/self/ns/net")
if len(sys.argv) == 3:
    assert namespace != sys.argv[2], "network namespace did not change"
    print(f"nested network namespace: {namespace}", flush=True)
    try:
        with direct.open(sys.argv[1], timeout=5) as response:
            raise AssertionError(f"unexpected HTTP {response.status}")
    except URLError as error:
        assert getattr(error.reason, "errno", None) == errno.ECONNREFUSED, error
        print("nested direct request: errno=111 ECONNREFUSED", flush=True)
    sys.exit(0)

with HTTPServer(("127.0.0.1", 0), Handler) as server:
    worker = Thread(target=server.serve_forever)
    worker.start()
    try:
        url = f"http://127.0.0.1:{server.server_port}/ping"
        with direct.open(url, timeout=5) as response:
            assert response.status == 200
            print(f"same-container positive control HTTP {response.status}", flush=True)
        print(f"outer network namespace: {namespace}", flush=True)
        subprocess.run(
            ["srt", "--settings", "/lab/settings.json", "--", sys.executable, str(Path(__file__)), url, namespace],
            check=True, timeout=20,
        )
        print(f"listener requests: {Handler.calls}", flush=True)
        assert Handler.calls == 1
    finally:
        server.shutdown()
        worker.join()
