"""Gráfica SIR con dos escalas: S es miles de veces mayor que I y R, y con un solo eje no se ven."""
from ui.estilo import C, dar_espacio, leyenda


def dibujar_sir_dos_escalas(eje_s, eje_ir, meses, susceptibles, infectados, recuperados, poblacion,
                            infectados_euler=None):
    """Susceptibles en el eje izquierdo; infectados y recuperados en el derecho."""
    eje_s.cla()
    eje_ir.cla()
    eje_s.plot(meses, susceptibles, color=C['S'], lw=2.2, marker='o', ms=3.5,
               label='S  Susceptibles (eje izq.)')
    eje_ir.plot(meses, infectados, color=C['I'], lw=2.4, marker='o', ms=3.5, label='I  Infectados (eje der.)')
    eje_ir.plot(meses, recuperados, color=C['R'], lw=2.2, marker='o', ms=3.5,
                label='R  Recuperados (eje der.)')
    if infectados_euler is not None:
        eje_ir.plot(meses, infectados_euler, color=C['I_eu'], lw=1.5, ls='--', label='I  Euler (eje der.)')

    eje_s.set_xlim(meses[0], meses[-1])
    if max(infectados.max(), recuperados.max()) > 0.2 * poblacion:
        # Brote grande: las tres curvas se comparan bien, así que ambos ejes usan la misma escala.
        eje_s.set_ylim(0, poblacion)
        dar_espacio(eje_s, 0.26)
        eje_ir.set_ylim(eje_s.get_ylim())
    else:
        # Brote pequeño: cada eje se ajusta a sus datos; S no parte de cero.
        cambio = max(poblacion - susceptibles.min(), 0.002 * poblacion)
        eje_s.set_ylim(susceptibles.min() - 0.15 * cambio, poblacion + 0.45 * cambio)
        eje_ir.set_ylim(0, None)
        dar_espacio(eje_ir, 0.26)
    # La leyenda va en el eje superior para que ninguna curva la tape.
    leyenda(eje_ir, loc='upper center', ncol=2, fontsize=7.6, ejes_extra=(eje_s,))
