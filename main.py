from motor.proceso import Proceso
from motor.simulador import Simulador
from politicas.basicas import FCFS, SJF, SRTF, RoundRobin, Prioridades, HRRN
from presentacion.reporte import (
    imprimir_gantt,
    imprimir_tabla_procesos,
    imprimir_tabla_comparativa,
    graficar_comparativa,
)


def correr_politica(lista_procesos, politica, quantum=None, costo_cc=0.0):
    procesos = [Proceso(n, ll, r, pr) for n, ll, r, pr in lista_procesos]
    sim = Simulador(procesos, politica, quantum=quantum, costo_cambio_contexto=costo_cc)
    sim.ejecutar()
    return {
        "nombre": politica.nombre if quantum is None else f"{politica.nombre} (q={quantum})",
        "procesos": procesos,
        "gantt": sim.gantt,
        "metricas": sim.obtener_metricas(),
    }


if __name__ == "__main__":
    carga = [("P1", 0, 8, 2), ("P2", 1, 4, 1), ("P3", 2, 9, 3), ("P4", 3, 5, 2)]

    politicas = [
        (FCFS(), None),
        (SJF(), None),
        (SRTF(), None),
        (RoundRobin(), 4),
        (Prioridades(apropiativa=True), None),
        (HRRN(), None),
    ]

    resultados = [correr_politica(carga, pol, q) for pol, q in politicas]
    imprimir_tabla_comparativa(resultados)
    graficar_comparativa(resultados)

    # Mostrar detalle y Gantt de SRTF
    print("\n--- Detalle SRTF ---")
    imprimir_tabla_procesos(resultados[2]["procesos"])
    imprimir_gantt(resultados[2]["gantt"], "Gantt SRTF")

    # Demostración de cambio de contexto (quantum 1 vs quantum 4 con costo 0.5)
    print("\n=== IMPACTO DEL CAMBIO DE CONTEXTO (costo = 0.5) ===")
    rr_q1 = correr_politica(carga, RoundRobin(), quantum=1, costo_cc=0.5)
    rr_q4 = correr_politica(carga, RoundRobin(), quantum=4, costo_cc=0.5)
    print(f"RR q=1 -> Throughput: {rr_q1['metricas']['throughput']:.4f} | Utilización CPU: {rr_q1['metricas']['utilizacion_cpu']:.2f}%")
    print(f"RR q=4 -> Throughput: {rr_q4['metricas']['throughput']:.4f} | Utilización CPU: {rr_q4['metricas']['utilizacion_cpu']:.2f}%")