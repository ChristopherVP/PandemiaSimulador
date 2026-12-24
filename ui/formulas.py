"""Fórmulas con notación matemática (matplotlib mathtext), sin necesidad de instalar LaTeX."""
import base64
import io

import matplotlib
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

# clave del módulo -> ((fórmula, para qué se usa), ...)
FORMULAS = {
    'previa': (
        (r'R_0 = \dfrac{\beta}{\gamma}', 'Número reproductivo básico.'),
        (r'R_0 < 1 \;\Rightarrow\; \mathrm{controlada} \qquad R_0 > 1 \;\Rightarrow\; \mathrm{expansión}',
         'Clasificar el estado de la epidemia.'),
        (r'\mathrm{Tasa\ de\ ataque} = \dfrac{N - S_{final}}{N} \times 100\,\%',
         'Porcentaje de la población que se contagió.'),
    ),
    'sir': (
        (r'\dfrac{dS}{dt} = -\dfrac{\beta S I}{N}', 'Susceptibles que se contagian.'),
        (r'\dfrac{dI}{dt} = \dfrac{\beta S I}{N} - \gamma I', 'Infectados: entran y se recuperan.'),
        (r'\dfrac{dR}{dt} = \gamma I', 'Recuperados que ya no contagian.'),
        (r'R_0 = \dfrac{\beta}{\gamma}', 'Saber si la epidemia crece o se apaga.'),
    ),
    'error': (
        (r'E_a = \left| x_{real} - x_{aprox} \right|', 'Error absoluto, en personas.'),
        (r'E_r = \dfrac{\left| x_{real} - x_{aprox} \right|}{\left| x_{real} \right|} \times 100\,\%',
         'Error relativo, en porcentaje.'),
    ),
    'spline': (
        (r'S_k(x) = a_k + b_k(x - x_k) + c_k(x - x_k)^2 + d_k(x - x_k)^3', 'Polinomio cúbico de cada tramo.'),
        (r"S_k,\; S_k^{\prime},\; S_k^{\prime\prime} \;\mathrm{continuas}", 'Unir los tramos de forma suave.'),
    ),
    'derivacion': (
        (r'I^{\prime}(t) \approx \dfrac{I(t+h) - I(t-h)}{2h}', 'Puntos interiores (centrada).'),
        (r'I^{\prime}(t_0) \approx \dfrac{-3I_0 + 4I_1 - I_2}{2h}', 'Primer punto (progresiva).'),
        (r'I^{\prime}(t_n) \approx \dfrac{I_{n-2} - 4I_{n-1} + 3I_n}{2h}', 'Último punto (regresiva).'),
    ),
    'simpson': (
        (r'\int_a^b I(t)\,dt \approx \dfrac{h}{3}\left[ I_0 + 4I_1 + 2I_2 + 4I_3 + \cdots + I_n \right]',
         'Simpson compuesta: área bajo la curva (n par).'),
    ),
    'nr': (
        (r'f(\beta) = \mathrm{pico}(\beta) - I_{obs}', 'Qué tan lejos está β del dato observado.'),
        (r'f^{\prime}(\beta) \approx \dfrac{f(\beta+\delta) - f(\beta-\delta)}{2\delta}', 'Pendiente de f.'),
        (r'\beta_{n+1} = \beta_n - \dfrac{f(\beta_n)}{f^{\prime}(\beta_n)}', 'Nueva estimación de β.'),
    ),
}


def formula_png(latex: str, color: str, tam: int = 16, dpi: int = 120) -> bytes:
    """PNG con fondo transparente de una fórmula escrita sin los signos $."""
    with matplotlib.rc_context({'mathtext.fontset': 'stix', 'mathtext.default': 'it'}):
        figura = Figure(figsize=(0.1, 0.1), dpi=dpi)
        FigureCanvasAgg(figura)
        figura.text(0, 0, f'${latex}$', fontsize=tam, color=color)
        buffer = io.BytesIO()
        figura.savefig(buffer, format='png', bbox_inches='tight', pad_inches=0.04, transparent=True)
    return buffer.getvalue()


def formula_tk(latex: str, color: str, tam: int = 16):
    """PhotoImage de Tkinter; hay que conservar la referencia mientras se muestre."""
    import tkinter as tk
    return tk.PhotoImage(data=base64.b64encode(formula_png(latex, color, tam)).decode('ascii'))
