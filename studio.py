from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
import sys, json, re, webbrowser
from collections import Counter

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "presidio-main" / "presidio-anonymizer"))
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig, RecognizerResult

HOST = "127.0.0.1:8794"
RULES = re.compile(
    r"(?P<EMAIL>[\w.+-]{1,80}@[\w-]+(?:\.[\w-]+)+)"
    r"|(?P<PAN>\b[A-Z]{5}\d{4}[A-Z]\b)"
    r"|(?P<INTL>\+91[ -]?[6-9]\d{4}[ -]?\d{5}(?!\d))"
    r"|(?P<ID>(?<!\d)\d{4}[ -]?\d{4}[ -]?\d{4}(?!\d))"
    r"|(?P<MOBILE>(?<!\d)(?:\+?91[ -]?)?[6-9]\d{4}[ -]?\d{5}(?!\d))",
    re.I,
)
# Prioritize Indian country codes over generic 12-digit candidates.
def scan(text, mode):
    matches = []
    for m in RULES.finditer(text):
        kind = 'MOBILE' if m.lastgroup == 'INTL' else m.lastgroup
        if kind == "ID" and re.fullmatch(r"91[6-9]\d{9}", m.group()):
            kind = "MOBILE"
        matches.append(RecognizerResult(kind, m.start(), m.end(), 1.0))
    counts = Counter(m.entity_type for m in matches)
    op = {"labels": OperatorConfig("replace"),
          "blocks": OperatorConfig("replace", {"new_value": "██████"}),
          "remove": OperatorConfig("redact")}[mode]
    if matches:
        text = AnonymizerEngine().anonymize(text, matches, {"DEFAULT": op},
                                           merge_entities_with_spaces=False).text
    return {"result": text, "counts": counts}

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, data, mime):
        self.send_response(200)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options","DENY")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.headers.get("Host") != HOST or self.path != "/":
            return self.send_error(404)
        self.reply((ROOT/"index.html").read_bytes(),"text/html")

    def do_POST(self):
        if (self.path != "/scan" or self.headers.get("Host") != HOST
                or self.headers.get("Origin") != "http://"+HOST
                or self.headers.get_content_type() != "application/json"):
            return self.send_error(403)
        try:
            size = int(self.headers["Content-Length"])
            if not 0 < size <= 100000:
                return self.send_error(413)
            data = json.loads(self.rfile.read(size))
            text = data["text"]
            if not isinstance(text,str) or len(text)>12000:
                return self.send_error(413)
            answer = scan(text, data["mode"])
        except (KeyError, TypeError, ValueError):
            return self.send_error(400)
        self.reply(json.dumps(answer).encode(),"application/json")

if __name__ == "__main__":
    with HTTPServer(("127.0.0.1",8794),Handler) as server:
        if "--quiet" not in sys.argv:
            webbrowser.open("http://"+HOST)
        server.serve_forever()

