"""All practice exercises for the Classroom, grouped by module folder name.

Each module file in exercise_data/ exposes GROUP = {"exercises": [...], "data": {...}|None, "inject": {...}|None}.
"""
from exercise_data import m01, m02, m03, m04, m05, m06, m07
from exercise_data.mcp_all import MCP_GROUPS
from exercise_data.rag_all import RAG_GROUPS

GROUPS = {
    "01_hello_fastapi": m01.GROUP,
    "02_get_requests": m02.GROUP,
    "03_post_put_delete": m03.GROUP,
    "04_pydantic": m04.GROUP,
    "05_database": m05.GROUP,
    "06_dependencies_errors": m06.GROUP,
    "07_mini_project": m07.GROUP,
}

GROUPS.update(RAG_GROUPS)
GROUPS.update(MCP_GROUPS)
