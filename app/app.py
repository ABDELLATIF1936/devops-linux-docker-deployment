from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer 
Dockerfile
class Handler(BaseHTTPRequestHandler): 
def do_GET(self): 
found = self.path in ("/", "/health") 
self.send_response(200 if found else 404) 
self.end_headers() 
self.wfile.write(b"OK\n" if found else b"Not found\n") 
ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
