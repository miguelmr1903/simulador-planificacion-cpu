from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class Estado(Enum):
    NUEVO = "NUEVO"
    LISTO = "LISTO"
    EJECUTANDO = "EJECUTANDO"
    BLOQUEADO = "BLOQUEADO"
    TERMINADO = "TERMINADO"


@dataclass
class Proceso:
    nombre: str
    llegada: float
    rafaga_total: float
    prioridad: int = 1

    # Campos dinámicos de simulación
    rafaga_restante: float = field(init=False)
    prioridad_actual: int = field(init=False)
    estado: Estado = Estado.NUEVO
    cola_mlfq: int = 0

    # Métricas acumuladas
    inicio_primera_vez: Optional[float] = None
    tiempo_fin: Optional[float] = None
    tiempo_espera_actual: float = 0.0
    ultima_entrada_listo: float = 0.0

    def __post_init__(self):
        self.rafaga_restante = self.rafaga_total
        self.prioridad_actual = self.prioridad

    @property
    def turnaround(self) -> Optional[float]:
        if self.tiempo_fin is None:
            return None
        return self.tiempo_fin - self.llegada

    @property
    def espera(self) -> Optional[float]:
        if self.turnaround is None:
            return None
        return self.turnaround - self.rafaga_total

    @property
    def respuesta(self) -> Optional[float]:
        if self.inicio_primera_vez is None:
            return None
        return self.inicio_primera_vez - self.llegada