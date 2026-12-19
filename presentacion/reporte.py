from typing import List, Dict, Any
from motor.proceso import Proceso
from motor.simulador import SegmentoGantt


def imprimir_gantt(gantt: List[SegmentoGantt], titulo: str = "Diagrama de Gantt"):
    print(f"\n--- {titulo} ---")
    if not gantt:
        print("  (Sin ejecución)")
        return
    linea_barras = "|"
    linea_tiempos = f"{gantt[0].inicio:<5g}"
    for s in gantt:
        etiqueta = f" {s.proceso} "
        linea_barras += f"{etiqueta}|"
        linea_tiempos += f"{s.fin:>{len(etiqueta) + 1}g}"
    print(linea_barras)
    print(linea_tiempos)


def imprimir_tabla_procesos(procesos: List[Proceso]):
    print(f"\n{'Proceso':<10}{'Llegada':<10}{'Ráfaga':<10}{'Fin':<10}{'Turnaround':<12}{'Espera':<10}{'Respuesta':<10}")
    print("-" * 72)
    for p in procesos:
        ta = f"{p.turnaround:.2f}" if p.turnaround is not None else "N/A"
        esp = f"{p.espera:.2f}" if p.espera is not None else "N/A"
        resp = f"{p.respuesta:.2f}" if p.respuesta is not None else "N/A"
        fin = f"{p.tiempo_fin:.2f}" if p.tiempo_fin is not None else "N/A"
        print(f"{p.nombre:<10}{p.llegada:<10g}{p.rafaga_total:<10g}{fin:<10}{ta:<12}{esp:<10}{resp:<10}")


def imprimir_tabla_comparativa(resultados: List[Dict[str, Any]]):
    print("\n=== TABLA COMPARATIVA DE POLÍTICAS ===")
    print(f"{'Política':<28}{'TA Prom':<10}{'Espera':<10}{'Resp.':<10}{'Throughp.':<12}{'Util. CPU':<10}")
    print("-" * 80)
    for r in resultados:
        m = r["metricas"]
        print(
            f"{r['nombre']:<28}"
            f"{m['turnaround_promedio']:<10.2f}"
            f"{m['espera_promedio']:<10.2f}"
            f"{m['respuesta_promedio']:<10.2f}"
            f"{m['throughput']:<12.4f}"
            f"{m['utilizacion_cpu']:<9.2f}%"
        )


def graficar_comparativa(resultados: List[Dict[str, Any]], archivo: str = "comparativa_politicas.png"):
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("\n[Aviso] matplotlib no está instalado. Ejecuta 'pip install matplotlib' para generar la gráfica.")
        return

    nombres = [r["nombre"] for r in resultados]
    esperas = [r["metricas"]["espera_promedio"] for r in resultados]
    respuestas = [r["metricas"]["respuesta_promedio"] for r in resultados]
    turnarounds = [r["metricas"]["turnaround_promedio"] for r in resultados]

    x = range(len(nombres))
    ancho = 0.25

    plt.figure(figsize=(10, 5))
    plt.bar([i - ancho for i in x], turnarounds, width=ancho, label="Turnaround prom.")
    plt.bar(x, esperas, width=ancho, label="Espera prom.")
    plt.bar([i + ancho for i in x], respuestas, width=ancho, label="Respuesta prom.")

    plt.xticks(list(x), nombres, rotation=20, ha="right")
    plt.ylabel("Tiempo")
    plt.title("Comparación de Políticas de Planificación de CPU")
    plt.legend()
    plt.tight_layout()
    plt.savefig(archivo)
    print(f"\n[OK] Gráfica guardada como '{archivo}'")