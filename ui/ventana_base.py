import tkinter as tk
from tkinter import filedialog, messagebox
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from ui.estilo import C, tema_claro
from ui.componentes import crear_panel_teoria
from ui.bloques import ListaGraficas
from ui.formulas import FORMULAS
from ui import reporte


# [izquierda, abajo, ancho, alto] en fracciones de la figura
AREA_GRAFICA = [0.09, 0.13, 0.82, 0.76]


def agrupar_ejes(ejes):
    """Agrupa los ejes que comparten posición (un eje y su gemelo), en orden de creación."""
    grupos = {}
    for eje in ejes:
        posicion = tuple(round(v, 4) for v in eje.get_position().bounds)
        grupos.setdefault(posicion, []).append(eje)
    return list(grupos.values())


class ModuloReporte:
    """Comportamiento comun de todo resultado que se puede dibujar en pantalla y exportar a PDF.
    Las subclases definen teoria(), crear_ejes(), dibujar() y analisis()."""
    ICONO = ''
    TITULO = 'Tema'
    CLAVE = ''
    DESCRIPCION = ''
    SUBTITULO = ''

    datos_resumen = ()

    def teoria(self):
        raise NotImplementedError

    def crear_ejes(self):
        raise NotImplementedError

    def dibujar(self):
        raise NotImplementedError

    def analisis(self):
        """Lista de dicts: {'n': '1', 'titulo': ..., 'texto': ..., 'conclusion': ...}"""
        return []

    def formulas_latex(self):
        return FORMULAS.get(self.CLAVE, ())

    def dibujar_grafica_en(self, figura, numero):
        """Dibuja solo la gráfica `numero` (desde 1) ocupando toda la figura, sin tocar la de pantalla."""
        fig_ant, ejes_ant = self.fig, self.ejes
        resumen_ant, datos_ant = dict(getattr(self, '_resumen', {})), self.datos_resumen
        try:
            self.fig = figura
            self.ejes = self.crear_ejes()
            grupos = agrupar_ejes(figura.axes)
            if not 1 <= numero <= len(grupos):
                raise ValueError(f'{self.TITULO} no tiene la gráfica {numero}')
            elegidos = grupos[numero - 1]
            for eje in elegidos:
                eje.set_position(AREA_GRAFICA)
            self.dibujar()
            for eje in list(figura.axes):
                if eje not in elegidos:
                    figura.delaxes(eje)
        finally:
            self.fig, self.ejes = fig_ant, ejes_ant
            self._resumen, self.datos_resumen = resumen_ant, datos_ant
        return figura


class PanelTema(tk.Frame, ModuloReporte):
    def __init__(self, parent, estado, on_volver):
        super().__init__(parent, bg=C['bg'], highlightbackground=C['border'], highlightthickness=1)
        self.estado = estado
        self.on_volver = on_volver
        self.controles = {}
        self._resumen = {}

        self._construir_barra_superior()
        self._construir_panel_teoria()

        # Figura fuera de pantalla: calcula los resultados que luego usan las gráficas y el análisis.
        self.fig = Figure(figsize=(12, 6.9), dpi=100, facecolor=C['bg'])
        FigureCanvasAgg(self.fig)

        self.frame_controles = tk.Frame(self, bg=C['panel'])
        self.frame_controles.pack(side=tk.TOP, fill=tk.X)
        self.lista_graficas = ListaGraficas(self, self)
        self.lista_graficas.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self.ejes = self.crear_ejes()
        self.construir_controles()
        estado.suscribir(self.actualizar)
        self.actualizar()

    def _construir_barra_superior(self):
        barra = tk.Frame(self, bg=C['fondo_f'])
        barra.pack(side=tk.TOP, fill=tk.X)
        fila = tk.Frame(barra, bg=C['fondo_f'])
        fila.pack(fill=tk.X, padx=12, pady=10)
        tk.Label(fila, text=f'{self.ICONO}  {self.TITULO}', bg=C['fondo_f'], fg=C['txt'],
                 font=('Consolas', 13, 'bold')).pack(side=tk.LEFT)
        tk.Button(fila, text=f'💾  Guardar reporte de {self.TITULO}', bg=C['acento'], fg=C['sobre_color'],
                  activebackground=C['S'], activeforeground=C['sobre_color'],
                  font=('Consolas', 10, 'bold'), relief=tk.FLAT, bd=0, padx=16, pady=8,
                  cursor='hand2', command=self.guardar_reporte).pack(side=tk.RIGHT)
        tk.Frame(barra, bg=C['border'], height=2).pack(fill=tk.X)

    def _construir_panel_teoria(self):
        titulo, _, explicacion = self.teoria()
        panel = crear_panel_teoria(self, titulo, self.formulas_latex(), explicacion, wraplength=950)
        panel.pack(side=tk.TOP, fill=tk.X, padx=12, pady=10)

    def cerrar(self):
        self.estado.desuscribir(self.actualizar)
        self.on_volver()
        self.destroy()

    def construir_controles(self):
        pass

    def actualizar(self, *_):
        self.fig.clear()
        self.ejes = self.crear_ejes()
        self.dibujar()
        self.lista_graficas.actualizar()

    def guardar_reporte(self):
        nombre_defecto = self.TITULO.replace(' ', '_').replace('/', '-')
        ruta = filedialog.asksaveasfilename(
            defaultextension='.pdf', filetypes=[('Documento PDF', '*.pdf')],
            initialfile=f'{nombre_defecto}.pdf')
        if not ruta:
            return
        try:
            reporte.guardar_modulo(ruta, self, self.estado)
        except Exception as e:
            messagebox.showerror('No se pudo guardar el reporte',
                                 f'Ocurrió un problema generando el PDF:\n{e}')
