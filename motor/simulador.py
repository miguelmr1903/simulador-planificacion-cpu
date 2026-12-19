import heapq
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from motor.proceso import Proceso, Estado
from politicas.base import PoliticaPlanificacion


@dataclass(order=True)
class Evento:
    tiempo: float
    prioridad_evento: int  # 0: fin_rafaga, 1: fin_quantum, 2: llegada
    tipo: str = field(compare=False)
    proceso: Optional[Proceso] = field(compare=False, default=None)


@dataclass
class SegmentoGantt:
    proceso: str
    inicio: float
    fin: float


class Simulador:
    def __init__(
        self,
        procesos: List[Proceso],
        politica: PoliticaPlanificacion,
        quantum: Optional[float] = None,
        costo_cambio_contexto: float = 0.0,
        paso_a_paso: bool = False
    ):
        self.procesos = procesos
        self.politica = politica
        self.quantum = quantum
        self.costo_cc = costo_cambio_contexto
        self.paso_a_paso = paso_a_paso

        self.reloj: float = 0.0
        self.eventos: List[Evento] = []
        self.cola_listos: List[Proceso] = []
        self.proceso_en_cpu: Optional[Proceso] = None
        self.ultimo_proceso: Optional[Proceso] = None
        self.inicio_ejecucion_actual: float = 0.0
        self.tiempo_ocupado_cpu: float = 0.0
        self.gantt: List[SegmentoGantt] = []
        self.traza: List[Dict[str, Any]] = []

    def _agendar(self, tiempo: float, tipo: str, proceso: Optional[Proceso] = None):
        orden = {"FIN_RAFAGA": 0, "FIN_QUANTUM": 1, "LLEGADA": 2}.get(tipo, 3)
        heapq.heappush(self.eventos, Evento(tiempo, orden, tipo, proceso))

    def _registrar_traza(self, evento: str, razon: str):
        listos_str = [f"{p.nombre}(rest={p.rafaga_restante:g})" for p in self.cola_listos]
        cpu_str = self.proceso_en_cpu.nombre if self.proceso_en_cpu else "IDLE"
        registro = {
            "t": self.reloj,
            "evento": evento,
            "cpu": cpu_str,
            "cola_listos": listos_str,
            "razon": razon
        }
        self.traza.append(registro)
        if self.paso_a_paso:
            print(f"[t={self.reloj:g}] Evento: {evento} | CPU: {cpu_str} | Listos: {listos_str} | Razón: {razon}")
            input("  (Presiona Enter para continuar...)")

    def _despachar(self, razon: str):
        if not self.cola_listos or self.proceso_en_cpu is not None:
            return

        elegido, motivo = self.politica.seleccionar(self.cola_listos, self.reloj)
        if elegido is None:
            return

        self.cola_listos.remove(elegido)

        # Cobrar costo de cambio de contexto si el proceso anterior fue distinto
        if self.costo_cc > 0 and self.ultimo_proceso is not None and self.ultimo_proceso is not elegido:
            self.gantt.append(SegmentoGantt("CC", self.reloj, self.reloj + self.costo_cc))
            self.reloj += self.costo_cc

        elegido.estado = Estado.EJECUTANDO
        if elegido.inicio_primera_vez is None:
            elegido.inicio_primera_vez = self.reloj

        self.proceso_en_cpu = elegido
        self.inicio_ejecucion_actual = self.reloj

        if self.quantum is not None and elegido.rafaga_restante > self.quantum:
            self._agendar(self.reloj + self.quantum, "FIN_QUANTUM", elegido)
        else:
            self._agendar(self.reloj + elegido.rafaga_restante, "FIN_RAFAGA", elegido)

        self._registrar_traza(f"DESPACHO({elegido.nombre})", f"{razon} -> {motivo}")

    def _cerrar_rafaga_cpu(self):
        if self.proceso_en_cpu is None:
            return
        duracion = self.reloj - self.inicio_ejecucion_actual
        if duracion > 0:
            self.proceso_en_cpu.rafaga_restante = round(self.proceso_en_cpu.rafaga_restante - duracion, 6)
            self.tiempo_ocupado_cpu += duracion
            self.gantt.append(SegmentoGantt(self.proceso_en_cpu.nombre, self.inicio_ejecucion_actual, self.reloj))
        self.ultimo_proceso = self.proceso_en_cpu

    def ejecutar(self):
        for p in self.procesos:
            self._agendar(p.llegada, "LLEGADA", p)

        while self.eventos:
            ev = heapq.heappop(self.eventos)

            # Ignorar eventos obsoletos (por ejemplo, si el proceso ya fue desalojado)
            if ev.tipo in ("FIN_RAFAGA", "FIN_QUANTUM"):
                if self.proceso_en_cpu is not ev.proceso:
                    continue

            self.reloj = ev.tiempo

            if ev.tipo == "LLEGADA":
                p = ev.proceso
                p.estado = Estado.LISTO
                p.ultima_entrada_listo = self.reloj
                self.cola_listos.append(p)

                if self.proceso_en_cpu is not None and self.politica.apropiativa:
                    debe_desalojar, motivo = self.politica.verificar_apropiacion(self.proceso_en_cpu, p, self.reloj)
                    if debe_desalojar:
                        saliente = self.proceso_en_cpu
                        self._cerrar_rafaga_cpu()
                        saliente.estado = Estado.LISTO
                        saliente.ultima_entrada_listo = self.reloj
                        self.cola_listos.append(saliente)
                        self.proceso_en_cpu = None
                        self._registrar_traza(f"DESALOJO({saliente.nombre})", motivo)
                        self._despachar("Reasignación tras desalojo")
                        continue

                self._registrar_traza(f"LLEGADA({p.nombre})", "Proceso entra a cola de listos")
                # Solo despachar si no hay otro evento en este mismo instante t
                hay_otro_evento_ahora = self.eventos and self.eventos[0].tiempo == self.reloj
                if self.proceso_en_cpu is None and not hay_otro_evento_ahora:
                    self._despachar("CPU libre")

            elif ev.tipo == "FIN_RAFAGA":
                p = self.proceso_en_cpu
                self._cerrar_rafaga_cpu()
                p.estado = Estado.TERMINADO
                p.tiempo_fin = self.reloj
                self.proceso_en_cpu = None
                self._registrar_traza(f"FIN_RAFAGA({p.nombre})", "Proceso completado y liberado")
                self._despachar("CPU libre tras finalización")

            elif ev.tipo == "FIN_QUANTUM":
                p = self.proceso_en_cpu
                self._cerrar_rafaga_cpu()
                p.estado = Estado.LISTO
                p.ultima_entrada_listo = self.reloj
                self.cola_listos.append(p)
                self.proceso_en_cpu = None
                self._registrar_traza(f"FIN_QUANTUM({p.nombre})", "Expiró quantum, regresa a listos")
                self._despachar("CPU libre tras expiración de quantum")

    def obtener_metricas(self) -> Dict[str, Any]:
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
            "utilizacion_cpu": (self.tiempo_ocupado_cpu / tiempo_total) * 100.0,
            "tiempo_total": tiempo_total
        }