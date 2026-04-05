# Agent for Bug Fixing

MVP de orquestacion multiagente para tickets de bugs con tres roles:

- Investigador: realiza RCA y ubica archivos sospechosos.
- Programador: propone fix minimo con evaluacion de impacto.
- Verificador: ejecuta pruebas e intenta romper el cambio.

## Stack

- Python 3.11+
- LangGraph (orquestacion)
- CLI local
- Entrada de ticket por JSON local

## Quickstart

```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# Bash:
source .venv/Scripts/activate
pip install -e .[dev]
copy .env.example .env
```

Ejecutar con ticket de ejemplo:

```bash
bugfix-agent --ticket examples/sample_bug_ticket.json --workspace .
```

## Salida

La ejecucion genera un resumen en consola con:

- RCA del Investigador
- Propuesta del Programador
- Evidencia del Verificador (PASS/FAIL, logs)
- Resultado final del flujo

## Estructura

- `agent_framework/` Orquestador, estado, agentes y herramientas.
- `tests/` Pruebas unitarias e integracion.
- `examples/` Ticket de ejemplo para pruebas manuales.
