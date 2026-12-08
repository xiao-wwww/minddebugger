"""Standalone non-root Linux worker. Input is a checked template instance."""

import ctypes
import errno
import json
import os
from pathlib import Path
import resource
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from program import compile_program


def restrict(memory_mb=100):
    if sys.platform != "linux" or os.geteuid() == 0:
        raise RuntimeError("Requires non-root Linux")
    for kind, limit in (
        (resource.RLIMIT_CPU, 1),
        (resource.RLIMIT_AS, min(100, memory_mb) << 20),
        (resource.RLIMIT_FSIZE, 0),
        (resource.RLIMIT_CORE, 0),
    ):
        resource.setrlimit(kind, (limit, limit))
    lib = ctypes.CDLL("libseccomp.so.2")
    ptr = ctypes.c_void_p
    lib.seccomp_init.argtypes = [ctypes.c_uint32]
    lib.seccomp_init.restype = ptr
    lib.seccomp_release.argtypes = [ptr]
    lib.seccomp_release.restype = None
    lib.seccomp_rule_add.argtypes = [ptr, ctypes.c_uint32, ctypes.c_int, ctypes.c_uint]
    lib.seccomp_load.argtypes = [ptr]
    lib.seccomp_syscall_resolve_name.argtypes = [ctypes.c_char_p]
    ctx = lib.seccomp_init(0x00050000 | errno.EPERM)
    if not ctx:
        raise RuntimeError("Filter unavailable")
    # No open, sockets, process creation, ptrace or exec. Only inherited pipes
    # and memory already present in this interpreter are needed after lockdown.
    try:
        for name in "write close brk mmap munmap mremap mprotect futex rt_sigaction rt_sigprocmask rt_sigreturn sigaltstack exit exit_group".split():
            nr = lib.seccomp_syscall_resolve_name(name.encode())
            if nr < 0 or lib.seccomp_rule_add(ctx, 0x7FFF0000, nr, 0):
                raise RuntimeError("Filter setup failed")
        if lib.seccomp_load(ctx):
            raise RuntimeError("Filter installation failed")
    finally:
        lib.seccomp_release(ctx)


def execute(spec, memory_mb=100):
    source = compile_program(spec)
    statements = [compile(line, "<experiment>", "exec") for line in source.splitlines()]
    restrict(memory_mb)
    outputs, trace, objects = [], [], []

    def snapshot(value, graph):
        if not isinstance(value, list):
            return value
        for index, item in enumerate(objects):
            if item is value:
                break
        else:
            index = len(objects)
            objects.append(value)
        key = f"list-{index + 1}"
        if key not in graph:
            graph[key] = []
            graph[key].extend(snapshot(item, graph) for item in value)
        return {"ref": key}

    env = {"__builtins__": {}, "print": lambda v: outputs.append(str(v))}
    for number, statement in enumerate(statements, 1):
        exec(statement, env)
        graph = {}
        bindings = {
            k: snapshot(v, graph) for k, v in env.items() if k in ("a", "b", "c")
        }
        trace.append(
            dict(line=number, bindings=bindings, objects=graph, stdout=list(outputs))
        )
    return dict(stdout="\n".join(outputs), trace=trace)


if __name__ == "__main__":
    data = sys.stdin.buffer.read(1025)
    if len(data) > 1024:
        raise ValueError("Request too large")
    memory_mb = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    payload = json.dumps(execute(json.loads(data), memory_mb)).encode()
    if len(payload) > 16384:
        raise RuntimeError("Result too large")
    os.write(1, payload)
