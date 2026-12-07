import subprocess
import sys
import unittest


class Isolation(unittest.TestCase):
    def test_worker_filter_denies_file_socket_and_process_creation(self):
        script = """
from backend.worker import restrict
import os, socket
restrict()
for operation in (lambda: open('/dev/null'), socket.socket, os.fork):
    try:
        operation()
    except PermissionError:
        continue
    raise AssertionError('Expected kernel denial')
"""
        subprocess.run([sys.executable, "-c", script], check=True, timeout=3)
