from motor.proceso import Proceso
from motor.simulador import Simulador
from politicas.basicas import Prioridades, SJF
from politicas.mlfq import SimuladorMLFQ
from presentacion.reporte import imprimir_gantt


def crear_carga_inanicion():
    procesos = [Proceso("P5", 0, 10, prioridad=5)]
    # Ráfaga 2 llegando cada 2 unidades (o ráfaga 1 cada 1 unidad) para no dejar huecos libres
    for t in range(0, 31, 2):
        procesos.append(Proceso(f"H{t}", t, 2, prioridad=1))
    return procesos


def probar_inanicion():
    print("=== 1. DEMOSTRACIÓN DE INANICIÓN (sin envejecimiento) ===")
    procesos = crear_carga_inanicion()
    sim = Simulador(procesos, Prioridades(apropiativa=True))
    sim.ejecutar()
    p5 = next(p for p in procesos if p.nombre == "P5")
    # En esta carga de t=0 a t=30, verificamos cuánto avanzó P5 antes de t=30
    ejecuciones_antes_30 = [s for s in sim.gantt if s.proceso == "P5" and s.inicio < 30]
    print(f"¿P5 se ejecutó antes de t=30?: {'SÍ' if ejecuciones_antes_30 else 'NO (sufre inanición)'}")
    print(f"Instante en que P5 finalmente pudo iniciar: t={p5.inicio_primera_vez}")


def probar_envejecimiento():
    print("\n=== 2. ENVEJECIMIENTO (garantiza ejecución de P5) ===")
    procesos = crear_carga_inanicion()
    intervalo_espera = 4  # Cada 4 unidades esperando, mejora prioridad en 1
    reloj = 0.0
    instante_ejecucion_p5 = None

    pendientes = sorted(procesos, key=lambda p: (p.llegada, p.prioridad, p.nombre))
    cola = []
    while pendientes or cola:
        while pendientes and pendientes[0].llegada <= reloj:
            p = pendientes.pop(0)
            p.ultima_entrada_listo = reloj
            cola.append(p)

        if not cola:
            reloj = pendientes[0].llegada
            continue

        # Aplicar envejecimiento a quienes están en la cola de listos
        for p in cola:
            espera = reloj - p.ultima_entrada_listo
            if espera >= intervalo_espera and p.prioridad_actual > 1:
                mejora = int(espera // intervalo_espera)
                p.prioridad_actual = max(1, p.prioridad - mejora)

        cola.sort(key=lambda p: (p.prioridad_actual, p.llegada, p.nombre))
        elegido = cola.pop(0)
        if elegido.nombre == "P5" and instante_ejecucion_p5 is None:
            instante_ejecucion_p5 = reloj
            print(f"P5 alcanzó prioridad {elegido.prioridad_actual} y ejecutó por primera vez en t={reloj:g}!")
            break
        reloj += elegido.rafaga_restante


def probar_mlfq_vs_sjf():
    print("\n=== 3. MLFQ vs SJF ===")
    datos = [("P1", 0, 8, 1), ("P2", 1, 4, 1), ("P3", 2, 9, 1), ("P4", 3, 5, 1)]

    p_sjf = [Proceso(n, ll, r, pr) for n, ll, r, pr in datos]
    sim_sjf = Simulador(p_sjf, SJF())
    sim_sjf.ejecutar()
    m_sjf = sim_sjf.obtener_metricas()

    p_mlfq = [Proceso(n, ll, r, pr) for n, ll, r, pr in datos]
    sim_mlfq = SimuladorMLFQ(p_mlfq, quantums=(2, 4, 8), intervalo_boost=20.0)
    sim_mlfq.ejecutar()
    m_mlfq = sim_mlfq.obtener_metricas()

    print(f"SJF  -> TA prom: {m_sjf['turnaround_promedio']:.2f} | Espera: {m_sjf['espera_promedio']:.2f} | Respuesta: {m_sjf['respuesta_promedio']:.2f}")
    print(f"MLFQ -> TA prom: {m_mlfq['turnaround_promedio']:.2f} | Espera: {m_mlfq['espera_promedio']:.2f} | Respuesta: {m_mlfq['respuesta_promedio']:.2f}")
    imprimir_gantt(sim_mlfq.gantt, "Gantt MLFQ (3 colas)")


if __name__ == "__main__":
    probar_inanicion()
    probar_envejecimiento()
    probar_mlfq_vs_sjf()