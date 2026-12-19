# Simulador de Planificación de Procesos de CPU

Proyecto del Segundo Parcial de **Sistemas Operativos**. Simulador dirigido por eventos que implementa y compara las políticas clásicas de planificación de CPU en una arquitectura de tres capas (motor, políticas y presentación).

## Integrantes
- Integrante: Miguel Marquinez Rebolledo

## Requisitos
- Python 3.10 o superior
- `matplotlib` (opcional, para generar la gráfica comparativa): `pip install matplotlib`

## Estructura del proyecto
- `motor/`: Modelo del proceso (`proceso.py`) y reloj dirigido por eventos con cambio de contexto (`simulador.py`).
- `politicas/`: Interfaz común (`base.py`), políticas básicas (`basicas.py`: FCFS, SJF, SRTF, Round Robin, Prioridades, HRRN) y MLFQ de 3 colas (`mlfq.py`).
- `presentacion/`: Diagramas de Gantt, tablas comparativas y gráficas (`reporte.py`).
- `main.py`: Ejecuta la comparativa de las 6 políticas, detalle de SRTF e impacto del cambio de contexto.
- `prueba_fase_c.py`: Demostración de inanición, envejecimiento y comparación MLFQ vs SJF.

## Ejecución
1. Comparativa de las 6 políticas y cambio de contexto (Fases A y B):
   ```powershell
   python main.py
   ```
2. Prioridades, inanición, envejecimiento y MLFQ (Fase C):
   ```powershell
   python prueba_fase_c.py
   ```