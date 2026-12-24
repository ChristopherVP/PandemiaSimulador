import tkinter as tk
from tkinter import ttk
from ui.estilo import C
from ui.formulas import formula_tk


def crear_slider(parent, etiqueta, minimo, maximo, valor_inicial, resolucion, comando, color=None, descripcion=None):
    color = color or C['acento']
    frame = tk.Frame(parent, bg=C['panel'])
    frame.pack(side=tk.LEFT, padx=12, pady=4)
    tk.Label(frame, text=etiqueta, bg=C['panel'], fg=C['txt2'], font=('Consolas', 8, 'bold')).pack(anchor='w')
    var = tk.DoubleVar(value=valor_inicial)
    esc = tk.Scale(frame, from_=minimo, to=maximo, resolution=resolucion, orient=tk.HORIZONTAL,
                   length=210, variable=var, bg=C['panel'], fg=C['txt'], troughcolor=C['border'],
                   highlightthickness=0, bd=0, font=('Consolas', 8), command=comando,
                   activebackground=color)
    esc.pack()
    if descripcion:
        tk.Label(frame, text=descripcion, bg=C['panel'], fg=C['txt2'], font=('Consolas', 7),
                 wraplength=210, justify=tk.LEFT, anchor='w').pack(fill=tk.X, pady=(2, 0))
    return var, esc


def _crear_tabla_formulas(parent, formulas, wraplength):
    """Cada fórmula como imagen matemática, con su uso al lado. formulas: (latex, uso)."""
    marco = tk.Frame(parent, bg=C['panel'])
    marco.pack(fill=tk.X, pady=(0, 10))
    marco.grid_columnconfigure(1, weight=1)
    tk.Label(marco, text='🧮 CON ESTE MÉTODO USAMOS ESTAS FÓRMULAS', bg=C['panel'], fg=C['txt2'],
             font=('Consolas', 9, 'bold'), anchor='w').grid(row=0, column=0, columnspan=2, sticky='w',
                                                           padx=12, pady=(8, 4))
    marco.imagenes = []                     # Tkinter pierde la imagen si no se guarda la referencia
    for fila, (latex, uso) in enumerate(formulas, start=1):
        imagen = formula_tk(latex, color=C['txt'])
        marco.imagenes.append(imagen)
        tk.Label(marco, image=imagen, bg=C['panel']).grid(row=fila, column=0, sticky='w', padx=12, pady=6)
        tk.Label(marco, text=f'→ {uso}', bg=C['panel'], fg=C['txt2'], font=('Consolas', 10),
                 wraplength=max(wraplength - 600, 260), justify=tk.LEFT).grid(row=fila, column=1,
                                                                              sticky='w', padx=(18, 12))


def crear_panel_teoria(parent, titulo, formulas, explicacion, wraplength=1250):
    contenedor = tk.Frame(parent, bg=C['fondo_f'], highlightbackground=C['acento'], highlightthickness=1)

    cabecera = tk.Frame(contenedor, bg=C['fondo_f'])
    cabecera.pack(fill=tk.X)

    tk.Label(cabecera, text=f'📖  {titulo}', bg=C['fondo_f'], fg=C['acento'],
             font=('Consolas', 10, 'bold'), anchor='w').pack(side=tk.LEFT, padx=12, pady=8)

    cuerpo = tk.Frame(contenedor, bg=C['fondo_f'])
    cuerpo.pack(fill=tk.X, padx=16, pady=(0, 12))

    _crear_tabla_formulas(cuerpo, formulas, wraplength)

    tk.Label(cuerpo, text=explicacion, bg=C['fondo_f'], fg=C['txt'], font=('Consolas', 9),
             wraplength=wraplength, justify=tk.LEFT, anchor='w').pack(fill=tk.X)

    def alternar():
        if cuerpo.winfo_ismapped():
            cuerpo.pack_forget()
            btn_toggle.config(text='▼  Mostrar teoría y fórmulas')
        else:
            cuerpo.pack(fill=tk.X, padx=16, pady=(0, 12))
            btn_toggle.config(text='▲  Ocultar teoría y fórmulas')

    btn_toggle = tk.Button(cabecera, text='▲  Ocultar teoría y fórmulas', bg=C['fondo_f'], fg=C['txt2'],
                           font=('Consolas', 8), relief=tk.FLAT, bd=0, cursor='hand2', command=alternar)
    btn_toggle.pack(side=tk.RIGHT, padx=12)

    return contenedor


def crear_area_scrollable(contenedor):
    """Devuelve un Frame con barra de desplazamiento vertical."""
    lienzo = tk.Canvas(contenedor, bg=C['bg'], highlightthickness=0)
    barra = ttk.Scrollbar(contenedor, orient='vertical', command=lienzo.yview,
                          style='Pandemia.Vertical.TScrollbar')
    interior = tk.Frame(lienzo, bg=C['bg'])
    interior.bind('<Configure>', lambda e: lienzo.configure(scrollregion=lienzo.bbox('all')))
    ventana_id = lienzo.create_window((0, 0), window=interior, anchor='nw')
    lienzo.bind('<Configure>', lambda e: lienzo.itemconfig(ventana_id, width=e.width))
    lienzo.configure(yscrollcommand=barra.set)
    lienzo.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    barra.pack(side=tk.RIGHT, fill=tk.Y)
    _activar_rueda(lienzo)
    return interior


def _activar_rueda(lienzo):
    def desplazar(evento):
        sube = evento.num == 4 or evento.delta > 0
        lienzo.yview_scroll(-3 if sube else 3, 'units')

    eventos = ('<MouseWheel>', '<Button-4>', '<Button-5>')      # Windows/macOS y Linux
    lienzo.bind('<Enter>', lambda e: [lienzo.bind_all(nombre, desplazar) for nombre in eventos])
    lienzo.bind('<Leave>', lambda e: [lienzo.unbind_all(nombre) for nombre in eventos])
    lienzo.configure(yscrollincrement=20)
