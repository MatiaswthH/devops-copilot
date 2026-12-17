# MCP Tool Docstrings

El docstring de `server.py` es la interfaz de la tool: es el texto que lee
el agente para decidir si la usa. Es la fuente de verdad.

```python
@mcp.tool()
def get_argocd_app_status(app_name: str, argocd_namespace: str = "argocd") -> dict:
    """Devuelve el estado de sync y health de una Application de ArgoCD.

    Primer paso recomendado de diagnóstico: dice si el deploy está
    `Synced`/`Healthy` o si ArgoCD ya detectó un problema.
    """
```

- **Siempre en español** — mezclar idiomas hace inconsistente la lista de tools
- Primera línea: qué devuelve. Después: **cuándo** usarla y en qué orden
  respecto a las otras tools ("primer paso recomendado", "usa esta
  herramienta para investigar CrashLoopBackOff")
- Declarar los límites que el agente debe conocer ("devuelve como máximo
  500 líneas"), si no pide salida sin techo
- Mencionar los parámetros de filtrado y su efecto ("si se pasa
  `pod_name`, filtra solo los eventos de ese pod")
- El docstring del módulo en `src/tools/` puede ser más corto y técnico —
  no hace falta que sea idéntico
