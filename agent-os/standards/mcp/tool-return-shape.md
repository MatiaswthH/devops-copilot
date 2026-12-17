# Forma de retorno de las Tools

Las tools devuelven `dict` / `list[dict]` de primitivos. Nunca objetos
crudos del cliente de Kubernetes.

```python
{
    "name": pod.metadata.name,
    "status": "CrashLoopBackOff",        # waiting.reason, o phase si no hay
    "ready": "1/2",                      # contenedores listos / totales
    "restarts": 5,                       # suma de todos los contenedores
    "last_terminated_reason": "OOMKilled",
}
```

**Exponer la causa real, no el estado aparente.** Si el objeto de k8s
esconde el motivo en otra rama, hay que sacarlo igual:

- `last_state.terminated.reason` → un contenedor que ya murió no queda en
  `waiting`; sin este campo el agente solo ve `Running` y no ve por qué
  reinició
- `last_timestamp or event_time` → eventos nuevos solo traen uno de los dos

Formatos:

- Contadores compuestos como string estilo `kubectl`: `"0/1"`
- Referencias a objetos como `"Kind/name"`: `"Pod/payments-api-abc"`
- Timestamps con `.isoformat()`, o `None`
- Campo ausente → `None`, nunca se omite la clave
- Ordenar listas por relevancia antes de devolver (eventos: más reciente primero)
