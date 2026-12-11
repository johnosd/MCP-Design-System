"""Real socket regression for the Windows duplicate-listener incident."""
import contextlib
import io
import socket
import threading
import unittest
import urllib.request
from unittest.mock import patch
from flask import Flask
from werkzeug.serving import make_server
from website_downloader.local_server import create_local_server
from website_downloader import app as web

class LocalServerTests(unittest.TestCase):
    def test_duplicate_new_and_legacy_listener_are_refused_without_affecting_first(self):
        application=Flask(__name__)
        @application.get('/')
        def index():return 'current instance'
        first=create_local_server(application,port=0)
        thread=threading.Thread(target=first.serve_forever,daemon=True);thread.start()
        try:
            if hasattr(socket,'SO_EXCLUSIVEADDRUSE'):
                self.assertEqual(first.socket.getsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE),1)
            for factory in (lambda:create_local_server(application,port=first.server_port),lambda:make_server('127.0.0.1',first.server_port,application,threaded=True)):
                with contextlib.redirect_stderr(io.StringIO()),self.assertRaises(SystemExit):factory()
                with urllib.request.urlopen(f'http://127.0.0.1:{first.server_port}/',timeout=3) as response:
                    self.assertEqual(response.read(),b'current instance')
        finally:first.shutdown();first.server_close();thread.join()

    def test_busy_port_does_not_open_browser_or_start_readiness_thread(self):
        with patch('sys.argv',['website_downloader.app','--open-browser']),patch.object(web,'create_local_server',side_effect=SystemExit(1)),patch.object(web.threading,'Thread') as thread,patch('webbrowser.open') as open_browser:
            with self.assertRaises(SystemExit):web.main()
            thread.assert_not_called();open_browser.assert_not_called()
