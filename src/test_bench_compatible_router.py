"""Route a test scenario to a compatible bench through a local JSON API."""
import argparse
import json
from http.server import BaseHTTPRequestHandler, HTTPServer


def route(request):
    """Choose the lowest-load fresh bench with the requested firmware version."""
    now, max_age = request["now"], request["max_age"]
    compatible = False
    scores = {}
    for bench in request["benches"]:
        if request["version"] not in bench["versions"]:
            continue
        compatible = True
        if 0 <= now - bench["reported"] <= max_age:
            running, pending = bench["running"], bench["pending"]
            if min(running, pending) < 0 or bench["id"] in scores:
                raise ValueError("invalid bench load or duplicate ID")
            scores[bench["id"]] = 10 * running + 7 * pending
    if not scores:
        return 409, {"error": "no fresh compatible report" if compatible else "no compatible firmware"}
    selected = min(scores, key=lambda bench_id: (scores[bench_id], bench_id))
    return 200, {"bench": selected, "score": scores[selected], "eligible_scores": scores}


class Handler(BaseHTTPRequestHandler):
    """Expose the bench decision at POST /route."""

    def do_POST(self):
        """Validate one bounded JSON request and report the decision."""
        if self.path != "/route":
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 65_536:
                raise ValueError("invalid body length")
            status, result = route(json.loads(self.rfile.read(length)))
        except (ValueError, KeyError, TypeError) as error:
            status, result = 400, {"error": str(error)}
        body = json.dumps(result).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    """Run the bench router on the loopback interface."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    with HTTPServer(("127.0.0.1", args.port), Handler) as server:
        print(f"http://127.0.0.1:{server.server_port}/route", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            return 0
