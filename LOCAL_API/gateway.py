import os, json, hmac
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
TOKEN = os.environ.get("LOCAL_API_TOKEN", "")
if not TOKEN: raise SystemExit("Set LOCAL_API_TOKEN before starting")
class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args): pass
    def reply(self, status, obj):
        data = json.dumps(obj).encode(); self.send_response(status)
        self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(data)))
        if status == 429: self.send_header("Retry-After", "2")
        self.end_headers(); self.wfile.write(data)
    def error_json(self, status, code): self.reply(status, {"error": {"code": code, "message": code.replace("_", " ")}})
    def do_GET(self):
        if self.path == "/health": self.reply(200, {"status":"ok", "mode":"local_fixture"})
        else: self.error_json(404,"not_found")
    def do_POST(self):
        if self.path != "/v1/chat/completions": return self.error_json(404,"not_found")
        if not hmac.compare_digest(self.headers.get("Authorization", "").encode(), ("Bearer " + TOKEN).encode()): return self.error_json(401,"unauthorized")
        if self.headers.get_content_type() != "application/json": return self.error_json(415,"unsupported_media_type")
        try:
            n=int(self.headers.get("Content-Length", "0"))
            if n < 0 or n > 65536: return self.error_json(413,"payload_too_large")
            d=json.loads(self.rfile.read(n))
        except (ValueError, UnicodeError): return self.error_json(400,"invalid_json")
        if not isinstance(d,dict): return self.error_json(400,"invalid_schema")
        if d.get("model") != "gpt-4o": return self.error_json(400,"invalid_model")
        m=d.get("messages")
        if not isinstance(m,list) or not m or any(not isinstance(x,dict) or x.get("role") not in ("system","user","assistant") or not isinstance(x.get("content"),str) or not x["content"].strip() for x in m): return self.error_json(400,"invalid_messages")
        if not any(x["role"]=="user" for x in m): return self.error_json(400,"invalid_messages")
        t=d.get("temperature",1)
        if type(t) not in (float,int) or not 0<=t<=2: return self.error_json(400,"invalid_temperature")
        sim=self.headers.get("X-Test-Mode", "")
        if sim=="rate_limit": return self.error_json(429,"rate_limit")
        if sim=="unavailable": return self.error_json(503,"service_unavailable")
        self.reply(200,{"id":"local-chat-001","object":"chat.completion","model":"gpt-4o","choices":[{"index":0,"message":{"role":"assistant","content":"Local fixture response: request accepted."},"finish_reason":"stop"}],"usage":{"prompt_tokens":12,"completion_tokens":8,"total_tokens":20}})
if __name__ == "__main__": ThreadingHTTPServer(("127.0.0.1",int(os.environ.get("LOCAL_API_PORT","8765"))), Handler).serve_forever()
