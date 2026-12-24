import tkinter as tk

from core.estado_global import EstadoGlobal
from core.preferencias import cargar_tema
from ui.estilo import aplicar_tema_matplotlib
from ui.splash import Splash
from ventanas.ventana_principal import VentanaPrincipal


def mostrar_splash() -> None:
    raiz = tk.Tk()
    raiz.withdraw()
    Splash(raiz, al_terminar=raiz.destroy)
    raiz.mainloop()


def main() -> None:
    aplicar_tema_matplotlib(cargar_tema())
    mostrar_splash()

    estado, simulacion_aplicada = EstadoGlobal(), False
    while True:
        app = VentanaPrincipal(estado, simulacion_aplicada)
        app.mainloop()
        if app.tema_nuevo is None:
            break
        # Cambio de tema: la ventana se reconstruye conservando los parámetros.
        aplicar_tema_matplotlib(app.tema_nuevo)
        estado, simulacion_aplicada = estado.copiar(), app.simulacion_aplicada


if __name__ == '__main__':
    main()
