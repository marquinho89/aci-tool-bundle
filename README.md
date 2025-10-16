# ACI Tools + MCP (para Ollama)

Bundle para operar Cisco ACI (Simulator/APIC) vía tools MCP, usando Ollama como modelo.

## Estructura
- `aci_client.py` (cliente REST)
- `examples/` scripts (crear/borrar BD/EPG, show_lab_state, bootstrap)
- `examples/mcp/mcp_aci_server.py` (servidor MCP)
- `Dockerfile`, `docker-compose.yml`, `requirements.txt`, `.env.sample`

## Quickstart (host)
```bash
cp .env.sample .env   # edita APIC_URL/APIC_USER/APIC_PASS
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python - << 'PY'
from aci_client import ACIClient
c = ACIClient(); c.login()
print([t['fvTenant']['attributes']['name'] for t in c.get('fvTenant')['imdata']])
PY
```

## Docker Compose
```bash
docker compose up -d --build
# En Linux, aci-mcp usa network_mode: host para llegar al APIC (10.10.0.0/24)
```

## Cliente MCP (CLI)
```bash
npm i -g @modelcontextprotocol/cli
mcp chat
```
Configurar `~/.mcp/config.json` apuntando a Ollama (`baseUrl: http://localhost:11434/v1`) y a un `docker run` del servidor MCP (ver conversación).

## Scripts útiles
```bash
python examples/show_lab_state.py
python examples/create_bd.py
python examples/create_epg.py
python examples/delete_epg.py
python examples/delete_bd.py
python examples/bootstrap_aci_lab.py
```
