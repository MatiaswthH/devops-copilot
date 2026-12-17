# Tests unitarios vs de integración

Cada tool tiene dos suites separadas por archivo:

| Archivo | Depende del cluster | Qué valida |
|---|---|---|
| `test_<tool>.py` | No | Parseo, con fakes |
| `test_<tool>_integration.py` | Sí | Lectura real contra el cluster `kind` |

- Los unitarios nunca tocan la red: reciben un cliente falso como primer arg
  (ver `mcp/tool-layering.md`)
- Los de integración se marcan con `@requires_cluster`, importado de `conftest`
- El cluster `kind` es **requisito** del repo: sin él, la suite de integración
  debe fallar, no pasar en silencio

⚠️ **Gap actual:** `conftest.py` define `requires_cluster` con
`pytest.mark.skipif`, así que hoy sin cluster la suite termina en verde
salteando la integración. Pendiente de corregir para que falle.
