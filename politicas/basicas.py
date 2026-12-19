from typing import List, Tuple, Optional
from motor.proceso import Proceso
from politicas.base import PoliticaPlanificacion


class FCFS(PoliticaPlanificacion):
    def __init__(self):
        super().__init__("FCFS", apropiativa=False)

    def seleccionar(self, cola_listos: List[Proceso], tiempo_actual: float) -> Tuple[Optional[Proceso], str]:
        if not cola_listos:
            return None, ""
        elegido = min(cola_listos, key=lambda p: (p.ultima_entrada_listo, p.llegada, p.nombre))
        return elegido, f"Primero en llegar a la cola (t={elegido.ultima_entrada_listo:g})"


class SJF(PoliticaPlanificacion):
    def __init__(self):
        super().__init__("SJF", apropiativa=False)

    def seleccionar(self, cola_listos: List[Proceso], tiempo_actual: float) -> Tuple[Optional[Proceso], str]:
        if not cola_listos:
            return None, ""
        elegido = min(cola_listos, key=lambda p: (p.rafaga_restante, p.llegada, p.nombre))
        return elegido, f"Menor ráfaga restante ({elegido.rafaga_restante:g})"


class SRTF(PoliticaPlanificacion):
    def __init__(self):
        super().__init__("SRTF", apropiativa=True)

    def seleccionar(self, cola_listos: List[Proceso], tiempo_actual: float) -> Tuple[Optional[Proceso], str]:
        if not cola_listos:
            return None, ""
        elegido = min(cola_listos, key=lambda p: (p.rafaga_restante, p.llegada, p.nombre))
        return elegido, f"Menor tiempo restante ({elegido.rafaga_restante:g})"

    def verificar_apropiacion(self, proceso_actual: Proceso, nuevo_proceso: Proceso, tiempo_actual: float) -> Tuple[bool, str]:
        if nuevo_proceso.rafaga_restante < proceso_actual.rafaga_restante:
            return True, (
                f"{nuevo_proceso.nombre} (rest={nuevo_proceso.rafaga_restante:g}) tiene menor ráfaga "
                f"restante que {proceso_actual.nombre} (rest={proceso_actual.rafaga_restante:g})"
            )
        return False, ""


class RoundRobin(PoliticaPlanificacion):
    def __init__(self):
        super().__init__("Round Robin", apropiativa=False)

    def seleccionar(self, cola_listos: List[Proceso], tiempo_actual: float) -> Tuple[Optional[Proceso], str]:
        if not cola_listos:
            return None, ""
        elegido = cola_listos[0]
        return elegido, "Turno FIFO en cola de Round Robin"


class Prioridades(PoliticaPlanificacion):
    def __init__(self, apropiativa: bool = False):
        nombre = "Prioridades (Apropiativa)" if apropiativa else "Prioridades (No apropiativa)"
        super().__init__(nombre, apropiativa=apropiativa)

    def seleccionar(self, cola_listos: List[Proceso], tiempo_actual: float) -> Tuple[Optional[Proceso], str]:
        if not cola_listos:
            return None, ""
        # A menor número, mayor prioridad
        elegido = min(cola_listos, key=lambda p: (p.prioridad_actual, p.llegada, p.nombre))
        return elegido, f"Mayor prioridad (prioridad={elegido.prioridad_actual})"

    def verificar_apropiacion(self, proceso_actual: Proceso, nuevo_proceso: Proceso, tiempo_actual: float) -> Tuple[bool, str]:
        if not self.apropiativa:
            return False, ""
        if nuevo_proceso.prioridad_actual < proceso_actual.prioridad_actual:
            return True, (
                f"{nuevo_proceso.nombre} (prio={nuevo_proceso.prioridad_actual}) tiene mayor prioridad "
                f"que {proceso_actual.nombre} (prio={proceso_actual.prioridad_actual})"
            )
        return False, ""


class HRRN(PoliticaPlanificacion):
    def __init__(self):
        super().__init__("HRRN", apropiativa=False)

    def _response_ratio(self, p: Proceso, tiempo_actual: float) -> float:
        espera = max(0.0, tiempo_actual - p.llegada)
        return (espera + p.rafaga_restante) / p.rafaga_restante

    def seleccionar(self, cola_listos: List[Proceso], tiempo_actual: float) -> Tuple[Optional[Proceso], str]:
        if not cola_listos:
            return None, ""
        elegido = max(cola_listos, key=lambda p: (self._response_ratio(p, tiempo_actual), -p.llegada))
        rr = self._response_ratio(elegido, tiempo_actual)
        return elegido, f"Mayor tasa de respuesta (RR={rr:.2f})"