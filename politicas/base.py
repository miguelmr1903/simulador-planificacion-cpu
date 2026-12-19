from abc import ABC, abstractmethod
from typing import List, Tuple, Optional
from motor.proceso import Proceso

class PoliticaPlanificacion(ABC):
    def __init__(self, nombre: str, apropiativa: bool = False):
        self.nombre = nombre
        self.apropiativa = apropiativa

    @abstractmethod
    def seleccionar(self, cola_listos: List[Proceso], tiempo_actual: float) -> Tuple[Optional[Proceso], str]:
        """
        Recibe la cola de listos y el tiempo actual.
        Retorna: (proceso_elegido, razon_de_la_eleccion)
        """
        pass

    def verificar_apropiacion(self, proceso_actual: Proceso, nuevo_proceso: Proceso, tiempo_actual: float) -> Tuple[bool, str]:
        """
        Por defecto, una política no apropiativa no desaloja al proceso en CPU.
        Las políticas apropiativas (SRTF, Prioridades apropiativa) sobreescriben este método.
        """
        return False, ""