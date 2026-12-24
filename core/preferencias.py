"""Guarda la preferencia de tema (claro u oscuro) en un archivo JSON local."""
import json
import logging
from pathlib import Path

TEMAS_VALIDOS = ('oscuro', 'claro')
TEMA_DEFECTO = 'oscuro'
RUTA_DEFECTO = Path(__file__).resolve().parent.parent / 'preferencias.json'


def cargar_tema(ruta: Path = RUTA_DEFECTO) -> str:
    """Devuelve el tema guardado; si no existe o está dañado, el tema por defecto."""
    try:
        datos = json.loads(ruta.read_text(encoding='utf-8'))
    except FileNotFoundError:
        return TEMA_DEFECTO
    except (OSError, ValueError) as error:
        logging.warning('No se pudo leer %s: %s', ruta, error)
        return TEMA_DEFECTO
    tema = datos.get('tema') if isinstance(datos, dict) else None
    return tema if tema in TEMAS_VALIDOS else TEMA_DEFECTO


def guardar_tema(tema: str, ruta: Path = RUTA_DEFECTO) -> None:
    if tema not in TEMAS_VALIDOS:
        raise ValueError(f'Tema desconocido: {tema!r}')
    ruta.write_text(json.dumps({'tema': tema}), encoding='utf-8')
