import hashlib
import json
from pathlib import Path
from html import escape
from urllib.parse import quote

import politicas

ROOT = Path(__file__).parent
PUBLIC = ROOT / 'public'
ICONOS = PUBLIC / 'assets' / 'icons'

# Fotos del inicio elegidas con el editor local (herramientas/editor.py). Lo que aún no se ha elegido usa su foto de referencia.
IMAGENES = json.loads((ROOT / 'imagenes.json').read_text(encoding='utf-8')) if (ROOT / 'imagenes.json').exists() else {}


def version(ruta):
    """Dirección de un archivo del sitio seguida de su versión (huella del contenido).
    Los navegadores guardan /assets durante un año (ver public/_headers): si el archivo cambia, cambia la dirección y lo vuelven a pedir."""
    archivo = PUBLIC / ruta.lstrip('/')
    return f"{ruta}?v={hashlib.md5(archivo.read_bytes()).hexdigest()[:8]}" if archivo.is_file() else ruta


def fuentes(nombre):
    """Versiones web de una foto guardada, de la pequeña a la grande: (ruta con extensión y versión, ancho real)."""
    base = f'/assets/images/hotel/{nombre}'
    return [(version(base + sufijo + '.webp'), ancho) for sufijo, ancho in IMAGENES[nombre]['archivos']]


def origen_de(nombre, respaldo):
    """Espacio del que sale la foto: el propio si tiene foto elegida y, si no, el de respaldo (la misma foto del mismo tema en la portada)."""
    return nombre if nombre in IMAGENES else (respaldo if respaldo in IMAGENES else '')


def caja(nombre, titulo, *, fijo=False, css='', respaldo='', encuadre=None, **atributos):
    """Atributos de una foto editable: identifican el espacio para el editor y aplican proporción y encuadre.
    Sin foto propia se usa la del espacio `respaldo`; ese espacio no se marca, porque la foto se cambia donde es suya."""
    origen = origen_de(nombre, respaldo)
    d = IMAGENES.get(origen, {})
    marcado = nombre in IMAGENES or not respaldo
    if not fijo and 'ratio' in d:
        css = f'aspect-ratio:{d["ratio"]:.3g};height:auto;min-height:0;' + css
    attrs = f' data-slot="{nombre}" data-slot-titulo="{titulo}"' if marcado else ''
    if fijo and attrs:
        attrs += ' data-slot-fijo'
    if d and attrs:
        x, y = encuadre or (d.get('x', 50), d.get('y', 50))
        attrs += f' data-slot-fuente="{d["fuente"]}" data-slot-pos="{x:g},{y:g}"'
    for k, v in atributos.items():
        attrs += f' {k.replace("_", "-")}' if v is True else f' {k.replace("_", "-")}="{v}"'
    return attrs + (f' style="{css}"' if css else '')


def movil(nombre, sufijo):
    """Versión para celular de una foto de cabecera (herramientas/versiones_movil.py), o vacío si no se ha hecho."""
    return version(f'/assets/images/hotel/{nombre}{sufijo}.webp') if sufijo in IMAGENES.get(nombre, {}).get('movil', []) else ''


def fondo(nombre, titulo, referencia='', *, fijo=False, parallax=False, ampliada=False, respaldo='', encuadre=None, **atributos):
    """Caja con foto de fondo editable. `referencia` es la foto genérica que se muestra hasta que se elige una real."""
    origen = origen_de(nombre, respaldo)
    d = IMAGENES.get(origen, {})
    if not d:
        return caja(nombre, titulo, fijo=fijo, css=f"background-image:url('{referencia}')" if referencia else '', **atributos)
    versiones = fuentes(origen)
    x, y = encuadre or (d.get('x', 50), d.get('y', 50))
    css = f"background-image:url('{versiones[-1][0]}')"
    if len(versiones) > 1:
        css += f";background-image:image-set(url('{versiones[0][0]}') 1x,url('{versiones[-1][0]}') 2x)"
    css += f";background-position:{x:g}% calc({y:g}% + var(--parallax-y,0px))" if parallax else f";background-position:{x:g}% {y:g}%"
    atributos['data_fondo'] = versiones[0][0] if len(versiones) > 1 else True   # movimiento.js la pide al acercarse, no al abrir la página
    if ampliada:
        atributos['data_lightbox'] = versiones[-1][0]
    return caja(nombre, titulo, fijo=fijo, css=css, respaldo=respaldo, encuadre=encuadre, **atributos)


def foto(nombre, referencia, alt, sizes, respaldo='', encuadre=None, principal=False):
    """<img> editable, con el encuadre elegido y dos tamaños. Sin foto propia usa la del espacio `respaldo`."""
    origen = origen_de(nombre, respaldo)
    d = IMAGENES.get(origen, {})
    if not d:
        return f'<img src="{referencia}" alt="{alt}">'
    v = fuentes(origen)
    x, y = encuadre or (d.get('x', 50), d.get('y', 50))
    etiqueta = f'src="{v[-1][0]}"'
    if len(v) > 1:
        etiqueta += f' srcset="{v[0][0]} {v[0][1]}w, {v[-1][0]} {v[-1][1]}w" sizes="{sizes}"'
    etiqueta += ' fetchpriority="high"' if principal else ' loading="lazy" decoding="async"'
    imagen = f'<img {etiqueta} alt="{alt}" style="object-position:{x:g}% {y:g}%">'
    if principal and movil(origen, '-movil'):
        avif = version(f'/assets/images/hotel/{origen}-movil.avif')
        return f'<picture><source media="(max-width:500px)" type="image/avif" srcset="{avif}"><source media="(max-width:500px)" srcset="{movil(origen, "-movil")}">{imagen}</picture>'
    return imagen


def icono(nombre, clase='icono'):
    """Icono de línea (juego Lucide) incorporado en la página; el color lo pone el CSS con currentColor.
    Siempre es decorativo: el sentido lo da el texto o la etiqueta del elemento que lo acompaña."""
    svg = (ICONOS / f'{nombre}.svg').read_text(encoding='utf-8')   # el aviso de licencia queda en el archivo fuente
    return svg[svg.index('<svg'):].strip().replace('<svg ', f'<svg class="{clase}" aria-hidden="true" focusable="false" ', 1)


FLECHA = icono('arrow-up-right', 'icono flecha')   # acompaña a los enlaces que se abren aparte (otra pestaña o ventana)


DATOS = [  # franja bajo la portada: icono, el servicio y un detalle corto
    ('tree-palm', 'Cerca de la playa', '4 min a pie'),
    ('bed-double', 'Habitaciones', '20 privadas'),
    ('waves', 'Dos piscinas', 'Adultos y niños'),
    ('clock', 'Recepción', '24 horas'),
    ('car', 'Parqueadero', 'Privado y gratis'),
    ('snowflake', 'Aire acondicionado', 'En cada habitación'),
]


HABITACIONES = [  # nombre, clave de reserva, huéspedes, cantidad, para quién, precio normal, precio de diciembre y enero, enlace
    ('Doble', 'doble', 2, 2, 'Para parejas o viajes de dos.', '$180.000', '$250.000', 'https://engine.lobbypms.com/hotel-zabdi/room/53775'),
    ('Triple', 'triple', 3, 3, 'Para una pareja con un hijo o tres amigos.', '$250.000', '$300.000', 'https://engine.lobbypms.com/room/53776'),
    ('Cuádruple', 'cuadruple', 4, 13, 'Para familias de cuatro.', '$320.000', '$450.000', 'https://engine.lobbypms.com/room/53777'),
    ('Quíntuple', 'quintuple', 5, 2, 'Para familias grandes o grupos de cinco.', '$350.000', '$550.000', 'https://engine.lobbypms.com/room/53778'),
]


def whatsapp(texto, mensaje, clase='button-outline'):
    return f'<a class="{clase}" href="https://wa.me/573014267885?text={quote(mensaje)}" target="_blank" rel="noopener">{icono("message-circle", "icono icono-wa")}{texto}</a>'


def buscador():
    """Llegada y salida. Abre el motor de reservas con las fechas ya puestas y también funciona sin JavaScript."""
    return f'''<form class="date-search" data-date-search action="https://engine.lobbypms.com/hotel-zabdi" method="get" target="_blank"><input type="hidden" name="lang" value="es"><label>Llegada<input type="date" name="start-date" required></label><label>Salida<input type="date" name="end-date" required></label><button class="button-primary" type="submit">Ver habitaciones libres</button></form>'''


def cierre(titulo='¿Cuándo vienes a Coveñas?', texto='Elige las fechas y mira las habitaciones libres con su precio.'):
    """Final común de las páginas interiores: fechas o WhatsApp, para no dejar a nadie en el pie de página."""
    return f'''<section class="booking-band"><div class="wrap booking-band-grid"><div><h2>{titulo}</h2><p>{texto}</p></div><div>{buscador()}{whatsapp('Prefiero preguntar por WhatsApp', 'Hola, quisiera información del Hotel Zabdi en Coveñas.', 'band-link')}</div></div></section>'''


def franja(datos, clase='fact'):
    return ''.join(f'<div class="{clase}">{icono(i)}<strong>{t}</strong><span>{d}</span></div>' for i, t, d in datos)


from cabana_builder import PORTADA_INICIO as CABANA_PORTADA, adelantar  # paso suave entre el hotel y la cabaña


NAV = [
    ('Habitaciones', '/habitaciones/'),
    ('El hotel', '/hotel/'),
    ('Restaurante', '/restaurante/'),
    ('Recorrido 360', '/recorrido-360/'),
    ('Ubicación', '/ubicacion/'),
]


def header(active=''):
    links = ''.join(f'<a href="{url}" data-nav-path="{url}">{label}</a>' for label, url in NAV)
    mobile = ''.join(f'<a href="{url}">{label}</a>' for label, url in NAV)
    return f'''<a class="skip-link" href="#contenido">Saltar al contenido</a><div class="site-chrome"><header class="site-header">
      <a class="brand-wrap" href="/" aria-label="Hotel Zabdi, inicio"><img class="brand-logo" src="{version('/assets/logo/zabdi-blanco.webp')}" width="640" height="211" alt="Zabdi"></a>
      <nav class="site-navlinks" aria-label="Navegación principal">{links}</nav>
      <div class="header-right"><div class="property-switcher" aria-label="Cambiar de establecimiento"><a href="/" class="current">Hotel</a><span aria-hidden="true">/</span><a href="/cabana/" data-sede {CABANA_PORTADA}>Cabaña</a></div><a class="header-action" data-booking="general" href="https://engine.lobbypms.com/hotel-zabdi" target="_blank" rel="noopener">Reservar</a><button class="menu-toggle" data-menu-toggle aria-label="Abrir menú" aria-expanded="false" aria-controls="mobileNav"><span class="menu-icon menu-icon-open">{icono('menu')}</span><span class="menu-icon menu-icon-close">{icono('x')}</span></button></div>
    </header><nav class="mobile-nav" id="mobileNav" aria-label="Navegación móvil">{mobile}<a class="mobile-book" data-booking="general" href="https://engine.lobbypms.com/hotel-zabdi" target="_blank" rel="noopener">Reservar una habitación {FLECHA}</a>{whatsapp('Escribir por WhatsApp', 'Hola, quisiera información del Hotel Zabdi en Coveñas.', 'mobile-wa')}<a href="/como-reservar/">¿Cómo reservo?</a><a href="/cabana/" data-sede>Cabaña en Santa Verónica</a></nav></div>'''


def footer():
    return f'''<footer class="footer"><div class="footer-grid"><div><img class="footer-logo" src="{version('/assets/logo/zabdi-blanco.webp')}" width="640" height="211" alt="Zabdi"><p>Hotel familiar en Coveñas, Sucre.</p></div><div><h2>Explora</h2><div class="footer-list"><a href="/habitaciones/">Habitaciones</a><a href="/hotel/">El hotel</a><a href="/restaurante/">Restaurante</a><a href="/recorrido-360/">Recorrido 360</a><a href="/ubicacion/">Ubicación y experiencias</a><a href="/como-reservar/">Cómo reservar</a><a href="/cabana/" data-sede>Cabaña en Santa Verónica</a></div></div><div><h2>Encuéntranos</h2><p>Calle 10 #9-227<br>Coveñas, Santiago de Tolú, Sucre, Colombia</p><p><a href="https://wa.me/573014267885" target="_blank" rel="noopener">+57 301 426 7885</a></p></div></div><p class="footer-empresa">{politicas.linea_empresa(politicas.RNT_HOTEL)}</p><div class="footer-bottom"><span>© Hotel Zabdi, Coveñas</span><span class="footer-legal"><a href="/politica-de-reservas/">Reservas y cancelaciones</a><a href="/politica-de-privacidad/">Privacidad</a><a href="/politica-de-cookies/">Cookies</a><a href="https://www.sic.gov.co" target="_blank" rel="noopener">Protección al consumidor (SIC)</a></span></div></footer>
    <button class="floating-contact" data-contact data-message="Hola, quisiera información del Hotel Zabdi en Coveñas." aria-label="Escribir al hotel por WhatsApp">{icono("message-circle", "icono icono-wa")}<span>WhatsApp</span></button>
    '''


def adelantar_cabecera(content):
    """Pide la foto de cabecera de las páginas interiores junto con el CSS: como es un fondo, el navegador la descubriría tarde."""
    import re
    web, celular = (re.search(rf"--page-image{x}:url\('([^']+)'\)", content) for x in ('', '-movil'))
    if not web:
        return ''
    enlace = '<link rel="preload" as="image" href="{}" media="({}-width:{}px)" fetchpriority="high">'
    return enlace.format(web[1], 'min', 501) + enlace.format((celular or web)[1], 'max', 500)


def shell(title, description, path, content, *, robots='index,follow', schema=''):
    canonical = 'https://hotelzabdi.com' + path
    return f'''<!doctype html><html lang="es"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title><meta name="description" content="{escape(description)}"><meta name="robots" content="{robots}">
<link rel="canonical" href="{canonical}"><meta property="og:type" content="website"><meta property="og:site_name" content="Hotel Zabdi"><meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(description)}"><meta property="og:url" content="{canonical}"><meta property="og:image" content="https://hotelzabdi.com{version('/assets/images/compartir-hotel.jpg')}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:locale" content="es_CO"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#30241b"><link rel="icon" href="{version('/favicon.ico')}" sizes="32x32"><link rel="icon" href="{version('/favicon.svg')}" type="image/svg+xml"><link rel="apple-touch-icon" href="{version('/apple-touch-icon.png')}">{adelantar_cabecera(content)}<link rel="stylesheet" href="{version('/assets/css/site.css')}"><script src="{version('/assets/js/movimiento.js')}"></script>{adelantar('/cabana/')}
{schema}
</head><body><div class="site">{header()}{content}{footer()}</div>
<script src="{version('/assets/js/site-config.js')}"></script><script src="{version('/assets/js/site.js')}"></script></body></html>'''


def ref(id_, w):
    """Foto genérica de referencia (Unsplash): se muestra solo mientras un espacio no tiene foto propia del hotel."""
    return f'https://images.unsplash.com/{id_}?auto=format&fit=crop&w={w}&q=86'


def ampliada(nombre, referencia, respaldo=''):
    """Dirección de la versión grande de una foto, para abrirla en el visor."""
    origen = origen_de(nombre, respaldo)
    return fuentes(origen)[-1][0] if origen else referencia


def portada(nombre, referencia, respaldo=''):
    """Fondo de la cabecera de una página interior: la foto elegida para ese tema, con su encuadre."""
    origen = origen_de(nombre, respaldo)
    d = IMAGENES.get(origen, {})
    if not d:
        return f"--page-image:url('{referencia}')"
    celular = f"--page-image-movil:url('{movil(origen, '-pagina-movil')}');" if movil(origen, '-pagina-movil') else ''
    return f"--page-image:url('{fuentes(origen)[-1][0]}');{celular}--page-pos:{d.get('x', 50):g}% {d.get('y', 50):g}%"


def tiene_foto(nombre, respaldo=''):
    """Si el espacio ya muestra una foto del hotel (elegida con el editor) o todavía una genérica de referencia."""
    return bool(origen_de(nombre, respaldo))


def hero(title, subtitle, fondo, extra=''):
    return f'''<section class="page-hero" style="{fondo}"><div class="page-hero-inner"><h1>{title}</h1><p>{subtitle}</p>{extra}</div></section>'''


def home():

    def habitacion(nombre, titulo, id_):
        return fondo(nombre, titulo, ref(id_, 1200), ampliada=True, data_lightbox=ref(id_, 1500))

    imgs = {
        'hero': caja('hero', 'Portada', fijo=True),
        'intro-principal': fondo('intro-principal', 'Presentación · foto grande', ref('photo-1571896349842-33c89424de2d', 1600)),
        'intro-detalle': fondo('intro-detalle', 'Presentación · foto pequeña', ref('photo-1576013551627-0cc20b96c2a7', 1000)),
        'habitacion-doble': habitacion('habitacion-doble', 'Habitación doble', 'photo-1611892440504-42a792e24d32'),
        'habitacion-triple': habitacion('habitacion-triple', 'Habitación triple', 'photo-1590490360182-c33d57733427'),
        'habitacion-cuadruple': habitacion('habitacion-cuadruple', 'Habitación cuádruple', 'photo-1618221195710-dd6b41faaea6'),
        'habitacion-quintuple': habitacion('habitacion-quintuple', 'Habitación quíntuple', 'photo-1566665797739-1674de7a421a'),
        'espacios': fondo('espacios', 'Piscina y jardín', ref('photo-1571896349842-33c89424de2d', 1700)),
        'tour-1': caja('tour-1', 'Experiencia · Islas de San Bernardo'),
        'tour-2': caja('tour-2', 'Experiencia · Ciénaga La Caimanera'),
        'tour-3': caja('tour-3', 'Experiencia · Isla Palma'),
        'restaurante': fondo('restaurante', 'Restaurante', ref('photo-1414235077428-338989a2e8c0', 1500)),
    }
    fotos = {
        'hero': foto('hero', ref('photo-1566073771259-6a8506099945', 2200), 'Hotel Zabdi', '100vw', principal=True),
        1: foto('tour-1', ref('photo-1500375592092-40eb2168fd21', 1500), 'Paisaje de mar y costa, imagen ilustrativa de las islas del Caribe', '(max-width:900px) 100vw, 33vw'),
        2: foto('tour-2', ref('photo-1473448912268-2022ce9509d8', 1500), 'Vegetación de manglar, imagen ilustrativa de la Ciénaga La Caimanera', '(max-width:900px) 100vw, 33vw'),
        3: foto('tour-3', ref('photo-1506953823976-52e1fdc0149a', 1500), 'Isla tropical, imagen ilustrativa de Isla Palma', '(max-width:900px) 100vw, 33vw'),
    }
    tarjetas = ''.join(f'''<article class="room-card"><div class="room-image"{imgs['habitacion-' + clave]}></div><div class="room-content"><h3>{nombre}</h3><p>{para}</p><p class="room-price">Desde <strong>{normal}</strong> la noche</p><div class="room-bottom"><span>Hasta {cupo} huéspedes</span><a data-booking="{clave}" href="{url}" target="_blank" rel="noopener" aria-label="Reservar habitación {nombre.lower()}">Reservar {FLECHA}</a></div></div></article>''' for nombre, clave, cupo, _, para, normal, _, url in HABITACIONES)
    content = f'''<main id="contenido">
    <section class="hero"><div class="hero-media"{imgs['hero']}>{fotos['hero']}</div><div class="hero-shade"></div><div class="hero-copy"><h1>La playa a cuatro minutos a pie y dos piscinas para cuando regreses</h1><p class="hero-sub">Hotel familiar en Coveñas con habitaciones para dos a cinco personas, restaurante y parqueadero privado gratis.</p>{buscador()}<a class="hero-link" href="/habitaciones/">Ver habitaciones y precios</a></div></section>
    <div class="facts">{franja(DATOS)}</div>

    <section class="intro-section" id="hotel"><div class="intro-grid"><div class="intro-copy"><h2>Jardín, terraza y parque infantil para venir en familia</h2><p>El jardín tiene mesas con sombrilla al lado de la piscina, y el parque infantil queda a la vista. Adentro también están el restaurante y el parqueadero, gratis para huéspedes.</p><a class="text-link" href="/hotel/">Conoce el hotel</a></div><div class="intro-visual"><div class="intro-photo-main"{imgs['intro-principal']}></div><div class="intro-photo-small"{imgs['intro-detalle']}></div></div></div></section>

    <section class="rooms-section" id="habitaciones"><div class="section-heading-row"><div class="section-heading"><h2>Dos, tres, cuatro o cinco en la misma habitación</h2><p>Todas tienen aire acondicionado, televisión y baño privado.</p></div><div class="room-controls"><button class="round-control" data-scroll-target="roomTrack" data-direction="prev" aria-label="Habitaciones anteriores">{icono('arrow-left', 'icono control-icono')}</button><button class="round-control" data-scroll-target="roomTrack" data-direction="next" aria-label="Más habitaciones">{icono('arrow-right', 'icono control-icono')}</button></div></div><div class="room-track" id="roomTrack">
      {tarjetas}
    </div><a class="text-link" href="/habitaciones/">Comparar las habitaciones</a></section>

    <section class="feature-section"><div class="feature-grid"><div class="feature-photo"{imgs['espacios']}></div><div class="feature-copy"><h2>Los niños tienen su propia piscina</h2><p>Hay una piscina para adultos y otra para niños, las dos dentro del hotel. Al lado están el jardín, la terraza y el parque infantil.</p><a class="text-link" href="/hotel/">Ver los espacios del hotel</a></div></div></section>

    <section class="section" id="tours"><div class="wrap"><div class="section-heading"><h2>Dedica un día a las islas o al manglar</h2><p>Los paseos los hacen operadores de la zona. Escríbenos y te orientamos.</p></div><div class="hotel-tours-grid">
      <article class="hotel-tour-card"{imgs['tour-1']}>{fotos[1]}<div class="hotel-tour-copy"><h3>Islas de San Bernardo</h3><p>Una salida por mar a las playas de islas como Múcura y Tintipán.</p><button data-contact data-message="Hola, quisiera información del paseo a Islas de San Bernardo.">Preguntar por este paseo</button></div></article>
      <article class="hotel-tour-card"{imgs['tour-2']}>{fotos[2]}<div class="hotel-tour-copy"><h3>Ciénaga La Caimanera</h3><p>Un paseo entre canales de manglar, casi siempre en canoa y con guía local.</p><button data-contact data-message="Hola, quisiera información del paseo a Ciénaga La Caimanera.">Preguntar por este paseo</button></div></article>
      <article class="hotel-tour-card"{imgs['tour-3']}>{fotos[3]}<div class="hotel-tour-copy"><h3>Isla Palma</h3><p>Un día de playa en una isla del Golfo de Morrosquillo.</p><button data-contact data-message="Hola, quisiera información del paseo a Isla Palma.">Preguntar por este paseo</button></div></article>
    </div></div></section>

    <section class="restaurant-section" id="restaurante"><div class="restaurant-grid"><div class="restaurant-copy"><h2>Desayuno desde&nbsp;$12.000 y&nbsp;almuerzo desde&nbsp;$20.000</h2><p>El restaurante queda dentro del hotel. Las comidas se pagan aparte de la habitación.</p><a class="text-link" href="/restaurante/">Conocer el restaurante</a></div><div class="restaurant-photo"{imgs['restaurante']}></div></div></section>

    <section class="tour-section" id="recorrido"><div class="tour-grid"><div class="tour-copy"><h2>Recorre el hotel antes de reservar</h2><p>Gira la vista con el dedo o el mouse y pasa de un espacio a otro.</p><a class="button-outline" href="/recorrido-360/">Abrir el recorrido</a></div><div class="tour-embed"><iframe title="Recorrido virtual del Hotel Zabdi" data-tour360 data-src="https://pano.cool/p/01M93XXMK9Z2B1G31ZYBEJ8ZP9?embed&fullscreen=true" loading="lazy" allow="fullscreen; gyroscope; accelerometer" allowfullscreen></iframe></div></div></section>

    <section class="closing-section"><h2>Mira qué habitaciones hay libres en tus fechas</h2><p>Elige las fechas y reserva en línea.</p>{buscador()}{whatsapp('Prefiero preguntar por WhatsApp', 'Hola, quisiera información del Hotel Zabdi en Coveñas.', 'text-link')}</section>
    </main>'''
    schema = '''<script type="application/ld+json">{"@context":"https://schema.org","@type":"Hotel","name":"Hotel Zabdi","url":"https://hotelzabdi.com/","legalName":"Hotel y Turismo del Caribe S.A.S.","telephone":"+573014267885","email":"hytcaribe@gmail.com","address":{"@type":"PostalAddress","streetAddress":"Calle 10 #9-227","addressLocality":"Coveñas","addressRegion":"Sucre","addressCountry":"CO"},"identifier":"135515","numberOfRooms":20,"amenityFeature":[{"@type":"LocationFeatureSpecification","name":"Piscinas para adultos y niños","value":true},{"@type":"LocationFeatureSpecification","name":"Recepción 24 horas","value":true},{"@type":"LocationFeatureSpecification","name":"Parqueadero gratuito","value":true}]}</script>'''
    return shell('Hotel Zabdi en Coveñas | Habitaciones, piscina y restaurante', 'Hotel familiar en Coveñas, a 4 minutos a pie de Playa Primera Ensenada. Conoce sus habitaciones, piscinas, restaurante y experiencias en el Golfo de Morrosquillo.', '/', content, schema=schema)


def rooms_page():
    cards = ''
    # La foto de cada habitación es la elegida en la portada para esa misma habitación.
    room_images = {
        'doble': 'photo-1611892440504-42a792e24d32',
        'triple': 'photo-1590490360182-c33d57733427',
        'cuadruple': 'photo-1618221195710-dd6b41faaea6',
        'quintuple': 'photo-1566665797739-1674de7a421a',
    }
    for nombre, clave, cupo, cantidad, para, normal, navidad, url in HABITACIONES:
        espacio, id_ = f'habitacion-{clave}', room_images[clave]
        alt = f'Habitación {nombre} del Hotel Zabdi' if tiene_foto(espacio) else f'Habitación {nombre} del Hotel Zabdi, fotografía ilustrativa'
        cards += f'''<article class="room-detail"><div class="room-foto"{caja(espacio, f'Habitación {nombre}', fijo=True, data_lightbox=ampliada(espacio, ref(id_, 1700)))}>{foto(espacio, ref(id_, 1300), alt, '(max-width:900px) 100vw, 50vw')}</div><div class="room-detail-copy"><div><h2>{nombre}</h2><p>{para} Hasta {cupo} huéspedes.</p></div><dl class="room-rates"><div><dt>Precio por noche</dt><dd>{normal}</dd></div><div data-holiday-column><dt>Diciembre y enero</dt><dd>{navidad}</dd></div></dl><a class="button-primary" data-booking="{clave}" href="{url}" target="_blank" rel="noopener">Reservar {nombre.lower()} {FLECHA}</a></div></article>'''
    content = hero('Habitaciones para dos, tres, cuatro o cinco personas', 'Todas con aire acondicionado, televisión y baño privado.', portada('habitacion-doble', ref('photo-1611892440504-42a792e24d32', 2000))) + f'''<main id="contenido"><section class="section"><div class="wrap"><div class="section-heading"><h2>Elige según cuántos viajan</h2><p>El precio es por habitación y por noche, no por persona. El total con impuestos aparece al reservar.</p></div><div class="room-detail-grid">{cards}</div></div></section>
    <div class="facts">{franja([('snowflake', 'Aire acondicionado', 'En las 20 habitaciones'), ('tv', 'Televisión', 'En las 20 habitaciones'), ('bath', 'Baño privado', 'En las 20 habitaciones'), ('wifi', 'Wifi', 'Para huéspedes'), ('car', 'Parqueadero', 'Privado y gratis'), ('clock', 'Recepción', '24 horas')])}</div>
    {cierre('Mira cuáles están libres en tus fechas', 'Elige la llegada y la salida. Ves cada habitación con su precio.')}</main>'''
    return shell('Habitaciones | Hotel Zabdi Coveñas', 'Conoce las cuatro categorías de habitaciones del Hotel Zabdi: doble, triple, cuádruple y quíntuple. Consulta tarifas y reserva en línea.', '/habitaciones/', content)


def hotel_page():
    # Paneles de espacios: cada uno toma la foto del portada de su tema. Jardín y parque infantil no tienen una propia
    # todavía y usan la foto más cercana, hasta que se elija una para ellos.
    def panel(espacio, titulo, respaldo, id_, encuadre=None):
        real = tiene_foto(espacio, respaldo)
        alt = titulo if real else titulo + ', fotografía ilustrativa'
        return f'''<button class="hotel-space"{caja(espacio, titulo, fijo=True, respaldo=respaldo, encuadre=encuadre, data_lightbox=ampliada(espacio, ref(id_, 1700), respaldo))}>{foto(espacio, ref(id_, 1200), alt, '(max-width:560px) 100vw, 50vw', respaldo=respaldo, encuadre=encuadre)}<span>{titulo}</span></button>'''
    paneles = (panel('espacios', 'Piscinas para adultos y niños', '', 'photo-1571896349842-33c89424de2d')
             + panel('jardin-terraza', 'Jardín y terraza', 'intro-principal', 'photo-1576013551627-0cc20b96c2a7')
             + panel('parque-infantil', 'Parque infantil', 'hero', 'photo-1596464716127-f2a82984de30', encuadre=(18, 50))
             + panel('restaurante', 'Restaurante', '', 'photo-1517248135467-4c7edcad34c4'))
    content = hero('Piscina, jardín y parque infantil en el mismo hotel', 'Un hotel familiar en Coveñas, a cuatro minutos a pie de la playa.', portada('hero', ref('photo-1571896349842-33c89424de2d', 2000))) + f'''<main id="contenido"><section class="section"><div class="wrap"><div class="editorial-grid"><div class="copy-column"><h2>Sales caminando y en cuatro minutos estás en la playa</h2><p>La Playa Primera Ensenada queda a unos 500 metros. Puedes ir en la mañana, volver a almorzar y pasar la tarde en la piscina.</p><p>El hotel tiene 20 habitaciones, una piscina para adultos y otra para niños.</p><a class="text-link" href="/recorrido-360/">Recorrer el hotel en 360°</a></div><div class="intro-visual"><div class="intro-photo-main"{fondo('intro-principal', 'Presentación · foto grande', ref('photo-1571896349842-33c89424de2d', 1500))}></div><div class="intro-photo-small"{fondo('intro-detalle', 'Presentación · foto pequeña', ref('photo-1576013551627-0cc20b96c2a7', 1100))}></div></div></div></div></section>
    <section class="section paper"><div class="wrap"><div class="section-heading"><h2>Los espacios del hotel</h2></div><div class="hotel-space-grid">{paneles}</div></div></section>
    <div class="facts">{franja([('waves', 'Dos piscinas', 'Adultos y niños'), ('tree-palm', 'Parque infantil', 'Junto al jardín'), ('utensils', 'Restaurante', 'Desayuno y almuerzo'), ('car', 'Parqueadero', 'Privado y gratis'), ('clock', 'Recepción', '24 horas'), ('wifi', 'Wifi', 'Para huéspedes')])}</div>
    {cierre()}</main>'''
    return shell('El hotel | Instalaciones del Hotel Zabdi en Coveñas', 'Conoce las piscinas, parque infantil, jardín, terraza, restaurante y demás espacios del Hotel Zabdi en Coveñas.', '/hotel/', content)


def restaurant_page():
    content = hero('Desayuna y almuerza sin salir del hotel', 'El restaurante queda dentro del Hotel Zabdi, en Coveñas.', portada('restaurante', ref('photo-1414235077428-338989a2e8c0', 2000))) + f'''<main id="contenido"><section class="section"><div class="wrap"><div class="restaurant-grid"><div class="restaurant-copy"><h2>Un comedor con mesas para toda la familia</h2><p>Servimos desayuno y almuerzo. Se pagan aparte de la habitación, solo los días que quieras.</p><div class="restaurant-price-list"><div><span>Desayuno desde</span><strong>$12.000</strong><small>Por persona</small></div><div><span>Almuerzo desde</span><strong>$20.000</strong><small>Por persona</small></div></div>{whatsapp('Escribir por WhatsApp', 'Hola, quisiera información del restaurante del Hotel Zabdi.', 'text-link')}</div><div class="restaurant-photo"{fondo('restaurante', 'Restaurante', ref('photo-1517248135467-4c7edcad34c4', 1500))}></div></div></div></section>
    {cierre()}</main>'''
    return shell('Restaurante | Hotel Zabdi Coveñas', 'Restaurante del Hotel Zabdi en Coveñas: desayuno desde $12.000 y almuerzo desde $20.000 por persona.', '/restaurante/', content)


def tour_page():
    content = hero('Recorre el hotel antes de reservar', 'Entra a los espacios del Hotel Zabdi en 360° desde tu celular o computador.', portada('espacios', ref('photo-1571896349842-33c89424de2d', 2000))) + f'''<main id="contenido"><section class="section"><div class="wrap"><div class="tour-page-grid"><div class="tour-page-copy"><h2>Cómo moverte por el recorrido</h2><ul class="tour-instructions"><li><strong>Gira la vista.</strong><span>Arrastra con el mouse o desliza con el dedo.</span></li><li><strong>Acércate.</strong><span>Usa los controles de zoom para ver los detalles.</span></li><li><strong>Cambia de espacio.</strong><span>Escoge otra escena en el menú del visor.</span></li></ul><a class="text-link" data-tour360-link href="https://pano.cool/p/01M93XXMK9Z2B1G31ZYBEJ8ZP9?fullscreen=true" target="_blank" rel="noopener">Abrir recorrido en pantalla completa {FLECHA}</a></div><div class="tour-frame"><iframe title="Tour 360 del Hotel Zabdi" data-tour360 data-src="https://pano.cool/p/01M93XXMK9Z2B1G31ZYBEJ8ZP9?embed&fullscreen=true" loading="lazy" allow="fullscreen; gyroscope; accelerometer" allowfullscreen></iframe></div></div></div></section>{cierre()}</main>'''
    return shell('Recorrido 360 | Hotel Zabdi Coveñas', 'Explora el Hotel Zabdi en Coveñas con su recorrido virtual interactivo de 360 grados.', '/recorrido-360/', content)


def location_page():
    # Cada experiencia usa la foto elegida para ella en la portada.
    tours = [
        ('tour-1', 'Islas de San Bernardo', 'photo-1500375592092-40eb2168fd21', 'Mar Caribe', 'Una salida por mar que puede parar en Múcura y Tintipán. El recorrido depende del operador y del clima.'),
        ('tour-2', 'Ciénaga La Caimanera', 'photo-1473448912268-2022ce9509d8', 'Manglar', 'Un paseo entre canales de manglar, casi siempre en canoa y con guía local.'),
        ('tour-3', 'Isla Palma', 'photo-1506953823976-52e1fdc0149a', 'Isla tropical', 'Un día de playa en una isla del Golfo de Morrosquillo.'),
    ]
    cards = '<div class="tour-list">' + ''.join(f'''<article><div class="tour-foto"{caja(espacio, f'Experiencia · {nombre}', fijo=True)}>{foto(espacio, ref(id_, 1400), nombre if tiene_foto(espacio) else f'{alt}, imagen ilustrativa', '(max-width:560px) 100vw, 33vw')}</div><div class="tour-list-copy"><h2>{nombre}</h2><p>{texto}</p><button class="text-link" data-contact data-message="Hola, quisiera información del paseo a {nombre}.">Preguntar por este paseo</button></div></article>''' for espacio, nombre, id_, alt, texto in tours) + '</div>'
    content = hero('Coveñas, sus islas y sus manglares', 'Dónde queda el Hotel Zabdi y qué paseos puedes hacer con operadores locales.', portada('tour-1', ref('photo-1500375592092-40eb2168fd21', 2000))) + f'''<main id="contenido"><section class="section"><div class="wrap"><div class="editorial-grid"><div class="copy-column"><h2>A 500 metros de la Playa Primera Ensenada</h2><p>Calle 10 #9-227, Coveñas, Santiago de Tolú, Sucre.</p><dl class="distances"><div><dt>Playa Primera Ensenada</dt><dd>500 m, unos 4 minutos a pie</dd></div><div><dt>Centro de Coveñas</dt><dd>3,6 km</dd></div><div><dt>Aeropuerto</dt><dd>13 km</dd></div></dl><a class="text-link" href="https://www.google.com/maps/search/?api=1&query=Hotel%20Zabdi%2C%20Cove%C3%B1as%2C%20Sucre&query_place_id=0x8e5909006383fd17%3A0x7bed75d988fe60c8" target="_blank" rel="noopener">Abrir en Google Maps {FLECHA}</a></div><div><iframe class="map-frame" title="Mapa de ubicación del Hotel Zabdi" loading="lazy" data-src="https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d4750.958409124108!2d-75.65311292497597!3d9.415337790662358!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x8e5909006383fd17%3A0x7bed75d988fe60c8!2sHotel%20Zabdi!5e1!3m2!1ses!2sco!4v1797975577158!5m2!1ses!2sco" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div></div></div></section>
    <section class="section paper"><div class="wrap"><div class="section-heading"><h2>Dedica un día a las islas o al manglar</h2><p>Tres salidas que puedes hacer desde Coveñas con operadores de la zona.</p></div>{cards}<p class="tour-disclaimer">Los paseos los prestan operadores independientes, no el hotel. Antes de pagar, confirma con ellos el precio, la hora y el punto de salida, qué incluye y qué pasa si hay mal tiempo.</p></div></section>
    {cierre()}</main>'''
    return shell('Ubicación y tours | Hotel Zabdi Coveñas', 'Encuentra Hotel Zabdi en Coveñas y conoce experiencias cercanas como Islas de San Bernardo, Ciénaga La Caimanera e Isla Palma.', '/ubicacion/', content)


def reserve_page():
    content = hero('Reserva tu habitación en línea', 'Elige tus fechas y completa tu reserva en línea.', portada('habitacion-doble', ref('photo-1611892440504-42a792e24d32', 2000))) + f'''<main id="contenido"><section class="section"><div class="wrap"><div class="section-heading"><h2>Reservas en cuatro pasos</h2><p>Empieza por las fechas. Te mostramos las habitaciones libres con su precio.</p></div>{buscador()}<div class="booking-steps"><article><h3>Elige las fechas</h3><p>Marca el día que llegas y el día que te vas.</p></article><article><h3>Escoge la habitación</h3><p>Mira cuáles están libres y cuánto cuesta cada una.</p></article><article><h3>Agrega extras si quieres</h3><p>Si hay servicios adicionales, aparecen antes de confirmar.</p></article><article><h3>Confirma tu reserva</h3><p>Escribe tus datos y sigue las instrucciones de la pantalla.</p></article></div></div></section>
    <section class="section paper"><div class="wrap"><div class="section-heading"><h2>Preguntas antes de reservar</h2><p>¿Te queda una duda? {whatsapp('Escríbenos por WhatsApp', 'Hola, tengo una pregunta antes de reservar en el Hotel Zabdi.', 'inline-wa')}</p></div><div class="faq"><details><summary>¿El desayuno está incluido?</summary><p>No. El desayuno se paga aparte y cuesta $12.000 por persona.</p></details><details><summary>¿El hotel cuenta con restaurante?</summary><p>Sí. Sirve desayuno desde $12.000 y almuerzo desde $20.000 por persona.</p></details><details><summary>¿Qué formas de pago se aceptan?</summary><p>Los medios de pago aparecen al hacer la reserva en línea. También puedes preguntarnos por WhatsApp.</p></details><details><summary>¿Cuáles son los horarios de entrada y salida?</summary><p>Revísalos en las condiciones de la reserva antes de terminarla, o pregúntanos por WhatsApp.</p></details><details><summary>¿Puedo cambiar o cancelar mi reserva?</summary><p>Depende de las condiciones que aceptaste al reservar. Mira la <a href="/politica-de-reservas/">política de reservas</a>.</p></details><details><summary>¿Puedo reservar una categoría específica?</summary><p>Sí. En <a href="/habitaciones/">Habitaciones</a> cada una tiene su propio botón de reserva.</p></details></div></div></section></main>'''
    return shell('Cómo reservar | Hotel Zabdi Coveñas', 'Conoce cómo reservar una habitación del Hotel Zabdi en línea.', '/como-reservar/', content)


def pagina_legal(titulo, subtitulo, descripcion, ruta, texto):
    content = hero(titulo, subtitulo, portada('hero', ref('photo-1497366754035-f200968a6e72', 1900))) + f'''<main id="contenido"><section class="section"><div class="wrap page-copy legal-copy">{texto}</div></section></main>'''
    return shell(f'{titulo} | Zabdi', descripcion, ruta, content, robots='noindex,follow')


def not_found():
    content = f'''<main id="contenido"><section class="closing-section"><div class="wrap"><h1 class="not-found-title">Esta página no está disponible</h1><p>Regresa al inicio del Hotel Zabdi o consulta nuestras habitaciones.</p><a class="button-primary" href="/">Volver al inicio</a></div></section></main>'''
    return shell('Página no encontrada | Hotel Zabdi', 'La página que buscas no está disponible.', '/404.html', content, robots='noindex,nofollow')

pages = {
    'index.html': home(),
    'habitaciones/index.html': rooms_page(),
    'hotel/index.html': hotel_page(),
    'restaurante/index.html': restaurant_page(),
    'recorrido-360/index.html': tour_page(),
    'ubicacion/index.html': location_page(),
    'como-reservar/index.html': reserve_page(),
    'politica-de-privacidad/index.html': pagina_legal('Política de privacidad', 'Qué datos usamos, para qué y cómo puedes consultarlos o borrarlos.', 'Cómo el Hotel Zabdi y la Cabaña Zabdi usan y protegen tus datos personales.', '/politica-de-privacidad/', politicas.privacidad()),
    'politica-de-reservas/index.html': pagina_legal('Política de reservas', 'Pagos, horarios, cambios y cancelaciones en el hotel y la cabaña.', 'Condiciones de reserva, anticipo, depósito, cambios y cancelaciones del Hotel Zabdi y la Cabaña Zabdi.', '/politica-de-reservas/', politicas.reservas()),
    'politica-de-cookies/index.html': pagina_legal('Política de cookies', 'Qué guarda esta página en tu navegador y cómo borrarlo.', 'Cookies que usa la página del Hotel Zabdi y la Cabaña Zabdi.', '/politica-de-cookies/', politicas.cookies()),
    '404.html': not_found(),
}

for relative, html in pages.items():
    target = PUBLIC / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html, encoding='utf-8')

print(f'Generadas {len(pages)} páginas en {PUBLIC}')

# La cabaña comparte identidad y dominio, pero mantiene rutas, tarifas,
# disponibilidad y flujo de solicitud independientes (docs/ARQUITECTURA-CABANA.md).
from cabana_builder import build as build_cabana
build_cabana()

# Página de enlaces para el perfil de Instagram (/enlaces/).
from enlaces_builder import build as build_enlaces
build_enlaces()
