"""Carga registrar_ticket() de Persona B (chatbot_ia/tickets.py) sin copiar su codigo."""
import sys
from pathlib import Path


def _dir_chatbot() -> Path:
    aqui = Path(__file__).resolve()
    # parents[2] = raiz del repo (local); parents[1] = /app (dentro de Docker)
    for base in (aqui.parents[2], aqui.parents[1]):
        carpeta = base / "chatbot_ia"
        if (carpeta / "tickets.py").exists():
            return carpeta
    raise ImportError("No se encontro chatbot_ia/tickets.py")


def cargar():
    """Devuelve (registrar_ticket, TicketPayload) de Persona B."""
    carpeta = str(_dir_chatbot())
    if carpeta not in sys.path:
        sys.path.insert(0, carpeta)
    import esquema_ticket
    import tickets

    return tickets.registrar_ticket, esquema_ticket.TicketPayload
