"""Versiones para celular de las fotos de cabecera del hotel y de la galería de la cabaña.

Uso: python3 herramientas/versiones_movil.py   (después: python3 build.py)
- Hotel: recorta lo que en celular queda fuera de la pantalla, con el mismo encuadre. Queda anotado en imagenes.json («movil»);
  si se cambia la foto con el editor, esa anotación se borra y la página usa la foto normal hasta volver a correr esto.
- Cabaña: copia de 700 px de cada foto de la galería, para las miniaturas. El visor sigue abriendo la grande.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from cabana_builder import GALERIA

HOTEL = RAIZ / 'public/assets/images/hotel'
CABANA = RAIZ / 'public/assets/images/cabana'
# espacio -> [(sufijo, proporción mínima que cubre la caja hasta 500 px de pantalla, alto máximo)]
CABECERAS = {
    'hero': [('-movil', .96, 941), ('-pagina-movil', 1.45, 760)],
    'habitacion-doble': [('-pagina-movil', 1.45, 760)],
    'espacios': [('-pagina-movil', 1.45, 760)],
    'restaurante': [('-pagina-movil', 1.45, 760)],
}


def main():
    ruta = RAIZ / 'imagenes.json'
    datos = json.loads(ruta.read_text(encoding='utf-8'))
    for nombre, versiones in CABECERAS.items():
        d = datos.get(nombre)
        if not d:
            continue
        original = Image.open(HOTEL / f'{nombre}{d["archivos"][-1][0]}.webp').convert('RGB')
        ancho, alto = original.size
        for sufijo, proporcion, alto_max in versiones:
            corte = min(ancho, round(alto * proporcion))
            x = round((ancho - corte) * d.get('x', 50) / 100)   # mismo punto de encuadre: la vista no se mueve
            foto = original.crop((x, 0, x + corte, alto))
            if alto > alto_max:
                foto = foto.resize((round(corte * alto_max / alto), alto_max), Image.LANCZOS)
            foto.save(HOTEL / f'{nombre}{sufijo}.webp', 'WEBP', quality=64, method=6)
            if sufijo == '-movil':   # la portada: en AVIF pesa la mitad con el mismo detalle
                avif = HOTEL / f'{nombre}{sufijo}.avif'
                with tempfile.NamedTemporaryFile(suffix='.png') as plana:
                    foto.crop((0, 0, foto.width // 2 * 2, foto.height // 2 * 2)).save(plana.name)
                    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', plana.name, '-frames:v', '1', '-c:v', 'libaom-av1', '-still-picture', '1',
                                    '-crf', '35', '-cpu-used', '3', '-pix_fmt', 'yuv420p', '-color_range', 'pc', '-colorspace', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=pc', str(avif)], check=True)
                print(avif.name, avif.stat().st_size // 1024, 'KB')
            print(nombre + sufijo, foto.size, (HOTEL / f'{nombre}{sufijo}.webp').stat().st_size // 1024, 'KB')
        d['movil'] = [sufijo for sufijo, *_ in versiones]
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for archivo, *_ in (f for columna in GALERIA for f in columna):
        foto = Image.open(CABANA / archivo).convert('RGB')
        foto.thumbnail((700, 10000), Image.LANCZOS)
        destino = CABANA / archivo.replace('.webp', '-700.webp')
        foto.save(destino, 'WEBP', quality=78, method=6)
        print(destino.name, foto.size, destino.stat().st_size // 1024, 'KB')


if __name__ == '__main__':
    main()
