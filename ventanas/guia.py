"""Pestaña "Guía de Uso"."""
import tkinter as tk
import webbrowser

from core.estado_global import MESES, FUENTE_PDF_NOMBRE, FUENTE_PDF_URL
from ui.componentes import crear_area_scrollable
from ui.estilo import C
from ventanas.registro import TEMAS

EMOJIS_TEMA = {'sir': '📈', 'error': '🎯', 'spline': '🧩', 'derivacion': '🚀', 'simpson': '🏥', 'nr': '🔧'}

PASOS = (
    ('🎛️', 'Ajusta los datos', 'En «Panel de Simulación» mueve β, γ, I0 y N con los deslizadores.'),
    ('▶️', 'Aplica la simulación', 'Pulsa «Aplicar Simulación»: se calcula y se guarda en el historial.'),
    ('👆', 'Elige un resultado', 'Aparecen 6 botones; cada uno abre sus 4 gráficas numeradas.'),
    ('📖', 'Lee la teoría y el análisis', 'Arriba están las fórmulas y abajo la explicación de cada gráfica.'),
    ('💾', 'Guarda en PDF', 'Un reporte por resultado o el completo: una hoja por gráfica con su análisis.'),
    ('📊', 'Revisa el historial', 'Consulta estadísticas, recarga parámetros o restaura de la papelera 🗑️.'),
    ('🌗', 'Cambia el tema', 'El botón de la esquina superior derecha alterna entre claro ☀️ y oscuro 🌙.'),
    ('🔄', 'Empieza de nuevo', 'El botón «Reiniciar» recupera los valores iniciales.'),
)

PARAMETROS = (
    '🦠  β (beta): qué tan fácil se contagia el COVID-19.',
    '💚  γ (gamma): qué tan rápido se recupera la gente (1/γ = duración en días).',
    '🤒  I0: personas infectadas al inicio.',
    '👥  N: población total del Distrito Metropolitano de Quito.',
    '🚨  R0 = β/γ: si es mayor que 1 la epidemia crece 📈; si es menor que 1 se apaga 📉.',
)


class GuiaUso:
    def __init__(self, contenedor, descripciones, colores, on_ir_a_simulacion):
        self.interior = crear_area_scrollable(contenedor)
        self._introduccion()
        self._pasos()
        self._resultados(descripciones, colores)
        self._fuente()
        tk.Button(self.interior, text='🎛️  Ir al Panel de Simulación  🚀', bg=C['acento'],
                  fg=C['sobre_color'], font=('Consolas', 11, 'bold'), relief=tk.FLAT, bd=0, padx=18,
                  pady=12, cursor='hand2', command=on_ir_a_simulacion).pack(pady=28)

    def _titulo(self, texto):
        tk.Label(self.interior, text=texto, bg=C['bg'], fg=C['acento'], font=('Consolas', 13, 'bold'),
                 anchor='w').pack(fill=tk.X, padx=26, pady=(22, 8))

    def _texto(self, texto):
        tk.Label(self.interior, text=texto, bg=C['bg'], fg=C['txt'], font=('Consolas', 10),
                 wraplength=900, justify=tk.LEFT, anchor='w').pack(fill=tk.X, padx=26, pady=2)

    def _tarjeta(self, titulo, descripcion, color):
        marco = tk.Frame(self.interior, bg=C['panel'], highlightbackground=color, highlightthickness=1)
        marco.pack(fill=tk.X, padx=26, pady=5)
        tk.Label(marco, text=titulo, bg=C['panel'], fg=color, font=('Consolas', 10, 'bold'),
                 anchor='w').pack(fill=tk.X, padx=14, pady=(10, 2))
        tk.Label(marco, text=descripcion, bg=C['panel'], fg=C['txt'], font=('Consolas', 9),
                 wraplength=880, justify=tk.LEFT, anchor='w').pack(fill=tk.X, padx=14, pady=(0, 10))

    def _introduccion(self):
        self._titulo('🌍  ¿Qué es este software?')
        self._texto('🎓 Un simulador educativo de COVID-19 en Quito para Métodos Numéricos. '
                    'Los 6 métodos trabajan sobre la misma epidemia simulada, mes a mes 📅.')
        self._titulo('🧮  El Modelo SIR')
        self._texto('La población se divide en 🔵 Susceptibles → 🔴 Infectados → 🟢 Recuperados.')
        self._tarjeta('✏️  Ecuaciones',
                      'dS/dt = -β·S·I/N\ndI/dt =  β·S·I/N - γ·I\ndR/dt =  γ·I', C['nodo'])
        for linea in PARAMETROS:
            self._texto(linea)

    def _pasos(self):
        self._titulo('🗺️  ¿Cómo se usa?')
        for numero, (emoji, titulo, detalle) in enumerate(PASOS, start=1):
            self._tarjeta(f'{emoji}  Paso {numero}: {titulo}', detalle, C['acento'])

    def _resultados(self, descripciones, colores):
        self._titulo('🧪  Los 6 resultados')
        for clave, texto, _ in TEMAS:
            self._tarjeta(f'{EMOJIS_TEMA[clave]}  {texto}', descripciones[clave], colores[clave])

    def _fuente(self):
        self._titulo('🏛️  Fuente de los datos de Quito')
        self._texto('📌 Secretaría de Salud del Municipio del DMQ, semana epidemiológica 45 '
                    '(corte 13 de noviembre de 2021).')
        self._texto('👥 N ≈ 2 584 622 (población mayor de 5 años). 🤒 I0 = 330 '
                    '(casos nuevos SE44 = 204 + SE45 = 126).')
        self._texto(f'⚙️ β y γ se ajustaron al escenario controlado (R0 < 1). ⏳ Horizonte: {MESES} meses.')
        self._texto(f'📄 {FUENTE_PDF_NOMBRE}')
        enlace = tk.Label(self.interior, text=f'📎  {FUENTE_PDF_URL}', bg=C['bg'], fg=C['acento'],
                          font=('Consolas', 10, 'underline'), wraplength=900, justify=tk.LEFT,
                          anchor='w', cursor='hand2')
        enlace.pack(fill=tk.X, padx=26, pady=(2, 8))
        enlace.bind('<Button-1>', lambda e: webbrowser.open(FUENTE_PDF_URL))
