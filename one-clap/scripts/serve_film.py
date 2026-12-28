"""Serve a staged viewing directory, including byte-range requests for seeking."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import mimetypes,sys,re

ROOT=Path(sys.argv[1]).resolve()
class Film(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def do_GET(self):
        self.serve(True)
    def do_HEAD(self):
        self.serve(False)
    def serve(self,body):
        url=urlsplit(self.path)
        name=url.path[1:] or 'index.html'
        path=ROOT/name
        if not re.fullmatch(r'[\w-]+\.(html|txt|mp4|jpg|m4a)',name) or path.is_symlink() or not path.is_file():
            return self.send_error(404)
        total=path.stat().st_size
        start,stop=0,total-1
        match=re.fullmatch(r'bytes=(\d*)-(\d*)',self.headers.get('Range',''))
        if match:
            a,b=match.groups()
            if a:
                start=int(a)
                if b:stop=min(int(b),stop)
            elif b:start=max(0,total-int(b))
            if start>stop:
                self.send_response(416)
                self.send_header('Content-Range',f'bytes */{total}')
                self.send_header('Content-Length','0')
                self.end_headers()
                return
        count=stop-start+1
        self.send_response(206 if match else 200)
        mime=mimetypes.guess_type(name)[0] or 'application/octet-stream'
        self.send_header('Content-Type',mime+('; charset=utf-8' if mime.startswith('text/') else ''))
        self.send_header('Content-Length',str(count))
        self.send_header('Accept-Ranges','bytes')
        self.send_header('Cache-Control','private, no-cache')
        if match:self.send_header('Content-Range',f'bytes {start}-{stop}/{total}')
        if url.query=='download':
            self.send_header('Content-Disposition',f'attachment; filename="{name}"')
        self.end_headers()
        if body:
            try:
                with path.open('rb') as src:
                    self.connection.sendfile(src,offset=start,count=count)
            except (BrokenPipeError,ConnectionResetError):pass
if __name__=='__main__':
    ThreadingHTTPServer(('0.0.0.0',int(sys.argv[2])),Film).serve_forever()
