"""A tiny MCP client that speaks the RAW protocol: JSON-RPC 2.0, one JSON message per line, over stdio.

No SDK is needed on the client side, which makes it perfect for LEARNING (you see every message)
and for TESTING servers built with any SDK. The Classroom uses it for the Inspector and the checks.

    with McpClient([sys.executable, "server.py"]) as c:
        c.initialize()
        print(c.call_tool("add", {"a": 2, "b": 3}))
        for entry in c.trace:               # every message, in order
            print(entry["dir"], entry["message"])
"""
import json
import os
import queue
import subprocess
import sys
import threading

PROTOCOL_VERSION = "2025-06-18"
CLIENT_TO_SERVER = "client → server"
SERVER_TO_CLIENT = "server → client"


class McpError(Exception):
    """Raised when the server does not answer, crashes, or breaks the protocol."""


class McpClient:
    def __init__(self, command: list[str], cwd: str | None = None, env: dict | None = None, timeout: float = 10.0):
        self.timeout = timeout
        self.trace: list[dict] = []        # [{"dir": ..., "message": {...}}]
        self.bad_lines: list[str] = []     # non-JSON lines the server wrote to stdout (a protocol violation!)
        self._stderr: list[str] = []
        self._lines: queue.Queue = queue.Queue()
        self._next_id = 1
        self.proc = subprocess.Popen(
            command, cwd=cwd, env={**os.environ, "PYTHONUNBUFFERED": "1", **(env or {})},
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1,
        )
        threading.Thread(target=self._pump_stdout, daemon=True).start()
        threading.Thread(target=self._pump_stderr, daemon=True).start()

    # ---- plumbing
    def _pump_stdout(self):
        for line in self.proc.stdout:
            self._lines.put(line)
        self._lines.put(None)  # EOF: the server exited

    def _pump_stderr(self):
        for line in self.proc.stderr:
            self._stderr.append(line)
            del self._stderr[:-200]

    @property
    def stderr_tail(self) -> str:
        return "".join(self._stderr)[-1500:]

    def _send(self, obj: dict):
        self.trace.append({"dir": CLIENT_TO_SERVER, "message": obj})
        try:
            self.proc.stdin.write(json.dumps(obj) + "\n")
            self.proc.stdin.flush()
        except (BrokenPipeError, ValueError, OSError):
            raise McpError("Server band ho gaya (stdin toot gaya).\n" + self.stderr_tail)

    # ---- protocol
    def notify(self, method: str, params: dict | None = None):
        msg = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            msg["params"] = params
        self._send(msg)

    def request(self, method: str, params: dict | None = None, timeout: float | None = None) -> dict:
        """Send a request and return the FULL JSON-RPC response message (it has `result` or `error`)."""
        rid = self._next_id
        self._next_id += 1
        msg = {"jsonrpc": "2.0", "id": rid, "method": method}
        if params is not None:
            msg["params"] = params
        self._send(msg)
        while True:
            try:
                line = self._lines.get(timeout=timeout or self.timeout)
            except queue.Empty:
                raise McpError(f"Server ne {timeout or self.timeout:.0f} second mein '{method}' ka jawab nahi diya.\n" + self.stderr_tail)
            if line is None:
                raise McpError("Server beech mein hi band ho gaya (crash?).\n" + self.stderr_tail)
            line = line.strip()
            if not line:
                continue
            try:
                message = json.loads(line)
            except ValueError:
                self.bad_lines.append(line)
                self.trace.append({"dir": SERVER_TO_CLIENT, "message": {"⚠️ not JSON (protocol violation)": line}})
                continue
            self.trace.append({"dir": SERVER_TO_CLIENT, "message": message})
            if message.get("id") == rid and ("result" in message or "error" in message):
                return message
            # notifications / server requests are only recorded in the trace

    def initialize(self) -> dict:
        reply = self.request("initialize", {"protocolVersion": PROTOCOL_VERSION, "capabilities": {},
                                            "clientInfo": {"name": "classroom-client", "version": "1.0"}})
        if "error" in reply:
            raise McpError(f"initialize fail hua: {reply['error']}")
        self.notify("notifications/initialized")
        return reply["result"]

    # ---- convenience wrappers (return the `result` or raise McpError on a JSON-RPC error)
    def _result(self, method: str, params: dict | None = None) -> dict:
        reply = self.request(method, params)
        if "error" in reply:
            raise McpError(f"{method} error: {reply['error']}")
        return reply["result"]

    def list_tools(self) -> list[dict]:
        return self._result("tools/list", {}).get("tools", [])

    def call_tool(self, name: str, arguments: dict | None = None) -> dict:
        return self._result("tools/call", {"name": name, "arguments": arguments or {}})

    def list_resources(self) -> list[dict]:
        return self._result("resources/list", {}).get("resources", [])

    def list_resource_templates(self) -> list[dict]:
        return self._result("resources/templates/list", {}).get("resourceTemplates", [])

    def read_resource(self, uri: str) -> dict:
        return self._result("resources/read", {"uri": uri})

    def list_prompts(self) -> list[dict]:
        return self._result("prompts/list", {}).get("prompts", [])

    def get_prompt(self, name: str, arguments: dict | None = None) -> dict:
        return self._result("prompts/get", {"name": name, "arguments": arguments or {}})

    # ---- lifecycle
    def close(self):
        try:
            if self.proc.stdin:
                self.proc.stdin.close()
        except OSError:
            pass
        try:
            self.proc.terminate()
            self.proc.wait(timeout=3)
        except (subprocess.TimeoutExpired, OSError):
            self.proc.kill()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def server_command(script: str) -> list[str]:
    """How to launch a Python MCP server file with the same Python that runs this code."""
    return [sys.executable, script]


def text_of(result: dict) -> str:
    """Join the text parts of a tools/call result (handy for printing)."""
    return "\n".join(part.get("text", "") for part in result.get("content", []) if part.get("type") == "text")
