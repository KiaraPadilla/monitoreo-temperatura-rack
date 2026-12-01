from pydantic import BaseModel, ConfigDict, Field


class TicketPayload(BaseModel):
    """JSON que prepara la IA y que consume registrar_ticket(). Ver CONTRATO.md."""
    model_config = ConfigDict(extra="forbid")  # no se permiten campos extra
    equipo_id: str = Field(pattern=r"^RACK-\d{2}$")
    incidente_id: str = Field(pattern=r"^INC-\d{3}$")
    temperatura_c: float
    resumen: str = Field(min_length=10)
    cola_atencion: str = Field(min_length=3)
