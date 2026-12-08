import subprocess
import sys
import unittest


class Isolation(unittest.TestCase):
    def test_admission_starts_worker_with_empty_environment(self):
        from unittest.mock import patch
        from backend.engine import admit
        admit.cache_clear()
        with patch("backend.engine.subprocess.run", wraps=subprocess.run) as invoke:
            admit("outer", 87)
        self.assertEqual(invoke.call_args.kwargs["env"], {})
        self.assertLessEqual(invoke.call_args.kwargs["timeout"], 3)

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

    def test_worker_memory_and_cpu_limits(self):
        import signal
        prefix = "from backend.worker import restrict\nrestrict(64)\n"
        memory = prefix + "try: bytearray(128 << 20)\nexcept MemoryError: pass\nelse: raise AssertionError('memory limit')"
        subprocess.run([sys.executable, "-c", memory], timeout=5, check=True)
        cpu = subprocess.run([sys.executable, "-c", prefix + "while True: pass"], timeout=5)
        self.assertEqual(cpu.returncode, -signal.SIGKILL)
