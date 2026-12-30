"""Checks and Inspector support for the MCP labs.

Student code (server.py) runs as a real MCP server in a subprocess; we talk to it with the raw JSON-RPC
client from tracks/mcp/mcp_wire.py. Every test starts a FRESH server in an empty folder, so state never leaks.
"""
import json
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tracks" / "mcp"))
from mcp_wire import McpClient, McpError  # noqa: E402

from judge import _eq, _short, _subset  # noqa: E402

METHOD_LABEL = {"tools/list": "tools/list", "tools/call": "tools/call", "resources/list": "resources/list",
                "resources/templates/list": "resources/templates/list", "resources/read": "resources/read",
                "prompts/list": "prompts/list", "prompts/get": "prompts/get"}


def write_project(folder: str, files: dict[str, str]) -> None:
    for rel, text in files.items():
        path = Path(folder) / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def start_client(folder: str, timeout: float = 10.0) -> tuple[McpClient, dict]:
    """Launch server.py and do the MCP handshake. Returns (client, initialize result)."""
    client = McpClient([sys.executable, "server.py"], cwd=folder, timeout=timeout, env={"MINIRAG_OFFLINE": "1"})
    try:
        return client, client.initialize()
    except McpError:
        client.close()
        raise


def _texts(result: dict) -> list[str]:
    return [p.get("text", "") for p in result.get("content", []) if p.get("type") == "text"]


def judge_mcp_step(step: dict, reply: dict) -> str:
    """'' = pass, otherwise a Hinglish explanation."""
    exp, method = step["expect"], step["method"]
    if "error" in reply:
        if exp.get("rpc_error"):
            return ""
        return f"Server ne protocol error diya: {_short(reply['error'])}"
    if exp.get("rpc_error"):
        return "Yahan server se error (JSON-RPC error) aana chahiye tha, par success mila"
    result = reply["result"]

    if method == "tools/list":
        tools = {t["name"]: t for t in result.get("tools", [])}
        for name in exp.get("names_include", []):
            if name not in tools:
                return f"Tool '{name}' nahi mila. Abhi ye tools hain: {sorted(tools)}"
        if "names_equal" in exp and sorted(tools) != sorted(exp["names_equal"]):
            return f"Tools ye hone chahiye: {sorted(exp['names_equal'])} | mile: {sorted(tools)}"
        for name in exp.get("descriptions", []):
            if not (tools.get(name, {}).get("description") or "").strip():
                return f"Tool '{name}' ka description khaali hai. Docstring likho (model isi se samajhta hai)"
        for name, required in exp.get("required", {}).items():
            have = tools.get(name, {}).get("inputSchema", {}).get("required", [])
            if sorted(have) != sorted(required):
                return f"Tool '{name}' ke required arguments {sorted(required)} hone chahiye | mile: {sorted(have)}"
        for name, props in exp.get("props", {}).items():
            have = tools.get(name, {}).get("inputSchema", {}).get("properties", {})
            for prop, typ in props.items():
                if have.get(prop, {}).get("type") != typ:
                    return f"Tool '{name}' ka argument '{prop}' type '{typ}' hona chahiye | mila: {have.get(prop, {}).get('type')}"
        return ""

    if method == "tools/call":
        want_error = exp.get("is_error", False)
        if bool(result.get("isError")) != want_error:
            body = " ".join(_texts(result))[:160]
            return ("Error aana chahiye tha (isError=true), par tool chal gaya" if want_error
                    else f"Tool ne error diya: {body}")
        texts = _texts(result)
        first = texts[0].strip() if texts else ""
        if "text" in exp and first != str(exp["text"]).strip():
            return f"Text '{exp['text']}' chahiye tha | mila: '{first[:160]}'"
        needles = exp.get("text_contains", [])
        for needle in ([needles] if isinstance(needles, str) else needles):
            if needle.lower() not in " ".join(texts).lower():
                return f"Jawab mein '{needle}' hona chahiye | mila: '{first[:160]}'"
        if "structured" in exp and not _subset(exp["structured"], result.get("structuredContent")):
            return f"structuredContent mein ye hona chahiye: {_short(exp['structured'])} | mila: {_short(result.get('structuredContent'))}"
        if "json_text" in exp:
            try:
                parsed = json.loads(first)
            except ValueError:
                return f"Tool ka text JSON hona chahiye | mila: '{first[:120]}'"
            if not _subset(exp["json_text"], parsed):
                return f"JSON mein ye hona chahiye: {_short(exp['json_text'])} | mila: {_short(parsed)}"
        return ""

    if method == "resources/list":
        uris = [r["uri"] for r in result.get("resources", [])]
        for uri in exp.get("uris_include", []):
            if uri not in uris:
                return f"Resource '{uri}' nahi mila. Abhi ye hain: {uris}"
        return ""

    if method == "resources/templates/list":
        templates = [t["uriTemplate"] for t in result.get("resourceTemplates", [])]
        for tpl in exp.get("templates_include", []):
            if tpl not in templates:
                return f"Resource template '{tpl}' nahi mila. Abhi ye hain: {templates}"
        return ""

    if method == "resources/read":
        text = " ".join(c.get("text", "") for c in result.get("contents", []))
        if "text" in exp and text.strip() != str(exp["text"]).strip():
            return f"Text '{exp['text']}' chahiye tha | mila: '{text[:160]}'"
        for needle in exp.get("text_contains", []):
            if needle.lower() not in text.lower():
                return f"Resource mein '{needle}' hona chahiye | mila: '{text[:160]}'"
        return ""

    if method == "prompts/list":
        prompts = {p["name"]: p for p in result.get("prompts", [])}
        for name in exp.get("names_include", []):
            if name not in prompts:
                return f"Prompt '{name}' nahi mila. Abhi ye hain: {sorted(prompts)}"
        for name, args in exp.get("args", {}).items():
            have = [a["name"] for a in prompts.get(name, {}).get("arguments", [])]
            if sorted(have) != sorted(args):
                return f"Prompt '{name}' ke arguments {sorted(args)} hone chahiye | mile: {sorted(have)}"
        return ""

    if method == "prompts/get":
        messages = result.get("messages", [])
        if len(messages) < exp.get("messages_min", 1):
            return f"Kam se kam {exp.get('messages_min', 1)} message chahiye, mile {len(messages)}"
        body = " ".join(m.get("content", {}).get("text", "") for m in messages)
        for needle in exp.get("text_contains", []):
            if needle.lower() not in body.lower():
                return f"Prompt mein '{needle}' hona chahiye | mila: '{body[:200]}'"
        if "first_role" in exp and messages[0].get("role") != exp["first_role"]:
            return f"Pehle message ka role '{exp['first_role']}' hona chahiye | mila: '{messages[0].get('role')}'"
        return ""

    return ""


def run_mcp_checks(lab: dict, files: dict[str, str], hidden: dict[str, str]) -> dict:
    """Run every test of an MCP lab against a fresh server process. Same result shape as the web labs."""
    results, server_error, error = [], "", ""
    for index, test in enumerate(lab["backend_tests"]):
        with tempfile.TemporaryDirectory() as tmp:
            write_project(tmp, {**hidden, **files})
            detail = ""
            client = None
            try:
                client, _ = start_client(tmp)
                for number, step in enumerate(test["steps"], start=1):
                    reply = client.request(step["method"], step["params"])
                    problem = judge_mcp_step(step, reply)
                    if problem:
                        prefix = f"Step {number} ({step['method']}): " if len(test["steps"]) > 1 else ""
                        detail = prefix + problem
                        break
                if client.bad_lines and not detail:
                    detail = f"Server ne stdout par protocol ke alawa kuch likha (print() mat karo!): {client.bad_lines[0][:80]}"
            except McpError as exc:
                detail = str(exc)
                if index == 0:                      # the very first start failed: report it once, clearly
                    error = detail
            finally:
                if client:
                    client.close()
            results.append({"kind": "mcp", "label": test["label"], "ok": not detail, "detail": detail,
                            "summary": "  →  ".join(s["method"] + (f" {s['params'].get('name') or s['params'].get('uri') or ''}" if s.get("params") else "") for s in test["steps"])})
        if error:
            break
    if error:
        return {"error": error, "results": [], "passed": 0, "total": len(lab["backend_tests"]), "all_passed": False, "server_error": ""}
    for chk in lab.get("code_checks", []):
        ok = re.search(chk["pattern"], files[chk["file"]], flags=re.S) is not None
        results.append({"kind": "code", "label": chk["label"], "ok": ok, "summary": chk["file"],
                        "detail": "" if ok else f"{chk['file']} mein ye abhi nahi mila"})
    passed = sum(r["ok"] for r in results)
    return {"error": "", "results": results, "passed": passed, "total": len(results),
            "all_passed": passed == len(results), "server_error": ""}


class Inspector:
    """One live MCP session for the Inspector panel (a persistent server process)."""

    def __init__(self):
        self.client: McpClient | None = None
        self.folder: tempfile.TemporaryDirectory | None = None
        self.lab: str | None = None
        self._seen = 0

    def stop(self):
        if self.client:
            self.client.close()
        if self.folder:
            self.folder.cleanup()
        self.client, self.folder, self.lab, self._seen = None, None, None, 0

    def start(self, lab_id: str, files: dict[str, str]) -> dict:
        self.stop()
        self.folder = tempfile.TemporaryDirectory()
        write_project(self.folder.name, files)
        try:
            self.client, info = start_client(self.folder.name)
        except McpError:
            self.stop()
            raise
        self.lab = lab_id
        listing = {}
        for key, method, field in (("tools", "tools/list", "tools"), ("resources", "resources/list", "resources"),
                                   ("templates", "resources/templates/list", "resourceTemplates"), ("prompts", "prompts/list", "prompts")):
            reply = self.client.request(method, {})
            listing[key] = reply.get("result", {}).get(field, []) if "result" in reply else []
        return {"server": info, **listing, "trace": self._new_trace()}

    def request(self, method: str, params: dict) -> dict:
        if not self.client:
            raise McpError("Press 'Connect' first.")
        reply = self.client.request(method, params)
        return {"reply": reply, "trace": self._new_trace()}

    def _new_trace(self) -> list[dict]:
        trace = self.client.trace[self._seen:]
        self._seen = len(self.client.trace)
        return trace
