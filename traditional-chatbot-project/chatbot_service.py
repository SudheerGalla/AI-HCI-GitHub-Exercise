import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from sample_chatbot import get_bot_response


SERVICE_NAME = "student-support-chatbot"


class ChatbotAPIHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_OPTIONS(self):
        self._send_json(204, {})

    def do_GET(self):
        path = urlparse(self.path).path

        if path == "/health":
            self._send_json(200, {"status": "ok", "service": SERVICE_NAME})
            return

        if path == "/":
            self._send_json(
                200,
                {
                    "service": SERVICE_NAME,
                    "endpoints": {
                        "POST /chat": {"body": {"message": "hello"}},
                        "GET /health": "service health check",
                    },
                },
            )
            return

        self._send_json(404, {"error": "Endpoint not found."})

    def do_POST(self):
        path = urlparse(self.path).path

        if path != "/chat":
            self._send_json(404, {"error": "Endpoint not found."})
            return

        payload = self._read_json_body()
        if payload is None:
            return

        message = payload.get("message")
        if not isinstance(message, str):
            self._send_json(
                400,
                {"error": "Request body must include a string 'message' field."},
            )
            return

        self._send_json(
            200,
            {
                "service": SERVICE_NAME,
                "message": message,
                "response": get_bot_response(message),
            },
        )

    def _read_json_body(self):
        try:
            content_length = int(self.headers.get("Content-Length", 0))
        except ValueError:
            self._send_json(400, {"error": "Content-Length must be a number."})
            return None

        if content_length == 0:
            self._send_json(400, {"error": "Request body is required."})
            return None

        try:
            body = self.rfile.read(content_length)
            payload = json.loads(body)
        except json.JSONDecodeError:
            self._send_json(400, {"error": "Request body must be valid JSON."})
            return None

        if not isinstance(payload, dict):
            self._send_json(400, {"error": "Request body must be a JSON object."})
            return None

        return payload

    def _send_json(self, status_code, payload):
        response_body = b"" if status_code == 204 else json.dumps(payload).encode("utf-8")

        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(response_body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

        if response_body:
            self.wfile.write(response_body)


def run_server(host, port):
    server = ThreadingHTTPServer((host, port), ChatbotAPIHandler)
    print(f"Chatbot AI-as-a-Service running at http://{host}:{port}")
    print("Press Ctrl+C to stop.")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def parse_args():
    parser = argparse.ArgumentParser(description="Run the chatbot as an HTTP API service.")
    parser.add_argument("--host", default="127.0.0.1", help="Host interface to bind.")
    parser.add_argument("--port", default=8000, type=int, help="Port to listen on.")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run_server(args.host, args.port)
