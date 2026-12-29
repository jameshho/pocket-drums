#!/usr/bin/env python3.13
"""Local dev server with caching disabled. Usage: python3.13 tools/serve.py [port]"""
import http.server, sys, os

class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                      '.js': 'text/javascript', '.mjs': 'text/javascript', '.webmanifest': 'application/manifest+json',
                      '.flac': 'audio/flac', '.woff2': 'font/woff2', '.json': 'application/json'}
    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache')
        super().end_headers()

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
port = int(sys.argv[1]) if len(sys.argv) > 1 else 8173
http.server.ThreadingHTTPServer(('127.0.0.1', port), Handler).serve_forever()
