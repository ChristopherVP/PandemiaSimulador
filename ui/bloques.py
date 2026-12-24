"""Muestra las gráficas una debajo de otra, cada una seguida de su análisis."""
import tkinter as tk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure

from ui.estilo import C

ALTO_PULGADAS = 4.4


class BarraHerramientas(NavigationToolbar2Tk):
    toolitems = [t for t in NavigationToolbar2Tk.toolitems if t[0] not in ('Save', 'Subplots')]


class BloqueGrafica(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=C['bg'])
        self.figura = Figure(figsize=(11, ALTO_PULGADAS), dpi=100, facecolor=C['bg'])
        self.canvas = FigureCanvasTkAgg(self.figura, master=self)
        widget = self.canvas.get_tk_widget()
        widget.config(height=int(ALTO_PULGADAS * 100), bg=C['bg'], highlightthickness=0)
        widget.pack(side=tk.TOP, fill=tk.X)
        self.barra = BarraHerramientas(self.canvas, self, pack_toolbar=False)
        self.barra.config(bg=C['panel'])
        self.barra.pack(side=tk.TOP, fill=tk.X)
        self.analisis = tk.Frame(self, bg=C['fondo_f'])
        self.analisis.pack(side=tk.TOP, fill=tk.X, pady=(4, 20))
        self.analisis.bind('<Configure>', self._ajustar_texto)

    def mostrar(self, modulo, item):
        numero = int(item['n'])
        self.figura.clear()
        modulo.dibujar_grafica_en(self.figura, numero)
        if numero > 1:                      # la etiqueta general de R0 solo va en la primera
            for texto in list(self.figura.texts):
                texto.remove()
        self.barra.update()
        self.canvas.draw_idle()
        self._escribir(item)

    def _escribir(self, item):
        for hijo in self.analisis.winfo_children():
            hijo.destroy()
        secciones = (
            (f"🔎 ANÁLISIS DE LA GRÁFICA {item['n']} — {item['titulo'].upper()}", None),
            ('📊 LO QUE MUESTRAN TUS DATOS', item['texto']),
            ('✅ CONCLUSIÓN', item['conclusion']),
        )
        for titulo, cuerpo in secciones:
            tk.Label(self.analisis, text=titulo, bg=C['fondo_f'], fg=C['acento'],
                     font=('Consolas', 10, 'bold'), anchor='w').pack(fill=tk.X, padx=14, pady=(8, 0))
            if cuerpo:
                tk.Label(self.analisis, text=cuerpo, bg=C['fondo_f'], fg=C['txt'], font=('Consolas', 10),
                         anchor='w', justify=tk.LEFT, wraplength=1000).pack(fill=tk.X, padx=14)
        tk.Frame(self.analisis, bg=C['fondo_f'], height=10).pack()

    def _ajustar_texto(self, evento):
        for etiqueta in self.analisis.winfo_children():
            if isinstance(etiqueta, tk.Label):
                etiqueta.config(wraplength=max(400, evento.width - 40))


class ListaGraficas(tk.Frame):
    def __init__(self, parent, modulo):
        super().__init__(parent, bg=C['bg'])
        self.modulo = modulo
        self.bloques = []

    def actualizar(self):
        """Requiere que el módulo ya se haya calculado con `dibujar()`."""
        items = self.modulo.analisis()
        while len(self.bloques) < len(items):
            bloque = BloqueGrafica(self)
            bloque.pack(side=tk.TOP, fill=tk.X, padx=12, pady=(8, 0))
            self.bloques.append(bloque)
        for bloque, item in zip(self.bloques, items):
            bloque.mostrar(self.modulo, item)

    def redibujar(self):
        for bloque in self.bloques:
            bloque.canvas.draw_idle()
