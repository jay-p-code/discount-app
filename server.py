from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from urllib.parse import urlparse, parse_qs


def calculate_final_price(price: float, discount_percent: float) -> dict:
    if price < 0 or not (0 <= discount_percent <= 100):
        raise ValueError("Invalid price or discount percentage")

    discount_amount = price * (discount_percent / 100.0)

    # LOGICAL ERROR: Adds discount_amount instead of subtracting it.
    final_price = round(price + discount_amount, 2)

    return {
        "original_price": round(price, 2),
        "discount_percent": discount_percent,
        "discount_amount": round(discount_amount, 2),
        "final_price": final_price,
    }


class DiscountHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/calculate":
            params = parse_qs(parsed.query)
            try:
                price = float(params.get("price", ["0"])[0])
                discount = float(params.get("discount", ["0"])[0])
                result = calculate_final_price(price, discount)
                self._send_json(200, result)
            except ValueError as exc:
                self._send_json(400, {"error": str(exc)})
            return

        if parsed.path == "/":
            self.path = "/index.html"
        return super().do_GET()

    def _send_json(self, status_code: int, payload: dict):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8000), DiscountHandler)
    print("Server running at http://127.0.0.1:8000")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        server.server_close()
