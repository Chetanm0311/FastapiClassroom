"""Step builders for MCP lab tests (each step is ONE JSON-RPC request plus what we expect back)."""
from .common import T  # noqa: F401  (re-exported so lab files import everything from here)


def _step(method: str, params: dict | None, **expect) -> dict:
    return {"method": method, "params": params if params is not None else {}, "expect": expect}


def tools_list(**expect):
    return _step("tools/list", {}, **expect)


def call(name: str, arguments: dict | None = None, **expect):
    return _step("tools/call", {"name": name, "arguments": arguments or {}}, **expect)


def resources_list(**expect):
    return _step("resources/list", {}, **expect)


def templates_list(**expect):
    return _step("resources/templates/list", {}, **expect)


def read(uri: str, **expect):
    return _step("resources/read", {"uri": uri}, **expect)


def prompts_list(**expect):
    return _step("prompts/list", {}, **expect)


def get_prompt(name: str, arguments: dict | None = None, **expect):
    return _step("prompts/get", {"name": name, "arguments": arguments or {}}, **expect)


def code_check(label: str, pattern: str, file: str = "server.py") -> dict:
    """Static check on the student's source (comments are not stripped for Python, so keep patterns specific)."""
    return {"label": label, "file": file, "pattern": pattern}


SERVER_HEAD = '''from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

mcp = MCPServer("{name}")
'''

SERVER_TAIL = '''
if __name__ == "__main__":
    mcp.run()   # stdio: ye server stdout par SIRF protocol likhta hai. print() mat karna!
'''
