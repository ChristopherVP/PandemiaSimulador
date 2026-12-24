import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from ui.estilo import C, TEMA_OSCURO, aplicar_tema_matplotlib
from ui.componentes import crear_slider, crear_area_scrollable
from ui import reporte
from core.estado_global import EstadoGlobal, N_MIN, N_MAX
from core.preferencias import guardar_tema
from ventanas.registro import TEMAS
from ventanas.guia import GuiaUso
from ventanas.vista_previa import VistaPrevia
from ventanas.ventana_historial import VentanaHistorial
from core.base_datos import BaseDatos
from ui.exportar_excel import exportar_excel
from ventanas.ventana_sir import VentanaSIR
from ventanas.ventana_error import VentanaError
from ventanas.ventana_spline import VentanaSpline
from ventanas.ventana_derivacion import VentanaDerivacion
from ventanas.ventana_simpson import VentanaSimpson
from ventanas.ventana_nr import VentanaNewtonRaphson

CLASES_TEMA = {
    'sir': VentanaSIR,
    'error': VentanaError,
    'spline': VentanaSpline,
    'derivacion': VentanaDerivacion,
    'simpson': VentanaSimpson,
    'nr': VentanaNewtonRaphson,
}

CLAVES_COLOR = {'sir': 'I', 'error': 'I_eu', 'spline': 'spline',
                'derivacion': 'deriv', 'simpson': 'simps', 'nr': 'S'}


def colores_tema():
    """Se calcula al pedirlo porque los colores cambian con el tema claro u oscuro."""
    return {clave: C[nombre] for clave, nombre in CLAVES_COLOR.items()}

DESCRIPCIONES_TEMA = {clave: cls.DESCRIPCION for clave, cls in CLASES_TEMA.items()}


class VentanaPrincipal(tk.Tk):
    def __init__(self):
        super().__init__()
        self.estado = EstadoGlobal()
        self.base_datos = BaseDatos()
        self.ventana_historial = None
        self.title('🦠 PandemiaSimulador — COVID-19 en el DMQ')
        self.geometry('1300x900')
        self.minsize(1080, 700)
        self._construir_interfaz()
        self.contenedor.pack(fill=tk.BOTH, expand=True)

    def _construir_interfaz(self):
        """Crea todo el contenido dentro de un único Frame, para poder reemplazarlo al cambiar de tema."""
        self.panel_actual = None
        self.clave_actual = None
        self.simulacion_aplicada = False
        self.botones_metodo = {}
        self.sliders_maestros = {}

        self.configure(bg=C['bg'])
        self._configurar_estilo_ttk()
        self.contenedor = tk.Frame(self, bg=C['bg'])
        self._construir_cabecera()

        self.notebook = ttk.Notebook(self.contenedor, style='Pandemia.TNotebook')
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=16, pady=(4, 16))

        self.tab_guia = tk.Frame(self.notebook, bg=C['bg'])
        self.tab_simulacion = tk.Frame(self.notebook, bg=C['bg'])
        self.notebook.add(self.tab_guia, text='  📘  Guía de Uso  ')
        self.notebook.add(self.tab_simulacion, text='  🎛  Panel de Simulación  ')

        GuiaUso(self.tab_guia, DESCRIPCIONES_TEMA, colores_tema(),
                on_ir_a_simulacion=lambda: self.notebook.select(self.tab_simulacion))
        self._construir_simulacion(self.tab_simulacion)

        self.actualizar_todo()
        self.notebook.bind('<<NotebookTabChanged>>', lambda e: self.after_idle(self.vista_previa.refrescar))

    def cambiar_tema(self):
        """Redibuja la interfaz en la misma ventana, conservando lo que el usuario tenía abierto."""
        nuevo = 'claro' if self._tema_es_oscuro() else 'oscuro'
        try:
            guardar_tema(nuevo)
        except OSError as error:
            messagebox.showwarning('Tema', f'El tema cambiará, pero no se pudo recordar:\n{error}')

        pestana = self.notebook.index('current')
        desplazamiento = self.lienzo_simulacion.yview()[0]
        clave = self.clave_actual
        aplicada = self.simulacion_aplicada
        controles = [s.get() for s in self._sliders(self.panel_actual)] if self.panel_actual else []
        historial_abierto = self.ventana_historial is not None and self.ventana_historial.winfo_exists()

        self.config(cursor='watch')
        self.update_idletasks()
        if historial_abierto:
            self.ventana_historial.destroy()
        if self.panel_actual is not None:
            self.panel_actual.cerrar()
        anterior = self.contenedor

        aplicar_tema_matplotlib(nuevo)
        self._construir_interfaz()          # el contenido anterior sigue visible mientras tanto
        if aplicada:
            self._mostrar_resultados()
        if clave:
            self.abrir_tema(clave)
            for slider, valor in zip(self._sliders(self.panel_actual), controles):
                slider.set(valor)

        anterior.destroy()
        self.contenedor.pack(fill=tk.BOTH, expand=True)
        self.notebook.select(pestana)
        self.update_idletasks()
        self.lienzo_simulacion.yview_moveto(desplazamiento)
        self.config(cursor='')
        if historial_abierto:
            self.abrir_historial()

    @classmethod
    def _sliders(cls, widget):
        """Todos los deslizadores que hay dentro de un widget, en orden de creación."""
        for hijo in widget.winfo_children():
            if isinstance(hijo, tk.Scale):
                yield hijo
            yield from cls._sliders(hijo)

    @staticmethod
    def _tema_es_oscuro():
        return C['bg'] == TEMA_OSCURO['bg']

    def _configurar_estilo_ttk(self):
        estilo = ttk.Style(self)
        estilo.theme_use('clam')
        estilo.configure('Pandemia.TNotebook', background=C['bg'], borderwidth=0)
        estilo.configure('Pandemia.TNotebook.Tab', background=C['panel'], foreground=C['txt2'],
                          font=('Consolas', 10, 'bold'), padding=(16, 10), borderwidth=0)
        estilo.map('Pandemia.TNotebook.Tab',
                   background=[('selected', C['acento'])],
                   foreground=[('selected', C['sobre_color'])])
        estilo.configure('Pandemia.Vertical.TScrollbar', background=C['panel'], troughcolor=C['bg'],
                          bordercolor=C['bg'], arrowcolor=C['txt2'])

    def _construir_cabecera(self):
        texto = '☀️  Tema claro' if self._tema_es_oscuro() else '🌙  Tema oscuro'
        tk.Button(self.contenedor, text=texto, bg=C['fondo_f'], fg=C['txt'], font=('Consolas', 9, 'bold'),
                  relief=tk.FLAT, bd=0, padx=12, pady=6, cursor='hand2',
                  command=self.cambiar_tema).pack(anchor='e', padx=16, pady=(8, 0))
        tk.Label(self.contenedor, text='🦠 PANDEMIA SIMULADOR — COVID-19 EN EL DISTRITO METROPOLITANO DE QUITO',
                 bg=C['bg'], fg=C['txt'], font=('Consolas', 16, 'bold')).pack(pady=(0, 2))
        tk.Label(self.contenedor, text='Modelo SIR + Métodos Numéricos, calibrado con datos reales del DMQ (análisis mensual)',
                 bg=C['bg'], fg=C['txt2'], font=('Consolas', 10)).pack(pady=(0, 6))

    def _construir_simulacion(self, contenedor):
        interior = crear_area_scrollable(contenedor)
        self.lienzo_simulacion = interior.master
        self._construir_controles_maestros(interior)
        self._construir_botones_accion(interior)
        self._construir_vista_previa(interior)
        self._construir_estado(interior)
        self._construir_selector_metodos(interior)
        self.frame_resultado = tk.Frame(interior, bg=C['bg'])
        self.frame_resultado.pack(fill=tk.BOTH, expand=True, padx=4, pady=(0, 20))

    def _construir_controles_maestros(self, contenedor):
        marco = tk.LabelFrame(contenedor, text=' 1. Elige los parámetros del COVID-19 (Quito, DMQ) ',
                              bg=C['panel'], fg=C['acento'], font=('Consolas', 9, 'bold'),
                              labelanchor='n', bd=1)
        marco.pack(fill=tk.X, padx=4, pady=(12, 6))

        fila1 = tk.Frame(marco, bg=C['panel']); fila1.pack(pady=6)
        fila2 = tk.Frame(marco, bg=C['panel']); fila2.pack(pady=6)

        def cambiar(attr):
            def cb(v):
                setattr(self.estado, attr, float(v) if attr in ('beta', 'gamma') else int(float(v)))
            return cb

        var_b, esc_b = crear_slider(fila1, 'β  contagio', 0.01, 1.0, self.estado.beta, 0.005, cambiar('beta'), C['I'],
                     descripcion='Qué tan fácil se transmite el COVID-19 persona a persona (tasa de contagio)')
        var_g, esc_g = crear_slider(fila1, 'γ  recuperación', 0.01, 0.50, self.estado.gamma, 0.01, cambiar('gamma'), C['R'],
                     descripcion='Qué tan rápido se recupera una persona contagiada (1/γ = duración de la enfermedad)')
        var_i, esc_i = crear_slider(fila2, 'I0 infectados iniciales', 1, 2000, self.estado.I0, 1, cambiar('I0'), C['S'],
                     descripcion='Casos activos de COVID-19: casos nuevos confirmados SE44+SE45 en Quito (204+126=330)')
        var_n, esc_n = crear_slider(fila2, 'N  población total', N_MIN, N_MAX, self.estado.N, 500, cambiar('N'), C['txt2'],
                     descripcion='Población del DMQ; es casi una constante, solo varía ±10 000 hab.')

        self.sliders_maestros = {'beta': var_b, 'gamma': var_g, 'I0': var_i, 'N': var_n}

    def _construir_botones_accion(self, contenedor):
        marco = tk.Frame(contenedor, bg=C['bg'])
        marco.pack(fill=tk.X, padx=4, pady=(4, 14))
        tk.Button(marco, text='▶  2. Aplicar Simulación', bg=C['acento'], fg=C['sobre_color'],
                  font=('Consolas', 11, 'bold'), relief=tk.FLAT, bd=0, padx=22, pady=12,
                  cursor='hand2', command=self.aplicar_simulacion).pack(side=tk.LEFT, padx=(0, 10))
        tk.Button(marco, text='🔄  Reiniciar', bg=C['mal'], fg='#FFFFFF',
                  activebackground=C['mal'], activeforeground='#FFFFFF',
                  font=('Consolas', 11, 'bold'), relief=tk.FLAT, bd=0, padx=22, pady=12,
                  cursor='hand2', command=self.reiniciar_todo).pack(side=tk.LEFT, padx=(0, 10))
        self.btn_reporte_completo = tk.Button(
            marco, text='💾  Guardar reporte completo en PDF', bg=C['border'], fg=C['txt2'],
            font=('Consolas', 11, 'bold'), relief=tk.FLAT, bd=0, padx=22, pady=12,
            cursor='hand2', state=tk.DISABLED, command=self.guardar_reporte_completo)
        self.btn_reporte_completo.pack(side=tk.LEFT, padx=(0, 10))
        tk.Button(marco, text='📊  Historial y estadísticas', bg=C['fondo_f'], fg=C['txt'],
                  font=('Consolas', 11, 'bold'), relief=tk.FLAT, bd=0, padx=22, pady=12,
                  cursor='hand2', command=self.abrir_historial).pack(side=tk.LEFT, padx=(0, 10))
        tk.Button(marco, text='📗  Generar Excel', bg=C['R'], fg=C['sobre_color'],
                  font=('Consolas', 11, 'bold'), relief=tk.FLAT, bd=0, padx=22, pady=12,
                  cursor='hand2', command=self.generar_excel).pack(side=tk.LEFT)

    def _construir_vista_previa(self, contenedor):
        marco = tk.LabelFrame(contenedor, text=' Vista previa rápida — resumen y análisis de la simulación ',
                              bg=C['panel'], fg=C['acento'], font=('Consolas', 9, 'bold'), labelanchor='n', bd=1)
        marco.pack(fill=tk.X, padx=4, pady=6)
        self.vista_previa = VistaPrevia(marco, self.estado)

    def _construir_estado(self, contenedor):
        tk.Frame(contenedor, bg=C['bg'], height=8).pack()

    def _construir_selector_metodos(self, contenedor):
        self.frame_selector = tk.LabelFrame(contenedor, text=' 3. Elige qué resultado quieres ver ',
                                            bg=C['panel'], fg=C['acento'], font=('Consolas', 9, 'bold'),
                                            labelanchor='n', bd=1)
        cuadricula = tk.Frame(self.frame_selector, bg=C['panel'])
        cuadricula.pack(fill=tk.X, expand=True, padx=14, pady=14)
        for i, (clave, texto, titulo) in enumerate(TEMAS):
            fila, col = divmod(i, 3)
            b = tk.Button(cuadricula, text=f'{texto}\n{titulo.split("—")[0].strip()}',
                          wraplength=300, justify=tk.CENTER,
                          bg=C['fondo_f'], fg=C['txt'], activebackground=colores_tema()[clave],
                          activeforeground=C['sobre_color'], font=('Consolas', 9, 'bold'), relief=tk.FLAT, bd=0,
                          padx=10, pady=16, cursor='hand2', command=lambda c=clave: self.abrir_tema(c))
            b.grid(row=fila, column=col, padx=8, pady=8, sticky='nsew')
            self.botones_metodo[clave] = b
        for c in range(3):
            cuadricula.grid_columnconfigure(c, weight=1, uniform='sel')

    def abrir_historial(self):
        if self.ventana_historial is not None and self.ventana_historial.winfo_exists():
            self.ventana_historial.refrescar()
            self.ventana_historial.lift()
            return
        self.ventana_historial = VentanaHistorial(self, self.base_datos, on_cargar=self.cargar_parametros)

    def generar_excel(self):
        if not self.base_datos.total():
            messagebox.showinfo('Generar Excel', 'Todavía no hay simulaciones guardadas.\n'
                                'Pulsa primero «Aplicar Simulación».')
            return
        ruta = filedialog.asksaveasfilename(
            defaultextension='.xlsx', filetypes=[('Libro de Excel', '*.xlsx')],
            initialfile='PandemiaSimulador_historial.xlsx')
        if not ruta:
            return
        try:
            exportar_excel(self.base_datos, ruta)
            messagebox.showinfo('Generar Excel', f'Excel guardado en:\n{ruta}')
        except PermissionError:
            messagebox.showerror('Generar Excel', 'No se pudo guardar: cierra el archivo si lo tienes abierto en Excel.')
        except Exception as e:
            messagebox.showerror('Generar Excel', f'No se pudo generar el Excel:\n{e}')

    def cargar_parametros(self, fila):
        self.estado.beta, self.estado.gamma = fila['beta'], fila['gamma']
        self.estado.N, self.estado.I0 = fila['n'], fila['i0']
        self.sliders_maestros['beta'].set(fila['beta'])
        self.sliders_maestros['gamma'].set(fila['gamma'])
        self.sliders_maestros['N'].set(fila['n'])
        self.sliders_maestros['I0'].set(fila['i0'])
        self.notebook.select(self.tab_simulacion)
        self.aplicar_simulacion()

    def aplicar_simulacion(self):
        self.actualizar_todo()
        try:
            self.base_datos.guardar_simulacion(self.estado)
            if self.ventana_historial is not None and self.ventana_historial.winfo_exists():
                self.ventana_historial.refrescar()
        except Exception as e:
            messagebox.showwarning('Historial', f'La simulación se calculó, pero no se pudo guardar en la base de datos:\n{e}')
        self._mostrar_resultados()
        self.vista_previa.refrescar()

    def _mostrar_resultados(self):
        if not self.simulacion_aplicada:
            self.frame_selector.pack(fill=tk.X, padx=4, pady=6, before=self.frame_resultado)
            self.simulacion_aplicada = True
        self.btn_reporte_completo.config(state=tk.NORMAL, bg=C['acento'], fg=C['sobre_color'])

    def reiniciar_todo(self):
        if self.panel_actual is not None:
            self.panel_actual.cerrar()

        self.estado.restablecer()
        self.sliders_maestros['beta'].set(self.estado.beta)
        self.sliders_maestros['gamma'].set(self.estado.gamma)
        self.sliders_maestros['I0'].set(self.estado.I0)
        self.sliders_maestros['N'].set(self.estado.N)

        if self.simulacion_aplicada:
            self.frame_selector.pack_forget()
            self.simulacion_aplicada = False
        self.btn_reporte_completo.config(state=tk.DISABLED, bg=C['border'], fg=C['txt2'])

        self.actualizar_todo()

    def abrir_tema(self, clave):
        if self.panel_actual is not None:
            self.panel_actual.cerrar()

        cls = CLASES_TEMA[clave]
        self.panel_actual = cls(self.frame_resultado, self.estado, self._panel_cerrado)
        self.panel_actual.pack(fill=tk.BOTH, expand=True)
        self.clave_actual = clave

        for c, b in self.botones_metodo.items():
            b.config(bg=(colores_tema()[c] if c == clave else C['fondo_f']),
                     fg=(C['sobre_color'] if c == clave else C['txt']))

    def _panel_cerrado(self):
        self.panel_actual = None
        self.clave_actual = None
        for c, b in self.botones_metodo.items():
            b.config(bg=C['fondo_f'], fg=C['txt'])

    def cerrar_panel_actual(self):
        if self.panel_actual is not None:
            self.panel_actual.cerrar()

    def guardar_reporte_completo(self):
        ruta = filedialog.asksaveasfilename(
            defaultextension='.pdf', filetypes=[('Documento PDF', '*.pdf')],
            initialfile='PandemiaSimulador_Quito_reporte_completo.pdf')
        if not ruta:
            return

        ventana_oculta = tk.Toplevel(self)
        ventana_oculta.withdraw()
        ventana_oculta.geometry('1300x760')
        paneles = []
        self.config(cursor='watch')
        self.update_idletasks()
        try:
            modulos = [('previa', self.vista_previa)]
            for clave, _, _ in TEMAS:
                panel = CLASES_TEMA[clave](ventana_oculta, self.estado, lambda: None)
                panel.pack(fill=tk.BOTH, expand=True)
                if self.panel_actual is not None and clave == self.clave_actual:
                    panel.controles.update(self.panel_actual.controles)
                    panel.actualizar()      # que el análisis use los mismos controles que la gráfica
                paneles.append(panel)
                modulos.append((clave, panel))
            ventana_oculta.update_idletasks()
            reporte.guardar_completo(ruta, modulos, self.estado)
            messagebox.showinfo('Reporte guardado', f'El reporte completo se guardó en:\n{ruta}')
        except Exception as e:
            messagebox.showerror('No se pudo guardar el reporte',
                                 f'Ocurrió un problema generando el PDF completo:\n{e}')
        finally:
            for panel in paneles:
                panel.estado.desuscribir(panel.actualizar)
            ventana_oculta.destroy()
            self.config(cursor='')

    def actualizar_todo(self):
        self.vista_previa.actualizar()
        self.estado.notificar()
