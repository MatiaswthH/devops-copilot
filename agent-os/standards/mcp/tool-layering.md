# MCP Tool Layering

`server.py` registers tools only. All logic lives in `src/tools/`.

```python
# server.py
from src.tools.pods import get_pods as _get_pods

@mcp.tool()
def get_pods(namespace: str = "demo") -> list[dict]:
    """Lista los pods de un namespace y muestra su estado actual."""
    return _get_pods(get_core_v1_client(), namespace=namespace)
```

```python
# src/tools/pods.py
def get_pods(core_v1: client.CoreV1Api, namespace: str = "demo") -> list[dict]:
```

- The k8s client is the **first positional arg** of every tool function
- Tool functions never call `get_core_v1_client()` / `get_custom_objects_client()` — only `server.py` does
- Why: unit tests pass a fake client and run with no `kind` cluster up
- Import implementations aliased with `_` so the registered tool keeps the public name
- The wrapper does nothing but build the client and forward args — no logic, no parsing
