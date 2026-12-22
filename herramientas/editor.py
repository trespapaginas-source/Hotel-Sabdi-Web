#!/usr/bin/env python3
"""Editor de fotos del sitio (solo en tu computador; nunca queda dentro de public/).

Uso:
  python3 herramientas/editor.py            abre el editor en http://localhost:8081
  python3 herramientas/editor.py --generar  vuelve a crear las fotos web de imagenes.json y reconstruye el sitio
"""
import io
import json
import re
import subprocess
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

from PIL import Image, ImageOps

RAIZ = Path(__file__).resolve().parent.parent
PUBLIC = RAIZ / 'public'
DESTINO = PUBLIC / 'assets' / 'images' / 'hotel'
EQUIPO = RAIZ / 'material visual hotel' / 'fotos-equipo'   # fotos elegidas desde el computador
GALERIAS = [RAIZ / 'material visual hotel', DESTINO]   # carpetas desde donde se puede usar una foto
CONFIG = RAIZ / 'imagenes.json'
EDITOR_JS = Path(__file__).with_name('editor.js')
CALIDAD = 82
FORMATOS = {'.jpg', '.jpeg', '.png', '.webp'}


def leer_config():
    return json.loads(CONFIG.read_text(encoding='utf-8')) if CONFIG.exists() else {}


def anchos_de(nombre):
    """Anchos objetivo de las versiones web de una foto, de la grande a la pequeña. La portada es a todo el ancho: pide más."""
    return (2000, 1200) if nombre == 'hero' else (1600, 800)


def guardar_foto(nombre, origen, x, y, ratio=None, borrar_ratio=False):
    """Crea las versiones web de la foto elegida y anota la elección (foto, encuadre y proporción) en imagenes.json."""
    with Image.open(origen) as fuente:
        im = ImageOps.exif_transpose(fuente).convert('RGB')
    DESTINO.mkdir(parents=True, exist_ok=True)
    grande, *pequenas = anchos_de(nombre)
    archivos, versiones = [], []
    for ancho in [*pequenas, grande]:   # la pequeña solo si la foto original es más ancha
        if ancho != grande and im.width <= ancho:
            continue
        w = min(ancho, im.width)
        h = max(1, round(im.height * w / im.width))
        version = im if w == im.width else im.resize((w, h), Image.LANCZOS)
        buf = io.BytesIO()
        version.save(buf, 'WEBP', quality=CALIDAD, method=6)
        versiones.append((DESTINO / f'{nombre}-{ancho}.webp', buf.getvalue()))
        archivos.append([f'-{ancho}', w])
    for viejo in DESTINO.glob(f'{nombre}-*.webp'):
        viejo.unlink()   # las versiones anteriores de este espacio se reemplazan
    for ruta, datos in versiones:
        ruta.write_bytes(datos)
    cfg = leer_config()
    dato = {'fuente': origen.relative_to(RAIZ).as_posix(), 'x': round(x, 1), 'y': round(y, 1), 'archivos': archivos}
    if ratio is not None:
        dato['ratio'] = round(ratio, 3)
    elif not borrar_ratio and 'ratio' in cfg.get(nombre, {}):
        dato['ratio'] = cfg[nombre]['ratio']
    cfg[nombre] = dato
    CONFIG.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def construir():
    r = subprocess.run([sys.executable, str(RAIZ / 'build.py')], cwd=RAIZ, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError('La foto se guardó, pero hubo un error al reconstruir el sitio:\n' + r.stderr.strip())


def ruta_de(id_):
    """Camino real de una foto de la galería a partir de su id (ruta relativa al proyecto)."""
    try:
        p = (RAIZ / unquote(id_)).resolve()
        p.relative_to(RAIZ)
    except (ValueError, OSError):
        return None
    if not p.is_file() or p.suffix.lower() not in FORMATOS or not any(p.is_relative_to(c) for c in GALERIAS):
        return None
    return p


def subir(nombre, datos):
    """Guarda una foto elegida desde el computador y devuelve su ficha (id, nombre y tamaño) para el editor."""
    nombre = Path(nombre).name.strip()
    if not nombre or Path(nombre).suffix.lower() not in FORMATOS:
        raise ValueError('Ese archivo no es una foto admitida (JPG, PNG o WebP).')
    try:
        with Image.open(io.BytesIO(datos)) as im:
            ancho, alto = im.size
    except OSError:
        raise ValueError('Ese archivo no se pudo abrir como foto.')
    EQUIPO.mkdir(parents=True, exist_ok=True)
    destino = EQUIPO / nombre
    tallo, extension = destino.stem, destino.suffix
    n = 1
    while destino.exists() and destino.read_bytes() != datos:   # mismo nombre pero otra foto: no se pisa
        n += 1
        destino = EQUIPO / f'{tallo}-{n}{extension}'
    destino.write_bytes(datos)
    return {'id': destino.relative_to(RAIZ).as_posix(), 'nombre': destino.name, 'w': ancho, 'h': alto}


class Editor(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(PUBLIC), **kwargs)

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def log_message(self, *args):
        pass

    def enviar(self, datos, tipo, codigo=200):
        self.send_response(codigo)
        self.send_header('Content-Type', tipo)
        self.send_header('Content-Length', str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def json(self, dato, codigo=200):
        self.enviar(json.dumps(dato, ensure_ascii=False).encode('utf-8'), 'application/json; charset=utf-8', codigo)

    def pagina(self, archivo, codigo=200):
        """Página del sitio con el editor incorporado al vuelo (el archivo en disco no cambia)."""
        html = archivo.read_bytes().replace(b'</body>', b'<script src="/__editor/editor.js"></script></body>')
        self.enviar(html, 'text/html; charset=utf-8', codigo)

    def do_GET(self):
        url = urlsplit(self.path)
        ruta, consulta = unquote(url.path), parse_qs(url.query)
        try:
            if ruta == '/__editor/editor.js':
                return self.enviar(EDITOR_JS.read_bytes(), 'text/javascript; charset=utf-8')
            if ruta == '/__editor/foto':
                p = ruta_de(consulta.get('id', [''])[0])
                if not p:
                    return self.json({'error': 'La foto no se encontró'}, 404)
                return self.enviar(p.read_bytes(), 'image/' + p.suffix.lstrip('.').replace('jpg', 'jpeg'))
            archivo = (PUBLIC / ruta.lstrip('/')).resolve()
            if archivo.is_dir():
                archivo = archivo / 'index.html'
            if not archivo.is_relative_to(PUBLIC):
                return self.json({'error': 'Prohibido'}, 403)
            if not archivo.exists():
                return self.pagina(PUBLIC / '404.html', 404)
            if archivo.suffix == '.html':
                return self.pagina(archivo)
            return super().do_GET()
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as e:   # el error le llega al panel en vez de cortar el editor
            self.json({'error': str(e)}, 500)

    def do_POST(self):
        url = urlsplit(self.path)
        cuerpo = self.rfile.read(int(self.headers.get('Content-Length', 0)))
        try:
            if url.path == '/__editor/subir':   # foto elegida desde el computador; el nombre viene en la consulta
                return self.json(subir(parse_qs(url.query).get('nombre', [''])[0], cuerpo))
            if url.path != '/__editor/guardar':
                return self.json({'error': 'Desconocido'}, 404)
            datos = json.loads(cuerpo or b'{}')
            nombre = datos.get('slot', '')
            if not re.fullmatch(r'[a-z0-9-]{1,40}', nombre):
                raise ValueError('Nombre de imagen no válido')
            origen = ruta_de(datos.get('fuente', ''))
            if not origen:
                raise ValueError('La foto elegida no se encontró')
            x = min(100, max(0, float(datos.get('x', 50))))
            y = min(100, max(0, float(datos.get('y', 50))))
            ratio = datos.get('ratio')
            guardar_foto(nombre, origen, x, y, None if ratio is None else min(3, max(0.3, float(ratio))), bool(datos.get('borrar_ratio')))
            construir()
            self.json({'ok': True})
        except Exception as e:
            self.json({'error': str(e)}, 400)


if __name__ == '__main__':
    if '--generar' in sys.argv:
        for nombre, dato in leer_config().items():
            guardar_foto(nombre, ruta_de(dato['fuente']), dato['x'], dato['y'], dato.get('ratio'))
        construir()
        print(f'Fotos web recreadas ({len(leer_config())}) y sitio reconstruido')
        sys.exit(0)
    puerto = int(sys.argv[1]) if len(sys.argv) > 1 else 8081
    print(f'Editor de fotos: http://localhost:{puerto}  (Ctrl+C para cerrar)', flush=True)
    ThreadingHTTPServer(('127.0.0.1', puerto), Editor).serve_forever()
