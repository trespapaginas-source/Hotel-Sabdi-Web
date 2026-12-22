import hashlib
import json
from pathlib import Path
from html import escape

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
    if ampliada:
        atributos['data_lightbox'] = versiones[-1][0]
    return caja(nombre, titulo, fijo=fijo, css=css, respaldo=respaldo, encuadre=encuadre, **atributos)


def foto(nombre, referencia, alt, sizes, respaldo='', encuadre=None):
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
    return f'<img {etiqueta} alt="{alt}" style="object-position:{x:g}% {y:g}%">'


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
    return f'''<header class="site-header">
      <a class="brand-wrap" href="/" aria-label="Hotel Zabdi, inicio"><img class="brand-logo" src="{version('/assets/logo/zabdi-blanco.webp')}" width="640" height="211" alt="Zabdi"></a>
      <nav class="site-navlinks" aria-label="Navegación principal">{links}</nav>
      <div class="header-right"><div class="property-switcher" aria-label="Cambiar de establecimiento"><a href="/" class="current">Hotel</a><span aria-hidden="true">/</span><a href="/cabana/">Cabaña</a></div><a class="header-action" data-booking="general" href="https://engine.lobbypms.com/hotel-zabdi" target="_blank" rel="noopener">Reservar</a><button class="menu-toggle" data-menu-toggle aria-label="Abrir menú" aria-expanded="false"><span class="menu-icon menu-icon-open">{icono('menu')}</span><span class="menu-icon menu-icon-close">{icono('x')}</span></button></div>
    </header><nav class="mobile-nav" id="mobileNav" aria-label="Navegación móvil">{mobile}<a class="mobile-book" data-booking="general" href="https://engine.lobbypms.com/hotel-zabdi" target="_blank" rel="noopener">Reservar una habitación {FLECHA}</a><a href="/como-reservar/">¿Cómo reservo?</a><a href="/cabana/">Cabaña ZABDI · Salinas del Rey {FLECHA}</a></nav>'''


def footer():
    return f'''<footer class="footer"><div class="footer-grid"><div><img class="footer-logo" src="{version('/assets/logo/zabdi-blanco.webp')}" width="640" height="211" alt="Zabdi"><p>Hotel familiar en Coveñas, Sucre.</p></div><div><h4>Explora</h4><div class="footer-list"><a href="/habitaciones/">Habitaciones</a><a href="/hotel/">El hotel</a><a href="/restaurante/">Restaurante</a><a href="/recorrido-360/">Recorrido 360</a><a href="/ubicacion/">Ubicación y experiencias</a><a href="/como-reservar/">Cómo reservar</a><a href="/cabana/">Cabaña ZABDI · Salinas del Rey {FLECHA}</a></div></div><div><h4>Encuéntranos</h4><p>Calle 10 #9-215<br>Coveñas, Sucre, Colombia</p><p>Teléfono y WhatsApp: dato pendiente de actualización.</p><p><a href="/politica-de-privacidad/">Política de privacidad</a></p></div></div><div class="footer-bottom"><span>© ZABDI · Hotel Coveñas</span><span>Contenido e información sujetos a confirmación del establecimiento.</span></div></footer>
    <button class="floating-contact" data-contact data-message="Hola, quisiera información del Hotel Zabdi en Coveñas." aria-label="Consultar con el hotel por WhatsApp">Consultar</button>
    <div class="mobile-actions"><a class="primary" data-booking="general" href="https://engine.lobbypms.com/hotel-zabdi" target="_blank" rel="noopener">Reservar</a><button class="secondary" data-contact data-message="Hola, quisiera información del Hotel Zabdi en Coveñas.">Consultar</button></div>'''


def shell(title, description, path, content, *, robots='index,follow', schema=''):
    canonical = 'https://hotelzabdi.com' + path
    return f'''<!doctype html><html lang="es"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title><meta name="description" content="{escape(description)}"><meta name="robots" content="{robots}">
<link rel="canonical" href="{canonical}"><meta property="og:type" content="website"><meta property="og:site_name" content="Hotel Zabdi"><meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(description)}"><meta property="og:url" content="{canonical}">
<meta name="theme-color" content="#30241b"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="{version('/assets/css/site.css')}">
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
    return f"--page-image:url('{fuentes(origen)[-1][0]}');--page-pos:{d.get('x', 50):g}% {d.get('y', 50):g}%"


def tiene_foto(nombre, respaldo=''):
    """Si el espacio ya muestra una foto del hotel (elegida con el editor) o todavía una genérica de referencia."""
    return bool(origen_de(nombre, respaldo))


def hero(title, subtitle, fondo, eyebrow='Coveñas · Sucre · Colombia', extra=''):
    return f'''<section class="page-hero" style="{fondo}"><div class="page-hero-inner"><div class="hero-location">{eyebrow}</div><h1>{title}</h1><p>{subtitle}</p>{extra}</div></section>'''


def home():

    def habitacion(nombre, titulo, id_):
        return fondo(nombre, titulo, ref(id_, 1200), ampliada=True, data_lightbox=ref(id_, 1500))

    imgs = {
        'hero': caja('hero', 'Portada', fijo=True),
        'intro-principal': fondo('intro-principal', 'Presentación · foto grande', ref('photo-1571896349842-33c89424de2d', 1600), parallax=True, data_parallax=True),
        'intro-detalle': fondo('intro-detalle', 'Presentación · foto pequeña', ref('photo-1576013551627-0cc20b96c2a7', 1000)),
        'habitacion-doble': habitacion('habitacion-doble', 'Habitación doble', 'photo-1611892440504-42a792e24d32'),
        'habitacion-triple': habitacion('habitacion-triple', 'Habitación triple', 'photo-1590490360182-c33d57733427'),
        'habitacion-cuadruple': habitacion('habitacion-cuadruple', 'Habitación cuádruple', 'photo-1618221195710-dd6b41faaea6'),
        'habitacion-quintuple': habitacion('habitacion-quintuple', 'Habitación quíntuple', 'photo-1566665797739-1674de7a421a'),
        'espacios': fondo('espacios', 'Piscina y jardín', ref('photo-1571896349842-33c89424de2d', 1700), parallax=True, data_parallax=True),
        'tour-1': caja('tour-1', 'Experiencia · Islas de San Bernardo'),
        'tour-2': caja('tour-2', 'Experiencia · Ciénaga La Caimanera'),
        'tour-3': caja('tour-3', 'Experiencia · Isla Palma'),
        'restaurante': fondo('restaurante', 'Restaurante', ref('photo-1414235077428-338989a2e8c0', 1500)),
    }
    fotos = {
        'hero': foto('hero', ref('photo-1566073771259-6a8506099945', 2200), 'Hotel Zabdi', '100vw'),
        1: foto('tour-1', ref('photo-1500375592092-40eb2168fd21', 1500), 'Paisaje de mar y costa, imagen ilustrativa de las islas del Caribe', '(max-width:900px) 100vw, 33vw'),
        2: foto('tour-2', ref('photo-1473448912268-2022ce9509d8', 1500), 'Vegetación de manglar, imagen ilustrativa de la Ciénaga La Caimanera', '(max-width:900px) 100vw, 33vw'),
        3: foto('tour-3', ref('photo-1506953823976-52e1fdc0149a', 1500), 'Isla tropical, imagen ilustrativa de Isla Palma', '(max-width:900px) 100vw, 33vw'),
    }
    franja = ''.join(f'<div class="fact">{icono(i)}<strong>{t}</strong><span>{s}</span></div>' for i, t, s in DATOS)
    content = f'''<main>
    <section class="hero"><div class="hero-media"{imgs['hero']}>{fotos['hero']}</div><div class="hero-shade"></div><div class="hero-copy"><div class="hero-location">Coveñas · Sucre · Colombia</div><h1>El descanso tiene su propio lugar.</h1><p class="hero-sub">Una estadía tranquila, cerca del mar y pensada para disfrutar Coveñas a tu ritmo.</p><div class="hero-actions"><a class="button-primary" data-booking="general" href="https://engine.lobbypms.com/hotel-zabdi" target="_blank" rel="noopener">Reservar habitación {FLECHA}</a><a class="button-outline" href="/habitaciones/">Explorar habitaciones</a></div></div><div class="hero-caption">Siente · Vive · Goza</div></section>
    <div class="facts">{franja}</div>

    <section class="intro-section reveal" id="hotel"><div class="intro-grid"><div class="intro-copy"><h2>Un lugar para bajar el ritmo y disfrutar juntos.</h2><p>En Coveñas, Zabdi reúne espacios para descansar, compartir en familia y disfrutar de una estadía cómoda cerca de la playa.</p><p>Un hotel de ambiente familiar, con habitaciones privadas, piscina, restaurante y zonas para relajarse después de explorar el Golfo de Morrosquillo.</p><a class="text-link" href="/hotel/">Conoce el hotel {FLECHA}</a></div><div class="intro-visual"><div class="intro-photo-main"{imgs['intro-principal']}></div><div class="intro-photo-small"{imgs['intro-detalle']}></div><div class="visual-caption">Espacios para compartir</div></div></div></section>

    <section class="rooms-section reveal" id="habitaciones"><div class="section-heading-row"><div class="section-heading"><h2>Encuentra tu espacio para descansar.</h2><p>Cuatro categorías para diferentes formas de viajar, todas con aire acondicionado, TV y baño privado.</p></div><div class="room-controls"><button class="round-control" data-scroll-target="roomTrack" data-direction="prev" aria-label="Habitaciones anteriores">{icono('arrow-left', 'icono control-icono')}</button><button class="round-control" data-scroll-target="roomTrack" data-direction="next" aria-label="Más habitaciones">{icono('arrow-right', 'icono control-icono')}</button></div></div><div class="room-track" id="roomTrack">
      <article class="room-card"><div class="room-image"{imgs['habitacion-doble']}></div><div class="room-content"><h3>Doble</h3><p>Una opción privada para una escapada en pareja o un viaje de dos.</p><div class="room-bottom"><span>Hasta 2 huéspedes</span><a data-booking="doble" href="https://engine.lobbypms.com/hotel-zabdi/room/53775" target="_blank" rel="noopener">Reservar {FLECHA}</a></div></div></article>
      <article class="room-card"><div class="room-image"{imgs['habitacion-triple']}></div><div class="room-content"><h3>Triple</h3><p>Una alternativa cómoda para viajar acompañado.</p><div class="room-bottom"><span>Hasta 3 huéspedes</span><a data-booking="triple" href="https://engine.lobbypms.com/room/53776" target="_blank" rel="noopener">Reservar {FLECHA}</a></div></div></article>
      <article class="room-card"><div class="room-image"{imgs['habitacion-cuadruple']}></div><div class="room-content"><h3>Cuádruple</h3><p>Más espacio para compartir la estadía en familia.</p><div class="room-bottom"><span>Hasta 4 huéspedes</span><a data-booking="cuadruple" href="https://engine.lobbypms.com/room/53777" target="_blank" rel="noopener">Reservar {FLECHA}</a></div></div></article>
      <article class="room-card"><div class="room-image"{imgs['habitacion-quintuple']}></div><div class="room-content"><h3>Quíntuple</h3><p>Una alternativa para grupos de hasta cinco personas.</p><div class="room-bottom"><span>Hasta 5 huéspedes</span><a data-booking="quintuple" href="https://engine.lobbypms.com/room/53778" target="_blank" rel="noopener">Reservar {FLECHA}</a></div></div></article>
    </div><a class="text-link" href="/habitaciones/">Ver habitaciones y tarifas {FLECHA}</a></section>

    <section class="feature-section reveal"><div class="feature-grid"><div class="feature-photo"{imgs['espacios']}></div><div class="feature-copy"><h2>El tiempo se disfruta mejor sin prisa.</h2><p>Relájate en la piscina, comparte un momento en el jardín o deja que los más pequeños disfruten de sus espacios de recreación.</p><p>Dos piscinas, parque infantil, terraza, jardín y parqueadero privado y gratuito hacen parte de la experiencia de hospedarse en Zabdi.</p><div class="large-note">Un hotel para compartir los días, no para mirar el reloj.</div><a class="text-link" href="/hotel/">Explorar instalaciones {FLECHA}</a></div></div></section>

    <section class="section reveal" id="tours"><div class="wrap"><div class="section-heading"><h2>Descubre Coveñas y sus alrededores.</h2><p>Además de descansar, puedes conocer algunos de los paisajes más representativos del Golfo de Morrosquillo.</p></div><div class="hotel-tours-grid">
      <article class="hotel-tour-card"{imgs['tour-1']}>{fotos[1]}<div class="hotel-tour-copy"><span>Excursión marítima</span><h3>Islas de San Bernardo</h3><p>Una salida para conocer islas como Múcura y Tintipán y disfrutar de sus playas. El recorrido y las paradas varían según el operador.</p><button data-tour="Islas de San Bernardo">Consultar esta experiencia {FLECHA}</button></div></article>
      <article class="hotel-tour-card"{imgs['tour-2']}>{fotos[2]}<div class="hotel-tour-copy"><span>Ecoturismo</span><h3>Ciénaga La Caimanera</h3><p>Recorrido por canales de manglar y paisajes de humedal, generalmente en canoa con guía local.</p><button data-tour="Ciénaga La Caimanera">Consultar esta experiencia {FLECHA}</button></div></article>
      <article class="hotel-tour-card"{imgs['tour-3']}>{fotos[3]}<div class="hotel-tour-copy"><span>Día de playa</span><h3>Isla Palma</h3><p>Una alternativa de pasadía insular que aparece en la oferta de operadores turísticos de la zona.</p><button data-tour="Isla Palma">Consultar esta experiencia {FLECHA}</button></div></article>
    </div><p class="tour-disclaimer">Las experiencias son ofrecidas y operadas por prestadores turísticos locales, no por el hotel. El equipo de Zabdi puede orientarte para consultar disponibilidad, itinerarios, condiciones y tarifas vigentes. Fotografías ilustrativas; reemplazar por material autorizado del destino antes de publicar.</p></div></section>

    <section class="restaurant-section reveal" id="restaurante"><div class="restaurant-grid"><div class="restaurant-copy"><h2>Un momento para sentarse y disfrutar.</h2><p>El restaurante del hotel acompaña tu estadía con opciones para disfrutar durante el día. La carta completa se publicará cuando esté aprobada por el establecimiento.</p><a class="text-link" href="/restaurante/">Conocer el restaurante {FLECHA}</a></div><div class="restaurant-photo"{imgs['restaurante']}></div></div></section>

    <section class="tour-section reveal" id="recorrido"><div class="tour-grid"><div class="tour-copy"><h2>Conoce Zabdi antes de llegar.</h2><p>Explora el hotel desde donde estés. Gira la vista con el mouse o con el dedo y desplázate por los espacios incluidos en el recorrido.</p><div class="tour-steps"><div class="tour-step"><span class="tour-step-icono">{icono('move-horizontal')}</span> Arrastra para cambiar la perspectiva.</div><div class="tour-step"><span class="tour-step-icono">{icono('zoom-in')}</span> Acércate para observar detalles.</div><div class="tour-step"><span class="tour-step-icono">{icono('maximize')}</span> Activa pantalla completa.</div></div><a class="button-outline" href="/recorrido-360/">Abrir recorrido virtual {FLECHA}</a></div><div class="tour-embed"><iframe title="Recorrido virtual del Hotel Zabdi" data-tour360 src="https://pano.cool/p/01M93XXMK9Z2B1G31ZYBEJ8ZP9?embed&fullscreen=true" loading="lazy" allow="fullscreen; gyroscope; accelerometer" allowfullscreen></iframe></div></div></section>

    <section class="closing-section"><h2>Tu próxima pausa puede empezar en Coveñas.</h2><p>Consulta las habitaciones disponibles y elige las fechas para tu próxima estadía.</p><a class="button-primary" data-booking="general" href="https://engine.lobbypms.com/hotel-zabdi" target="_blank" rel="noopener">Consultar disponibilidad {FLECHA}</a></section>
    </main>'''
    schema = '''<script type="application/ld+json">{"@context":"https://schema.org","@type":"Hotel","name":"Hotel Zabdi","url":"https://hotelzabdi.com/","address":{"@type":"PostalAddress","streetAddress":"Calle 10 #9-215","addressLocality":"Coveñas","addressRegion":"Sucre","addressCountry":"CO"},"identifier":"135515","numberOfRooms":20,"amenityFeature":[{"@type":"LocationFeatureSpecification","name":"Piscinas para adultos y niños","value":true},{"@type":"LocationFeatureSpecification","name":"Recepción 24 horas","value":true},{"@type":"LocationFeatureSpecification","name":"Parqueadero gratuito","value":true}]}</script>'''
    return shell('Hotel Zabdi en Coveñas | Habitaciones, piscina y restaurante', 'Hotel familiar en Coveñas, a 4 minutos a pie de Playa Primera Ensenada. Conoce sus habitaciones, piscinas, restaurante y experiencias en el Golfo de Morrosquillo.', '/', content, schema=schema)


def rooms_page():
    data = [
        ('Doble', 'Hasta 2 huéspedes', '2 habitaciones', 'Un espacio privado para parejas o viajes de dos personas.', 'double', 'doble', '180.000', '250.000'),
        ('Triple', 'Hasta 3 huéspedes', '3 habitaciones', 'Una alternativa para viajar acompañado con comodidad.', 'triple', 'triple', '250.000', '300.000'),
        ('Cuádruple', 'Hasta 4 huéspedes', '13 habitaciones', 'Más espacio para familias y pequeños grupos.', 'quadruple', 'cuadruple', '320.000', '450.000'),
        ('Quíntuple', 'Hasta 5 huéspedes', '2 habitaciones', 'Una opción para grupos familiares de hasta cinco personas.', 'quintuple', 'quintuple', '350.000', '550.000'),
    ]
    cards = ''
    # La foto de cada habitación es la elegida en la portada para esa misma habitación.
    room_images = {
        'double': ('habitacion-doble', 'photo-1611892440504-42a792e24d32'),
        'triple': ('habitacion-triple', 'photo-1590490360182-c33d57733427'),
        'quadruple': ('habitacion-cuadruple', 'photo-1618221195710-dd6b41faaea6'),
        'quintuple': ('habitacion-quintuple', 'photo-1566665797739-1674de7a421a')
    }
    room_booking_urls = {
        'doble': 'https://engine.lobbypms.com/hotel-zabdi/room/53775',
        'triple': 'https://engine.lobbypms.com/room/53776',
        'cuadruple': 'https://engine.lobbypms.com/room/53777',
        'quintuple': 'https://engine.lobbypms.com/room/53778'
    }
    for name, cap, qty, desc, img, key, normal, holiday in data:
        espacio, id_ = room_images[img]
        alt = f'Habitación {name} del Hotel Zabdi' if tiene_foto(espacio) else f'Habitación {name} del Hotel Zabdi, fotografía ilustrativa'
        cards += f'''<article class="room-detail"><div class="room-foto"{caja(espacio, f'Habitación {name}', fijo=True)}>{foto(espacio, ref(id_, 1300), alt, '(max-width:900px) 50vw, 50vw')}</div><div class="room-detail-copy"><h2>{name}</h2><p>{desc}</p><p><strong>{cap}</strong> · {qty}</p><a class="button-primary" data-booking="{key}" href="{room_booking_urls[key]}" target="_blank" rel="noopener">Reservar {name} {FLECHA}</a></div></article>'''
    content = hero('Habitaciones para cada forma de viajar.', 'Cuatro categorías privadas, con capacidad de dos a cinco huéspedes.', portada('habitacion-doble', ref('photo-1611892440504-42a792e24d32', 2000))) + f'''<main><section class="section"><div class="wrap"><div class="section-heading"><h2>Elige la habitación que acompaña tu viaje.</h2><p>Las 20 habitaciones del hotel se distribuyen en cuatro categorías. Todas cuentan con aire acondicionado, TV y baño privado.</p></div><div class="room-detail-grid">{cards}</div></div></section>
    <section class="section paper"><div class="wrap"><div class="section-heading"><h2>Tarifas por habitación.</h2><p>Valores registrados por noche y en pesos colombianos. La tarifa final y los impuestos aplicables se confirman en el motor de reservas.</p></div><div class="table-wrap"><table class="price-table"><thead><tr><th>Categoría</th><th>Temporada normal</th><th data-holiday-column>Navidad · 1 dic 2026 – 31 ene 2027</th></tr></thead><tbody>
    <tr><td>Doble</td><td>$180.000</td><td data-holiday-column>$250.000</td></tr><tr><td>Triple</td><td>$250.000</td><td data-holiday-column>$300.000</td></tr><tr><td>Cuádruple</td><td>$320.000</td><td data-holiday-column>$450.000</td></tr><tr><td>Quíntuple</td><td>$350.000</td><td data-holiday-column>$550.000</td></tr></tbody></table><p class="price-note">Tarifas por habitación y por noche. La columna de Navidad corresponde al período indicado y se retira automáticamente después de su vigencia. Confirmar impuestos y total final directamente en Lobby PMS.</p></div><a class="button-primary" data-booking="general" href="https://engine.lobbypms.com/hotel-zabdi" target="_blank" rel="noopener">Ver disponibilidad en Lobby PMS {FLECHA}</a></div></section>
    <section class="section"><div class="wrap"><div class="section-heading"><h2>Lo esencial para descansar.</h2></div><div class="feature-list"><article><h3>Aire acondicionado</h3><p>Presente en las cuatro categorías.</p></article><article><h3>Televisión</h3><p>Disponible en todas las habitaciones.</p></article><article><h3>Baño privado</h3><p>Cada habitación cuenta con baño privado.</p></article></div></div></section></main>'''
    return shell('Habitaciones | Hotel Zabdi Coveñas', 'Conoce las cuatro categorías de habitaciones del Hotel Zabdi: doble, triple, cuádruple y quíntuple. Consulta tarifas y reserva mediante Lobby PMS.', '/habitaciones/', content)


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
    content = hero('Un hotel para descansar y compartir.', 'Piscinas, zonas verdes, parque infantil y espacios pensados para una estadía tranquila en Coveñas.', portada('hero', ref('photo-1571896349842-33c89424de2d', 2000))) + f'''<main><section class="section"><div class="wrap"><div class="editorial-grid"><div class="copy-column"><p class="eyebrow">Hotel Zabdi · Coveñas</p><h2>Un ambiente familiar cerca de la playa.</h2><p>Zabdi reúne habitaciones privadas y áreas comunes para que puedas disfrutar tus días en Coveñas con tranquilidad. La Playa Primera Ensenada está a unos 500 metros, aproximadamente cuatro minutos a pie, según la información del establecimiento.</p><p>La experiencia combina piscina para adultos y niños, jardín, terraza, parque infantil y restaurante dentro del hotel.</p><a class="text-link" href="/recorrido-360/">Explorar el recorrido virtual {FLECHA}</a></div><div class="intro-visual"><div class="intro-photo-main"{fondo('intro-principal', 'Presentación · foto grande', ref('photo-1571896349842-33c89424de2d', 1500), parallax=True, data_parallax=True)}></div><div class="intro-photo-small"{fondo('intro-detalle', 'Presentación · foto pequeña', ref('photo-1576013551627-0cc20b96c2a7', 1100))}></div><div class="visual-caption">{'Espacios comunes' if tiene_foto('intro-principal') else 'Espacios comunes · imagen ilustrativa'}</div></div></div></div></section>
    <section class="section paper"><div class="wrap"><div class="section-heading"><h2>Espacios para disfrutar el día.</h2></div><div class="hotel-space-grid">{paneles}</div></div></section>
    <section class="section"><div class="wrap"><div class="section-heading"><h2>Lo que encontrarás en Zabdi.</h2></div><div class="feature-list"><article><h3>Dos piscinas</h3><p>Áreas para adultos y niños.</p></article><article><h3>Recepción 24 horas</h3><p>Atención disponible durante todo el día.</p></article><article><h3>Parqueadero gratuito</h3><p>Servicio de parqueadero para huéspedes.</p></article><article><h3>Parque infantil</h3><p>Un espacio de recreación para los más pequeños.</p></article><article><h3>Jardín y terraza</h3><p>Zonas comunes para descansar y compartir.</p></article><article><h3>Restaurante</h3><p>Opciones de desayuno y almuerzo con costo adicional.</p></article></div></div></section></main>'''
    return shell('El hotel | Instalaciones del Hotel Zabdi en Coveñas', 'Conoce las piscinas, parque infantil, jardín, terraza, restaurante y demás espacios del Hotel Zabdi en Coveñas.', '/hotel/', content)


def restaurant_page():
    content = hero('Un momento para sentarse y disfrutar.', 'El restaurante forma parte de la experiencia de hospedarse en Hotel Zabdi.', portada('restaurante', ref('photo-1414235077428-338989a2e8c0', 2000))) + f'''<main><section class="section"><div class="wrap"><div class="restaurant-grid"><div class="restaurant-copy"><h2>Sabores para acompañar la estadía.</h2><p>El restaurante del Hotel Zabdi ofrece servicio de desayuno y almuerzo. La carta completa está pendiente de actualización por parte del establecimiento y se incorporará cuando sea recibida.</p><p>El desayuno no está incluido en la tarifa de habitación. El almuerzo es opcional.</p><p class="pending-note">Carta detallada, platos, horarios y condiciones: pendiente de confirmación.</p></div><div class="restaurant-photo"{fondo('restaurante', 'Restaurante', ref('photo-1517248135467-4c7edcad34c4', 1500))}</div></div></div></section>
    <section class="section paper"><div class="wrap"><div class="section-heading"><h2>Información disponible.</h2><p>Los valores que figuran en la documentación del hotel se muestran aquí como referencia; confirmar que continúan vigentes y qué incluye cada servicio.</p></div><div class="restaurant-price-list"><div><span>Desayuno</span><strong>$12.000</strong><small>Valor registrado · confirmar alcance y unidad de cobro.</small></div><div><span>Almuerzo</span><strong>$20.000</strong><small>Por persona · valor registrado.</small></div></div><p class="price-note">No se muestran platos ni precios adicionales hasta recibir la carta oficial.</p></div></section></main>'''
    return shell('Restaurante | Hotel Zabdi Coveñas', 'Información del restaurante del Hotel Zabdi en Coveñas. Carta en actualización; consulta desayuno y almuerzo.', '/restaurante/', content, robots='noindex,follow')


def tour_page():
    content = hero('Conoce el hotel desde cualquier lugar.', 'Explora el recorrido virtual del Hotel Zabdi antes de tu llegada.', portada('espacios', ref('photo-1571896349842-33c89424de2d', 2000))) + f'''<main><section class="section"><div class="wrap"><div class="tour-page-grid"><div class="tour-page-copy"><h2>Cómo utilizar el recorrido.</h2><p>El recorrido te permite explorar los espacios incluidos en la experiencia virtual.</p><ul class="tour-instructions"><li><strong>Gira la vista.</strong><span>Arrastra con el mouse o desliza con el dedo.</span></li><li><strong>Acércate.</strong><span>Utiliza los controles de zoom para observar detalles.</span></li><li><strong>Cambia de espacio.</strong><span>Selecciona las escenas disponibles en el menú del recorrido.</span></li><li><strong>Pantalla completa.</strong><span>Amplía el visor para una experiencia más inmersiva.</span></li></ul><a class="text-link" data-tour360-link href="https://pano.cool/p/01M93XXMK9Z2B1G31ZYBEJ8ZP9?fullscreen=true" target="_blank" rel="noopener">Abrir recorrido en pantalla completa {FLECHA}</a></div><div class="tour-frame"><iframe title="Tour 360 del Hotel Zabdi" data-tour360 src="https://pano.cool/p/01M93XXMK9Z2B1G31ZYBEJ8ZP9?embed&fullscreen=true" loading="lazy" allow="fullscreen; gyroscope; accelerometer" allowfullscreen></iframe></div></div></div></section></main>'''
    return shell('Recorrido 360 | Hotel Zabdi Coveñas', 'Explora el Hotel Zabdi en Coveñas con su recorrido virtual interactivo de 360 grados.', '/recorrido-360/', content)


def location_page():
    # Cada experiencia usa la foto elegida para ella en la portada.
    tours = [
        ('tour-1', 'Islas de San Bernardo', 'photo-1500375592092-40eb2168fd21', 'Mar Caribe', 'Excursión marítima con paradas que pueden incluir Múcura y Tintipán, además de recorridos panorámicos por el archipiélago. El itinerario depende del operador y de las condiciones del día.'),
        ('tour-2', 'Ciénaga La Caimanera', 'photo-1473448912268-2022ce9509d8', 'Manglar', 'Experiencia de naturaleza en canales de manglar, comúnmente realizada en canoa y con acompañamiento de guías locales.'),
        ('tour-3', 'Isla Palma', 'photo-1506953823976-52e1fdc0149a', 'Isla tropical', 'Opción de pasadía en una isla del entorno del Golfo de Morrosquillo, ofrecida por operadores turísticos de la región.'),
    ]
    cards = '<div class="tour-list">' + ''.join(f'''<article><div class="tour-foto"{caja(espacio, f'Experiencia · {nombre}', fijo=True)}>{foto(espacio, ref(id_, 1400), nombre if tiene_foto(espacio) else f'{alt}, imagen ilustrativa', '(max-width:560px) 100vw, 33vw')}</div><div class="tour-list-copy"><h2>{nombre}</h2><p>{texto}</p><button class="text-link" data-tour="{nombre}">Consultar experiencia {FLECHA}</button></div></article>''' for espacio, nombre, id_, alt, texto in tours) + '</div>'
    content = hero('Un poco más del Golfo de Morrosquillo.', 'Desde Coveñas puedes consultar experiencias de mar, islas y naturaleza con operadores locales.', portada('tour-1', ref('photo-1500375592092-40eb2168fd21', 2000))) + f'''<main><section class="section"><div class="wrap"><div class="section-heading"><h2>Planes para conocer la región.</h2><p>Estas tres experiencias aparecen de forma recurrente en las ofertas públicas de operadores turísticos de Coveñas y sus alrededores. Se incluyen como opciones orientativas, no como ranking oficial de ventas.</p></div>{cards}<p class="tour-disclaimer">El Hotel Zabdi no opera directamente estas excursiones. Las prestan operadores locales independientes. Antes de contratar, confirma con el proveedor el precio, itinerario, punto de salida, duración, inclusiones, seguros y condiciones por clima.</p></div></section>
    <section class="section paper"><div class="wrap"><div class="editorial-grid"><div class="copy-column"><h2>La playa, a pocos minutos del hotel.</h2><p>El Hotel Zabdi se encuentra en la Calle 10 #9-215, Coveñas, Sucre. Playa Primera Ensenada está a unos 500 metros, aproximadamente cuatro minutos a pie, según la información del establecimiento.</p><p>El centro de Coveñas se encuentra a 3,6 km y el aeropuerto a unos 13 km, según la información disponible del establecimiento.</p></div><div><iframe class="map-frame" title="Mapa de ubicación del Hotel Zabdi" loading="lazy" src="https://www.google.com/maps?q=Calle%2010%20%239-215%2C%20Cove%C3%B1as%2C%20Sucre%2C%20Colombia&output=embed" referrerpolicy="no-referrer-when-downgrade"></iframe><a class="text-link" href="https://www.google.com/maps/search/?api=1&query=Calle+10+9-215+Cove%C3%B1as+Sucre+Colombia" target="_blank" rel="noopener">Abrir en Google Maps {FLECHA}</a></div></div></div></section></main>'''
    return shell('Ubicación y tours | Hotel Zabdi Coveñas', 'Encuentra Hotel Zabdi en Coveñas y conoce experiencias cercanas como Islas de San Bernardo, Ciénaga La Caimanera e Isla Palma.', '/ubicacion/', content)


def reserve_page():
    content = hero('Así reservas en ZABDI.', 'Elige tus fechas y completa tu reserva directamente en el motor de Lobby PMS.', portada('habitacion-doble', ref('photo-1611892440504-42a792e24d32', 2000))) + f'''<main><section class="section"><div class="wrap"><div class="section-heading"><h2>Tu reserva en cuatro pasos.</h2><p>La disponibilidad, las tarifas finales y la confirmación se gestionan en el motor oficial de reservas.</p></div><div class="booking-steps"><article><b>01</b><h3>Elige las fechas</h3><p>Selecciona entrada, salida y cantidad de huéspedes en Lobby PMS.</p></article><article><b>02</b><h3>Escoge la habitación</h3><p>Consulta las categorías disponibles y selecciona la opción que prefieras.</p></article><article><b>03</b><h3>Continúa con los extras</h3><p>Revisa los servicios adicionales que aparezcan disponibles.</p></article><article><b>04</b><h3>Confirma tu reserva</h3><p>Completa los datos solicitados y sigue las instrucciones del motor.</p></article></div><a class="button-primary" data-booking="general" href="https://engine.lobbypms.com/hotel-zabdi" target="_blank" rel="noopener">Ir a Lobby PMS {FLECHA}</a></div></section>
    <section class="section paper"><div class="wrap"><div class="section-heading"><h2>Antes de reservar.</h2><p>Lee las condiciones que presenta Lobby PMS durante el proceso. Algunas políticas del establecimiento están pendientes de validación y deben confirmarse con el hotel.</p></div><div class="faq"><details><summary>¿El desayuno está incluido?</summary><p>No. El desayuno se cobra aparte. La información recibida registra un valor de $12.000; confirma con el hotel el alcance y la unidad de cobro antes de tu visita.</p></details><details><summary>¿El hotel cuenta con restaurante?</summary><p>Sí. El hotel cuenta con restaurante. El desayuno y el almuerzo son opcionales y tienen costo adicional. La carta completa se actualizará cuando el establecimiento la entregue.</p></details><details><summary>¿Qué formas de pago se aceptan?</summary><p>Consulta las condiciones y medios de pago que aparecen durante la reserva en Lobby PMS o directamente con el establecimiento. Las políticas finales están pendientes de confirmación.</p></details><details><summary>¿Cuáles son los horarios de entrada y salida?</summary><p>Los horarios deben confirmarse con el establecimiento y revisarse en las condiciones de la reserva antes de finalizar el proceso.</p></details><details><summary>¿Puedo reservar una categoría específica?</summary><p>Sí. Puedes entrar a Habitaciones y utilizar el botón de cada categoría para abrir el enlace correspondiente de Lobby PMS.</p></details></div></div></section></main>'''
    return shell('Cómo reservar | Hotel Zabdi Coveñas', 'Conoce cómo reservar una habitación del Hotel Zabdi directamente mediante Lobby PMS.', '/como-reservar/', content)


def privacy_page():
    content = hero('Política de privacidad.', 'Información preliminar sobre el tratamiento de datos personales.', portada('hero', ref('photo-1497366754035-f200968a6e72', 1900))) + '''<main><section class="section"><div class="wrap page-copy"><h2>Documento pendiente de revisión legal.</h2><p>Esta página es una estructura de trabajo. Antes de publicarla deben incorporarse la razón social, NIT, dirección de contacto, responsable del tratamiento, finalidades, derechos de los titulares, canales de atención y procedimientos aplicables.</p><p>No se debe considerar esta versión como una política legal definitiva ni recopilar datos mediante formularios hasta completar y aprobar su contenido.</p></div></section></main>'''
    return shell('Política de privacidad | Hotel Zabdi', 'Documento preliminar pendiente de aprobación del responsable del tratamiento de datos.', '/politica-de-privacidad/', content, robots='noindex,nofollow')


def not_found():
    content = f'''<main><section class="closing-section"><div class="wrap"><h1 class="not-found-title">Esta página no está disponible.</h1><p>Regresa al inicio del Hotel Zabdi o consulta nuestras habitaciones.</p><a class="button-primary" href="/">Volver al inicio {FLECHA}</a></div></section></main>'''
    return shell('Página no encontrada | Hotel Zabdi', 'La página que buscas no está disponible.', '/404.html', content, robots='noindex,nofollow')

pages = {
    'index.html': home(),
    'habitaciones/index.html': rooms_page(),
    'hotel/index.html': hotel_page(),
    'restaurante/index.html': restaurant_page(),
    'recorrido-360/index.html': tour_page(),
    'ubicacion/index.html': location_page(),
    'como-reservar/index.html': reserve_page(),
    'politica-de-privacidad/index.html': privacy_page(),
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
