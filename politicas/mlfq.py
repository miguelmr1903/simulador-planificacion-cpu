from typing import List, Tuple, Optional
from motor.proceso import Proceso, Estado
from motor.simulador import SegmentoGantt


class SimuladorMLFQ:
    """
    Cola multinivel con retroalimentación (MLFQ) de 3 colas:
    - Q0 (alta prioridad): Round Robin con q0
    - Q1 (media prioridad): Round Robin con q1
    - Q2 (baja prioridad): Round Robin con q2
    Incluye democión al agotar quantum y boost periódico para evitar inanición.
    """
    def __init__(self, procesos: List[Proceso], quantums=(2, 4, 8), intervalo_boost: float = 20.0):
        self.procesos = sorted(procesos, key=lambda p: (p.llegada, p.nombre))
        self.quantums = quantums
        self.intervalo_boost = intervalo_boost

        self.reloj: float = 0.0
        self.colas: List[List[Proceso]] = [[], [], []]
        self.gantt: List[SegmentoGantt] = []
        self.pendientes = list(self.procesos)
        self.proximo_boost = intervalo_boost

    def _agregar_llegadas(self):
        while self.pendientes and self.pendientes[0].llegada <= self.reloj:
            p = self.pendientes.pop(0)
            p.estado = Estado.LISTO
            p.cola_mlfq = 0
            self.colas[0].append(p)

    def _aplicar_boost(self):
        if self.reloj >= self.proximo_boost:
            for nivel in (1, 2):
                while self.colas[nivel]:
                    p = self.colas[nivel].pop(0)
                    p.cola_mlfq = 0
                    self.colas[0].append(p)
            self.proximo_boost += self.intervalo_boost

    def ejecutar(self):
        while self.pendientes or any(self.colas):
            self._agregar_llegadas()
            self._aplicar_boost()

            # Buscar la cola no vacía de mayor prioridad
            nivel = next((i for i in range(3) if self.colas[i]), None)
            if nivel is None:
                # CPU libre: avanzar al próximo proceso que llegue
                self.reloj = self.pendientes[0].llegada
                continue

            p = self.colas[nivel].pop(0)
            p.estado = Estado.EJECUTANDO
            if p.inicio_primera_vez is None:
                p.inicio_primera_vez = self.reloj

            q = self.quantums[nivel]
            tiempo_ejec = min(q, p.rafaga_restante)
            inicio = self.reloj
            self.reloj = round(self.reloj + tiempo_ejec, 6)
            p.rafaga_restante = round(p.rafaga_restante - tiempo_ejec, 6)
            self.gantt.append(SegmentoGantt(f"{p.nombre}(Q{nivel})", inicio, self.reloj))

            # Agregar nuevos procesos que llegaron durante la ráfaga
            self._agregar_llegadas()

            if p.rafaga_restante <= 0:
                p.estado = Estado.TERMINADO
                p.tiempo_fin = self.reloj
            else:
                # Democión al agotar el quantum
                if nivel < 2:
                    p.cola_mlfq = nivel + 1
                self.colas[p.cola_mlfq].append(p)
                p.estado = Estado.LISTO

    def obtener_metricas(self):
        n = len(self.procesos)
        turnarounds = [p.turnaround for p in self.procesos if p.turnaround is not None]
        esperas = [p.espera for p in self.procesos if p.espera is not None]
        respuestas = [p.respuesta for p in self.procesos if p.respuesta is not None]
        tiempo_total = self.reloj if self.reloj > 0 else 1.0
        return {
            "turnaround_promedio": sum(turnarounds) / n if n else 0.0,
            "espera_promedio": sum(esperas) / n if n else 0.0,
            "respuesta_promedio": sum(respuestas) / n if n else 0.0,
            "throughput": n / tiempo_total,
        }