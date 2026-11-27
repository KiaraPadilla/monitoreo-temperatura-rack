# Monitoreo de temperatura en laboratorio TIC (Proyecto final – Herramientas TIC)

Prototipo que relaciona lectura, ficha del rack y ticket por el mismo ID (`RACK-01`, `INC-001`).

## Responsables
| Persona | Unidades | Carpetas |
|---|---|---|
| A | DevOps + IoT | `servicio_iot/`, `iac/`, `.github/`, `docker-compose.yml` |
| B | Prompt engineering e IA | `chatbot_ia/` |
| C | RPA + agente No-Code | `rpa/`, `agente_n8n/` |

## Cómo ejecutar
```bash
cp .env.example .env
docker compose up --build
```
API: http://localhost:8000/docs

## Pruebas
```bash
pip install -r servicio_iot/requirements.txt pytest
pytest
```

## Dependencias y cuentas
- Docker, Python 3.11, Git
- API de LLM (OpenRouter u otra) – clave ficticia en `.env.example`
- UiPath Studio, n8n

## Estructura
Ver `CONTRATO.md` para IDs, JSON y endpoints.

## Flujo de trabajo
Cada integrante trabaja en su rama (`git checkout -b a-devops`) y abre un pull request.
