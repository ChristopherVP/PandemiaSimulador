import tkinter as tk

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
    VentanaPrincipal().mainloop()


if __name__ == '__main__':
    main()
