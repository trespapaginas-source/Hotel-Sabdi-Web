import hashlib
from pathlib import Path
from html import escape

ROOT = Path(__file__).parent
PUBLIC = ROOT / "public"
BASE = "https://hotelzabdi.com"
WHATSAPP = "573123787799"
TOUR_URL = "https://pano.cool/p/01MA8DSNWRHWKFATDT3Z7K3C7C"


def version(ruta):
    """Dirección de un archivo del sitio seguida de su versión (huella del contenido).
    Los navegadores guardan /assets durante un año (ver public/_headers): si el archivo cambia, cambia la dirección y lo vuelven a pedir."""
    archivo = PUBLIC / ruta.lstrip('/')
    return f"{ruta}?v={hashlib.md5(archivo.read_bytes()).hexdigest()[:8]}" if archivo.is_file() else ruta

NAV = [
    ("Alojamiento", "/cabana/"),
    ("Pasadía", "/cabana/pasadia/"),
    ("Eventos", "/cabana/eventos/"),
    ("Recorrido 360°", "/cabana/recorrido-360/"),
    ("Cómo llegar", "/cabana/como-llegar/"),
]


def icon(name: str) -> str:
    paths = {
        "arrow": '<path d="M5 12h14M13 5l7 7-7 7"/>',
        "arrow-up-right": '<path d="M7 7h10v10"/><path d="M7 17 17 7"/>',
        "calendar": '<rect x="3.5" y="5" width="17" height="16" rx="2"/><path d="M7.5 3v4M16.5 3v4M3.5 9.5h17"/>',
        "chevron-left": '<path d="m15 18-6-6 6-6"/>',
        "chevron-right": '<path d="m9 18 6-6-6-6"/>',
        "close": '<path d="m6 6 12 12M18 6 6 18"/>',
        "pin": '<path d="M20 10c0 5-8 11-8 11S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.5"/>',
        "pool": '<path d="M3 15c1.5 0 1.5 1.2 3 1.2s1.5-1.2 3-1.2 1.5 1.2 3 1.2 1.5-1.2 3-1.2 1.5 1.2 3 1.2 1.5-1.2 3-1.2"/><path d="M5 12V5.5A2.5 2.5 0 0 1 7.5 3 2.5 2.5 0 0 1 10 5.5V7h4V5.5A2.5 2.5 0 0 1 16.5 3 2.5 2.5 0 0 1 19 5.5V12"/>',
        "leaf": '<path d="M20 4c-8 0-14 3.5-14 10a6 6 0 0 0 6 6c6.5 0 8-8 8-16Z"/><path d="M4 21c2-5 6-8 12-11"/>',
        "parking": '<path d="M5 21V3h7a5 5 0 0 1 0 10H5"/><path d="M9 8h3a1.5 1.5 0 0 1 0 3H9"/>',
        "wifi": '<path d="M3 9a14 14 0 0 1 18 0M6 12a9.5 9.5 0 0 1 12 0m-9 3a5 5 0 0 1 6 0"/><circle cx="12" cy="19" r=".8"/>',
        "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M4.93 4.93l1.42 1.42m11.3 11.3 1.42 1.42M2 12h2m16 0h2M4.93 19.07l1.42-1.42m11.3-11.3 1.42-1.42"/>',
        "home": '<path d="m3 10 9-7 9 7M5 9v12h14V9M9 21v-7h6v7"/>',
        "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8ZM20 8v6m3-3h-6"/>',
        "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
        "paw": '<circle cx="7.5" cy="8" r="1.5"/><circle cx="16.5" cy="8" r="1.5"/><circle cx="5" cy="13" r="1.5"/><circle cx="19" cy="13" r="1.5"/><path d="M8 19c0-2 1.8-4 4-4s4 2 4 4c0 1.5-1.5 2-4 2s-4-.5-4-2Z"/>',
    }
    return f'<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">{paths[name]}</svg>'


def header(active: str) -> str:
    desktop = "".join(
        f'<a href="{url}"{" aria-current=page" if active == url else ""}>{label}</a>'
        for label, url in NAV
    )
    mobile = "".join(
        f'<a href="{url}"{" aria-current=page" if active == url else ""}>{label}</a>'
        for label, url in NAV
    )
    return f'''<a class="cabin-skip" href="#contenido">Saltar al contenido</a>
<header class="cabin-header" data-cabin-header>
  <a class="cabin-brand" href="/cabana/" aria-label="Cabaña Zabdi, inicio">
    <img class="cabin-logo" src="{version('/assets/logo/zabdi-oscuro.webp')}" width="640" height="211" alt="Zabdi">
    <span class="cabin-brand-detail"><b>Cabaña<span class="cabin-brand-place"> · Salinas del Rey</span></b></span>
  </a>
  <nav class="cabin-nav" aria-label="Navegación de la cabaña">{desktop}</nav>
  <div class="cabin-header-actions">
    <div class="cabin-property-switch" aria-label="Cambiar establecimiento"><a href="/">Hotel</a><span aria-hidden="true">/</span><a href="/cabana/" aria-current="page">Cabaña</a></div>
    <a class="cabin-header-cta" href="https://wa.me/{WHATSAPP}?text=Hola%2C%20quiero%20informaci%C3%B3n%20de%20Caba%C3%B1a%20Zabdi." target="_blank" rel="noopener noreferrer">Consultar <span class="cabin-arrow" aria-hidden="true">{icon('arrow-up-right')}</span></a>
    <button class="cabin-menu-toggle" type="button" data-menu-toggle aria-expanded="false" aria-controls="cabin-mobile-nav" aria-label="Abrir menú"><span></span><span></span></button>
  </div>
</header>
<nav class="cabin-mobile-nav" id="cabin-mobile-nav" aria-label="Navegación móvil" hidden>
  {mobile}
  <div class="cabin-mobile-switch"><a href="/">Hotel ZABDI</a><a href="/cabana/" aria-current="page">Cabaña ZABDI</a></div>
  <a class="cabin-mobile-whatsapp" href="https://wa.me/{WHATSAPP}?text=Hola%2C%20quiero%20informaci%C3%B3n%20de%20Caba%C3%B1a%20Zabdi." target="_blank" rel="noopener noreferrer">Consultar por WhatsApp <span class="cabin-arrow" aria-hidden="true">{icon('arrow-up-right')}</span></a>
</nav>'''


def footer() -> str:
    return f'''<footer class="cabin-footer">
  <div class="cabin-footer-main">
    <div class="cabin-footer-brand"><a href="/cabana/" class="cabin-footer-logo" aria-label="Cabaña Zabdi, inicio"><img src="{version('/assets/logo/zabdi-oscuro.webp')}" width="640" height="211" alt="Zabdi"></a><p>Un espacio privado para descansar, compartir y celebrar en Salinas del Rey, Atlántico.</p></div>
    <div><h2>Explora</h2><a href="/cabana/">Alojamiento</a><a href="/cabana/pasadia/">Pasadía</a><a href="/cabana/eventos/">Eventos</a><a href="/cabana/recorrido-360/">Recorrido 360°</a></div>
    <div><h2>Encuéntranos</h2><p>Carrera 24 #8-26<br>Salinas del Rey, Atlántico, Colombia</p><p>A unos 500 metros de la playa.</p><a href="https://www.google.com/maps/search/?api=1&query=Carrera+24+8-26+Salinas+del+Rey+Atlantico+Colombia" target="_blank" rel="noopener noreferrer">Abrir ubicación <span class="cabin-arrow" aria-hidden="true">{icon('arrow-up-right')}</span></a><a href="https://wa.me/{WHATSAPP}" target="_blank" rel="noopener noreferrer">312 378 7799</a></div>
  </div>
  <div class="cabin-footer-bottom"><span>© ZABDI · Cabaña Salinas del Rey · <a href="/politica-de-privacidad/">Política de privacidad</a></span><span>Diseño y desarrollo por <a href="https://palaciostudio.com.co" target="_blank" rel="noopener noreferrer">Palacio Studio</a></span></div>
</footer>'''


def hero(title: str, subtitle: str, eyebrow: str, photo: str = "hero-principal.webp", cta: str = "Consultar fechas", cta_href: str = "#fechas", second: str = "Ver recorrido 360°", second_href: str = "/cabana/recorrido-360/", price_line: str = "") -> str:
    price_markup = f'<p class="cabin-hero-price">{price_line}</p>' if price_line else ""
    return f'''<section class="cabin-hero" aria-labelledby="hero-title">
  <div class="cabin-hero-media" data-photo-slot="{escape(photo)}" data-photo-label="Fotografía panorámica de la cabaña"><span class="photo-placeholder" aria-hidden="true">Fotografía principal pendiente de incorporar</span></div>
  <div class="cabin-hero-shade" aria-hidden="true"></div>
  <div class="cabin-hero-copy" data-reveal>
    <p class="cabin-eyebrow cabin-eyebrow-light">{eyebrow}</p>
    <h1 id="hero-title">{title}</h1>
    <p class="cabin-hero-description">{subtitle}</p>
    {price_markup}
    <div class="cabin-hero-actions"><a class="cabin-button cabin-button-brass" href="{cta_href}">{cta} <span class="cabin-arrow" aria-hidden="true">{icon('arrow-up-right')}</span></a><a class="cabin-button cabin-button-ghost" href="{second_href}">{second} <span class="cabin-arrow" aria-hidden="true">{icon('arrow-up-right')}</span></a></div>
  </div>
  <div class="cabin-hero-caption"><span>Salinas del Rey</span><span>Atlántico · Colombia</span></div>
</section>'''


def stats() -> str:
    return '''<section class="cabin-stats" aria-label="Datos principales de Cabaña Zabdi">
  <div><strong>6</strong><span>habitaciones</span></div>
  <div><strong>24</strong><span>huéspedes alojados máx.</span></div>
  <div><strong>500 m</strong><span>aprox. a la playa</span></div>
  <div><strong>80</strong><span>asistentes en eventos</span></div>
</section>'''


def photo_slot(filename: str, label: str, cls: str = "") -> str:
    return f'''<div class="cabin-photo-slot {cls}" data-photo-slot="{escape(filename)}" data-photo-label="{escape(label)}"><span class="photo-placeholder">{escape(label)} · foto pendiente</span></div>'''


def booking_widget(mode: str, heading: str = "Elige tus fechas", intro: str = "Selecciona las fechas y revisa la información de tu solicitud.") -> str:
    if mode == "stay":
        guest_label = "Personas alojadas"
        guest_values = range(1, 25)
        selected_guest = 4
        guest_note = "Tarifa total para el grupo · máximo 24 personas alojadas."
        help_line = "Selecciona primero la entrada y después la salida. La salida no se cobra como noche."
    elif mode == "daypass":
        guest_label = "Personas en el grupo"
        guest_values = range(1, 51)
        selected_guest = 4
        guest_note = "Tarifa por grupo y por jornada; no es un precio individual."
        help_line = "Elige un solo día para consultar la tarifa del grupo."
    else:
        guest_label = "Asistentes previstos"
        guest_values = range(1, 81)
        selected_guest = 20
        guest_note = "El espacio admite eventos de hasta 80 asistentes. El alojamiento es independiente y tiene un máximo de 24 personas."
        help_line = "Selecciona una fecha propuesta. La cotización se coordina directamente con la administración."
    unit = "asistente" if mode == "event" else "persona"
    minmax = "".join(
        f'<option value="{n}"{" selected" if n == selected_guest else ""}>{n} {unit if n == 1 else unit + "s"}</option>'
        for n in guest_values
    )
    if mode == "daypass":
        minmax += '<option value="51">Más de 50 · cotización</option>'
    event_type_control = (
        '<label>Tipo de evento<select data-event-kind>'
        '<option value="Cumpleaños">Cumpleaños</option>'
        '<option value="Matrimonio">Matrimonio</option>'
        '<option value="Baby shower">Baby shower</option>'
        '<option value="Grados">Grados</option>'
        '<option value="Primera comunión">Primera comunión</option>'
        '<option value="Retiro">Retiro</option>'
        '<option value="Otro evento">Otro evento</option>'
        '</select></label>' if mode == "event" else ""
    )
    return f'''<div class="cabin-booking-widget" data-booking-widget data-booking-mode="{mode}">
  <div class="cabin-booking-top">
    <div><p class="cabin-eyebrow">CONSULTA DE FECHAS</p><h3>{heading}</h3><p>{intro}</p></div>
    <div class="cabin-booking-controls"><label>{guest_label}<select data-guests>{minmax}</select><small>{guest_note}</small></label>{event_type_control}</div>
  </div>
  <div class="cabin-calendar-status" role="status" aria-live="polite" data-calendar-status>Las fechas se muestran en modo de demostración. No representan la disponibilidad real.</div>
  <div class="cabin-calendar-layout">
    <div class="cabin-calendar-main">
      <div class="cabin-calendar-toolbar"><div class="cabin-calendar-toolbar-actions"><button type="button" data-calendar-today>Hoy</button><button type="button" data-calendar-clear disabled>Borrar fechas</button></div><div class="cabin-calendar-arrows"><button type="button" data-calendar-prev aria-label="Mes anterior">{icon('chevron-left')}</button><button type="button" data-calendar-next aria-label="Mes siguiente">{icon('chevron-right')}</button></div></div>
      <div class="cabin-calendar-months" data-calendar-months></div>
      <p class="cabin-calendar-help" data-calendar-help>{help_line}</p>
    </div>
    <aside class="cabin-booking-summary" aria-label="Resumen de solicitud" aria-live="polite">
      <p class="cabin-summary-kicker">TU SOLICITUD</p><h4 data-summary-title>Selecciona las fechas</h4><div data-booking-summary><p class="cabin-summary-empty">El resumen y la tarifa aparecerán aquí cuando selecciones una fecha.</p></div>
      <a class="cabin-button cabin-button-brass cabin-request-link is-disabled" data-request-link href="https://wa.me/{WHATSAPP}" target="_blank" rel="noopener noreferrer" aria-disabled="true">Solicitar por WhatsApp <span class="cabin-arrow" aria-hidden="true">{icon('arrow-up-right')}</span></a>
      <p class="cabin-summary-footnote">La solicitud no confirma ni bloquea la fecha. La administración verificará la disponibilidad y te indicará cómo continuar.</p>
    </aside>
  </div>
</div>'''


def home_page() -> str:
    content = hero(
        "Un lugar para descansar, compartir y celebrar.",
        "Una cabaña privada en Salinas del Rey, con espacios para disfrutar en familia o reunirse en grupo, a unos 500 metros de la playa.",
        "CABAÑA ZABDI · SALINAS DEL REY, ATLÁNTICO",
        price_line='<strong>Desde $1.000.000 COP por noche</strong><span>Tarifa total por grupo, según fechas y número de huéspedes.</span>',
    ) + stats() + '''
<main id="contenido">
  <section class="cabin-section cabin-intro-section" data-reveal>
    <div class="cabin-intro-copy"><p class="cabin-eyebrow">UN ESPACIO PARA ESTAR JUNTOS</p><h2>La comodidad de tener un lugar propio para compartir.</h2><p>Cabaña Zabdi reúne alojamiento, zonas para disfrutar el día y espacios para celebraciones privadas. Su distribución en tres pisos integra seis habitaciones, áreas comunes y un salón para eventos.</p><p>La experiencia está pensada para familias y grupos que buscan reunirse con calma, con la privacidad de una propiedad de uso exclusivo.</p><a class="cabin-text-link" href="/cabana/recorrido-360/">Conoce el recorrido virtual <span class="cabin-arrow" aria-hidden="true">{icon('arrow-up-right')}</span></a></div>
    <div class="cabin-intro-visual">''' + photo_slot("fachada-piscina.webp", "Fachada y piscina", "cabin-intro-photo") + '''<div class="cabin-visual-note"><strong>Un espacio privado</strong><span>Salinas del Rey · Atlántico</span></div></div>
  </section>

  <section class="cabin-section cabin-modes-section" aria-labelledby="modes-title">
    <div class="cabin-section-heading" data-reveal><div><p class="cabin-eyebrow">TRES FORMAS DE DISFRUTAR ZABDI</p><h2 id="modes-title">Elige cómo quieres vivir la experiencia.</h2></div><p>Una estadía, un día para compartir o una celebración especial. Cada modalidad tiene su propia información y proceso de solicitud.</p></div>
    <div class="cabin-mode-panels" data-expanding-panels>
      <article class="cabin-mode-panel is-active" data-mode-panel tabindex="0" aria-expanded="true"><div class="cabin-mode-photo" data-photo-slot="panel-alojamiento.webp" data-photo-label="Espacios de alojamiento"><span class="photo-placeholder">Alojamiento · foto pendiente</span></div><div class="cabin-mode-content"><span class="cabin-mode-number">01</span><h3>Alojamiento</h3><p>Seis habitaciones y capacidad comercial de hasta 24 personas alojadas.</p><a href="/cabana/">Consultar estadía <span class="cabin-arrow" aria-hidden="true">{icon('arrow-up-right')}</span></a></div></article>
      <article class="cabin-mode-panel" data-mode-panel tabindex="0" aria-expanded="false"><div class="cabin-mode-photo" data-photo-slot="panel-pasadia.webp" data-photo-label="Piscina y zonas exteriores"><span class="photo-placeholder">Pasadía · foto pendiente</span></div><div class="cabin-mode-content"><span class="cabin-mode-number">02</span><h3>Pasadía</h3><p>Disfruta las instalaciones durante el día, de 8:00 a. m. a 5:00 p. m.</p><a href="/cabana/pasadia/">Ver pasadía <span class="cabin-arrow" aria-hidden="true">{icon('arrow-up-right')}</span></a></div></article>
      <article class="cabin-mode-panel" data-mode-panel tabindex="0" aria-expanded="false"><div class="cabin-mode-photo" data-photo-slot="panel-eventos.webp" data-photo-label="Salón para eventos"><span class="photo-placeholder">Eventos · foto pendiente</span></div><div class="cabin-mode-content"><span class="cabin-mode-number">03</span><h3>Eventos</h3><p>Un espacio para celebraciones y encuentros de hasta 80 asistentes.</p><a href="/cabana/eventos/">Cotizar evento <span class="cabin-arrow" aria-hidden="true">{icon('arrow-up-right')}</span></a></div></article>
    </div>
  </section>

  <section class="cabin-amenity-band" aria-label="Servicios e instalaciones">
    <div><span>{icon('pool')}</span><strong>Piscina privada</strong><small>Zona para adultos y niños</small></div>
    <div><span>{icon('sun')}</span><strong>Zona BBQ</strong><small>Para compartir al aire libre</small></div>
    <div><span>{icon('leaf')}</span><strong>Jardín y hamacas</strong><small>Espacios de descanso</small></div>
    <div><span>{icon('wifi')}</span><strong>Wi-Fi</strong><small>Conectividad en la cabaña</small></div>
    <div><span>{icon('home')}</span><strong>Terraza y mirador</strong><small>Áreas para reunirse</small></div>
    <div><span>{icon('parking')}</span><strong>Parqueadero privado</strong><small>Hasta 6 vehículos</small></div>
  </section>

  <section class="cabin-mirador-section" data-parallax-section>
    ''' + photo_slot("mirador-panoramica.webp", "Vista del mirador", "cabin-mirador-photo") + '''
    <div class="cabin-mirador-overlay"><p class="cabin-eyebrow cabin-eyebrow-light">A TU PROPIO RITMO</p><h2>Espacios para cambiar de ambiente sin salir de la cabaña.</h2><p>Terraza, balcón, mirador, jardín y zona de hamacas para disfrutar los distintos momentos del día.</p></div>
  </section>

  <section class="cabin-section cabin-gallery-section" aria-labelledby="gallery-title">
    <div class="cabin-section-heading" data-reveal><div><p class="cabin-eyebrow">CONOCE SUS ESPACIOS</p><h2 id="gallery-title">Cada rincón tiene su propio momento.</h2></div><p>Explora las zonas de la cabaña. Las fotografías originales se incorporarán en sus espacios definitivos antes de publicar.</p></div>
    <div class="cabin-gallery-filters" role="group" aria-label="Filtrar fotografías"><button type="button" data-gallery-filter="all" aria-pressed="true">Todos</button><button type="button" data-gallery-filter="exteriores" aria-pressed="false">Exteriores</button><button type="button" data-gallery-filter="interiores" aria-pressed="false">Interiores</button><button type="button" data-gallery-filter="encuentro" aria-pressed="false">Reunión y eventos</button></div>
    <div class="cabin-gallery-track" data-gallery-track>
      <button class="cabin-gallery-item gallery-item-large" type="button" data-gallery-item data-category="exteriores" data-photo-slot="galeria-piscina.webp" data-photo-label="Piscina privada"><span class="photo-placeholder">Piscina privada · foto pendiente</span><span class="gallery-item-caption"><strong>Piscina privada</strong><small>Exteriores</small></span></button>
      <button class="cabin-gallery-item" type="button" data-gallery-item data-category="interiores" data-photo-slot="galeria-habitaciones.webp" data-photo-label="Habitaciones"><span class="photo-placeholder">Habitaciones · foto pendiente</span><span class="gallery-item-caption"><strong>Habitaciones</strong><small>Interiores</small></span></button>
      <button class="cabin-gallery-item" type="button" data-gallery-item data-category="exteriores" data-photo-slot="galeria-terraza-jardin.webp" data-photo-label="Terraza y jardín"><span class="photo-placeholder">Terraza y jardín · foto pendiente</span><span class="gallery-item-caption"><strong>Terraza y jardín</strong><small>Exteriores</small></span></button>
      <button class="cabin-gallery-item" type="button" data-gallery-item data-category="encuentro" data-photo-slot="galeria-salon-eventos.webp" data-photo-label="Salón de eventos"><span class="photo-placeholder">Salón de eventos · foto pendiente</span><span class="gallery-item-caption"><strong>Salón de eventos</strong><small>Reunión y eventos</small></span></button>
      <button class="cabin-gallery-item" type="button" data-gallery-item data-category="interiores" data-photo-slot="galeria-sala-comedor.webp" data-photo-label="Sala y comedor"><span class="photo-placeholder">Sala y comedor · foto pendiente</span><span class="gallery-item-caption"><strong>Sala y comedor</strong><small>Interiores</small></span></button>
      <button class="cabin-gallery-item" type="button" data-gallery-item data-category="interiores" data-photo-slot="galeria-cocina.webp" data-photo-label="Cocina equipada"><span class="photo-placeholder">Cocina · foto pendiente</span><span class="gallery-item-caption"><strong>Cocina equipada</strong><small>Interiores</small></span></button>
    </div>
  </section>

  <section class="cabin-tour-band">
    <div class="cabin-tour-copy" data-reveal><p class="cabin-eyebrow cabin-eyebrow-light">RECORRIDO VIRTUAL</p><h2>Explora la cabaña antes de tu visita.</h2><p>Recorre las escenas disponibles en el tour 360°. Puedes arrastrar la vista, deslizar con el dedo y abrir el recorrido en pantalla completa.</p><a class="cabin-button cabin-button-ghost" href="/cabana/recorrido-360/">Entrar al recorrido <span class="cabin-arrow" aria-hidden="true">{icon('arrow-up-right')}</span></a></div>
    <div class="cabin-tour-preview"><iframe title="Recorrido 360 de Cabaña Zabdi" src="''' + TOUR_URL + '''?embed&fullscreen=true" loading="lazy" allow="fullscreen; gyroscope; accelerometer" allowfullscreen></iframe></div>
  </section>

  <section class="cabin-section cabin-booking-section" id="fechas" aria-labelledby="booking-title">
    <div class="cabin-section-heading" data-reveal><div><p class="cabin-eyebrow">PLANEA TU ESTADÍA</p><h2 id="booking-title">Consulta fechas y calcula tu estadía.</h2></div><p>La tarifa se calcula por grupo y por noche. La disponibilidad se consulta de manera independiente; la solicitud no confirma ni bloquea fechas.</p></div>
    ''' + booking_widget("stay", "Selecciona entrada y salida", "La cabaña recibe grupos de hasta 24 personas alojadas. El mínimo de estadía es una noche.") + '''
  </section>

  <section class="cabin-section cabin-essentials-section">
    <div class="cabin-section-heading" data-reveal><div><p class="cabin-eyebrow">ANTES DE SOLICITAR</p><h2>Lo esencial para organizar tu visita.</h2></div><p>Información útil para planear el viaje y conocer las condiciones confirmadas.</p></div>
    <div class="cabin-facts-grid">
      <article><span>01</span><h3>Horarios de alojamiento</h3><p>Check-in desde las 2:00 p. m. y check-out a las 12:00 p. m. del día siguiente.</p></article>
      <article><span>02</span><h3>Estadía mínima</h3><p>La reserva de alojamiento contempla mínimo una noche.</p></article>
      <article><span>03</span><h3>Anticipo</h3><p>Se solicita un anticipo del 50% del total para reservar. La coordinación se realiza directamente con la administración.</p></article>
      <article><span>04</span><h3>Depósito de garantía</h3><p>$200.000 COP como depósito de garantía para alojamiento. Para eventos, confirma con la administración si aplica y cuáles son sus condiciones. No aplica a pasadías.</p></article>
      <article><span>05</span><h3>Mascotas</h3><p>La cabaña es pet friendly y no aplica cobro adicional por mascota.</p></article>
      <article><span>06</span><h3>Capacidad</h3><p>Hasta 24 personas alojadas. Para eventos, hasta 80 asistentes; las capacidades no se suman.</p></article>
    </div>
    <div class="cabin-pending-note"><strong>Condiciones por validar:</strong> políticas de cancelación y modificación, condiciones específicas de eventos y reglas para visitantes no hospedados. Confírmalas con la administración antes de realizar un pago.</div>
  </section>

  <section class="cabin-location-section">
    <div class="cabin-location-copy" data-reveal><p class="cabin-eyebrow">SALINAS DEL REY · ATLÁNTICO</p><h2>Unos minutos te separan de la playa.</h2><p>Cabaña Zabdi se encuentra en la Carrera 24 #8-26, Salinas del Rey, Atlántico, Colombia, aproximadamente a 500 metros de la playa.</p><p>Abre la ubicación en Google Maps para consultar la ruta desde tu punto de partida.</p><a class="cabin-text-link" href="https://www.google.com/maps/search/?api=1&query=Carrera+24+8-26+Salinas+del+Rey+Atlantico+Colombia" target="_blank" rel="noopener noreferrer">Ver ubicación en Google Maps <span class="cabin-arrow" aria-hidden="true">{icon('arrow-up-right')}</span></a></div>
    ''' + photo_slot("ubicacion-entorno.webp", "Entorno de Salinas del Rey", "cabin-location-photo") + '''
  </section>

  <section class="cabin-closing-section"><p class="cabin-eyebrow cabin-eyebrow-light">CABAÑA ZABDI · SALINAS DEL REY</p><h2>Un espacio para que el tiempo se disfrute distinto.</h2><p>Consulta las fechas, cuéntanos cuántas personas viajan y organiza tu visita directamente con la administración.</p><a class="cabin-button cabin-button-brass" href="#fechas">Consultar mi estadía <span class="cabin-arrow" aria-hidden="true">{icon('arrow-up-right')}</span></a></section>
</main>'''
    return page_document(
        "Alojamiento | Cabaña ZABDI · Salinas del Rey",
        "Conoce Cabaña ZABDI en Salinas del Rey, Atlántico. Consulta alojamiento para grupos de hasta 24 personas, tarifas y fechas.",
        "/cabana/", "/cabana/", content,
        schema='''<script type="application/ld+json">{"@context":"https://schema.org","@type":"VacationRental","name":"Cabaña ZABDI","description":"Cabaña privada en Salinas del Rey, Atlántico, con alojamiento para hasta 24 personas.","url":"https://hotelzabdi.com/cabana/","telephone":"+573123787799","address":{"@type":"PostalAddress","streetAddress":"Carrera 24 #8-26","addressLocality":"Salinas del Rey","addressRegion":"Atlántico","addressCountry":"CO"},"maximumAttendeeCapacity":24}</script>'''
    )


def daypass_page() -> str:
    content = hero(
        "Un día para compartir sin mirar el reloj.",
        "Disfruta de las zonas exteriores de Cabaña Zabdi y organiza un día de piscina, descanso y encuentro en grupo.",
        "PASADÍA · CABAÑA ZABDI",
        photo="hero-pasadia.webp", cta="Consultar pasadía", cta_href="#fechas", second="Ver espacios", second_href="#espacios",
        price_line='<strong>Desde $250.000 COP por jornada</strong><span>Tarifa total por grupo, según fecha y cantidad de personas.</span>'
    ) + '''<main id="contenido">
  <section class="cabin-section cabin-daypass-intro" data-reveal><div class="cabin-intro-copy"><p class="cabin-eyebrow">UNA JORNADA PARA DISFRUTAR</p><h2>Tu día en Zabdi, de la mañana a la tarde.</h2><p>El pasadía permite disfrutar de la cabaña durante una jornada, con acceso a sus áreas recreativas y espacios comunes. La tarifa depende del tamaño del grupo y de la fecha seleccionada.</p><div class="cabin-inline-facts"><span>{icon('clock')} Entrada 8:00 a. m.</span><span>{icon('clock')} Salida 5:00 p. m.</span></div></div>''' + photo_slot("pasadia-piscina.webp", "Piscina y zona exterior", "cabin-daypass-photo") + '''</section>

  <section class="cabin-section cabin-timeline-section" id="espacios"><div class="cabin-section-heading" data-reveal><div><p class="cabin-eyebrow">EL RITMO DEL DÍA</p><h2>Una jornada a tu manera.</h2></div><p>Los horarios de ingreso y salida están definidos. Las actividades y el uso de espacios específicos se coordinan con la administración.</p></div><div class="cabin-day-timeline" data-timeline><article><span>08:00</span><div><h3>Comienza tu visita</h3><p>Ingreso a la cabaña y acomodo del grupo.</p></div></article><article><span>MAÑANA</span><div><h3>Disfruta los espacios</h3><p>Piscina privada, jardín y zonas de descanso.</p></div></article><article><span>MEDIODÍA</span><div><h3>Un momento para compartir</h3><p>Organiza con anticipación los detalles de tu jornada. Las opciones y condiciones de alimentación deben confirmarse con la administración.</p></div></article><article><span>TARDE</span><div><h3>Disfruta un poco más</h3><p>Continúa compartiendo en las áreas de la cabaña.</p></div></article><article><span>17:00</span><div><h3>Cierre de la jornada</h3><p>Hora de salida establecida para el pasadía.</p></div></article></div></section>

  <section class="cabin-feature-split"><div class="cabin-feature-photo" data-photo-slot="pasadia-zona-hamacas.webp" data-photo-label="Jardín y hamacas"><span class="photo-placeholder">Jardín y hamacas · foto pendiente</span></div><div class="cabin-feature-copy"><p class="cabin-eyebrow">ESPACIOS PARA DISFRUTAR</p><h2>Un entorno privado para reunirse.</h2><p>La cabaña cuenta con piscina privada para adultos y niños, zona BBQ, jardín, hamacas, terraza y zonas verdes.</p><p>El uso de cocina, salón y otros espacios durante el pasadía debe confirmarse directamente con la administración.</p></div></section>

  <section class="cabin-section cabin-price-section"><div class="cabin-section-heading" data-reveal><div><p class="cabin-eyebrow">TARIFAS POR GRUPO</p><h2>Una tarifa para el grupo completo.</h2></div><p>Los valores corresponden a una jornada de pasadía y varían según el mes y la cantidad de personas.</p></div><div class="cabin-price-table-wrap"><table class="cabin-price-table"><thead><tr><th>Personas</th><th>Tarifa base</th><th>Tarifa en fechas de mayor valor</th></tr></thead><tbody><tr><th>1–5</th><td>$250.000</td><td>$300.000</td></tr><tr><th>6–15</th><td>$750.000</td><td>$900.000</td></tr><tr><th>16–30</th><td>$1.500.000</td><td>$1.800.000</td></tr><tr><th>31–50</th><td>$2.500.000</td><td>$3.000.000</td></tr></tbody></table><p class="cabin-table-note">Los precios son valores totales por grupo, no por persona. Para grupos superiores a 50 personas, solicita una cotización directa. La clasificación de tarifas se aplica de acuerdo con la fecha seleccionada y no se muestra como temporada en el calendario.</p></div></section>

  <section class="cabin-section cabin-booking-section" id="fechas"><div class="cabin-section-heading" data-reveal><div><p class="cabin-eyebrow">ELIGE TU JORNADA</p><h2>Consulta la fecha de tu pasadía.</h2></div><p>Selecciona el día y la cantidad de personas para calcular el valor del grupo antes de enviar tu solicitud.</p></div>
''' + booking_widget("daypass", "Selecciona el día de visita", "La tarifa se calcula para el grupo completo y la jornada seleccionada.") + '''
  </section>

  <section class="cabin-section cabin-faq-section"><div class="cabin-section-heading"><div><p class="cabin-eyebrow">ANTES DE VENIR</p><h2>Información para organizar tu pasadía.</h2></div></div><div class="cabin-faq"><details><summary>¿Cuál es el horario del pasadía?</summary><p>La entrada es a las 8:00 a. m. y la salida a las 5:00 p. m.</p></details><details><summary>¿La tarifa es por persona?</summary><p>No. Los valores publicados son tarifas totales por grupo según el rango de asistentes.</p></details><details><summary>¿Se solicita depósito de garantía?</summary><p>El depósito de garantía de $200.000 aplica a alojamiento y eventos; no se presenta como requisito del pasadía.</p></details><details><summary>¿Puedo llevar mascotas?</summary><p>La cabaña es pet friendly y no aplica cobro adicional por mascota. Coordina con la administración cualquier indicación específica para tu visita.</p></details><details><summary>¿El pasadía incluye alimentación?</summary><p>No se ha confirmado que la alimentación esté incluida. Coordina previamente con la administración las opciones y condiciones de alimentación.</p></details></div></section>
  <section class="cabin-closing-section cabin-closing-green"><p class="cabin-eyebrow cabin-eyebrow-light">UN DÍA EN CABAÑA ZABDI</p><h2>Reúne a tu grupo y organiza la fecha.</h2><p>Consulta disponibilidad y confirma con la administración los detalles de tu jornada.</p><a class="cabin-button cabin-button-brass" href="#fechas">Consultar pasadía <span class="cabin-arrow" aria-hidden="true">{icon('arrow-up-right')}</span></a></section>
</main>'''
    return page_document(
        "Pasadía | Cabaña ZABDI · Salinas del Rey",
        "Consulta los pasadías de Cabaña ZABDI en Salinas del Rey. Tarifas por grupo, horario de 8:00 a. m. a 5:00 p. m. y solicitud por WhatsApp.",
        "/cabana/pasadia/", "/cabana/pasadia/", content
    )


def events_page() -> str:
    content = hero(
        "Celebra en un espacio pensado para reunirse.",
        "Cabaña Zabdi ofrece un entorno privado para encuentros y celebraciones de hasta 80 asistentes. Cada evento se cotiza directamente.",
        "EVENTOS · CABAÑA ZABDI",
        photo="hero-eventos.webp", cta="Cotizar mi evento", cta_href="#cotizar", second="Conocer espacios", second_href="#espacios"
    ) + '''<main id="contenido">
  <section class="cabin-section cabin-events-intro" data-reveal><div class="cabin-intro-copy"><p class="cabin-eyebrow">UN LUGAR PARA CELEBRAR</p><h2>Encuentros especiales, en un entorno privado.</h2><p>Desde reuniones familiares hasta celebraciones importantes, Cabaña Zabdi reúne espacios interiores y exteriores para organizar eventos en grupo.</p><p>La capacidad máxima indicada para eventos es de 80 asistentes. La capacidad de alojamiento es independiente y se limita a 24 personas.</p></div>''' + photo_slot("eventos-salon.webp", "Salón para eventos", "cabin-events-photo") + '''</section>

  <section class="cabin-section cabin-event-types" id="espacios"><div class="cabin-section-heading"><div><p class="cabin-eyebrow">CELEBRACIONES Y ENCUENTROS</p><h2>¿Qué estás planeando?</h2></div><p>Cuéntanos qué tipo de encuentro quieres organizar. La administración revisará la fecha y el alcance de tu evento.</p></div><div class="cabin-event-type-list"><span>Matrimonios</span><span>Baby shower</span><span>Cumpleaños</span><span>Grados</span><span>Primera comunión</span><span>Retiros</span><span>Otros encuentros</span></div></section>

  <section class="cabin-event-visual-row"><div class="cabin-event-visual-main" data-photo-slot="eventos-zona-social.webp" data-photo-label="Zona social"><span class="photo-placeholder">Zona social · foto pendiente</span></div><div class="cabin-event-visual-copy"><p class="cabin-eyebrow">ESPACIOS QUE ACOMPAÑAN</p><h2>Salón, terraza y áreas para compartir.</h2><p>La cabaña dispone de salón para eventos, terraza, jardín y zonas comunes. Los montajes, horarios, proveedores y condiciones de uso se revisan caso por caso.</p><p>El parqueadero privado tiene capacidad para hasta seis vehículos. No se debe asumir disponibilidad de parqueo adicional para eventos grandes.</p></div><div class="cabin-event-visual-small" data-photo-slot="eventos-jardin.webp" data-photo-label="Jardín y exteriores"><span class="photo-placeholder">Jardín · foto pendiente</span></div></section>

  <section class="cabin-section cabin-capacity-section"><div class="cabin-section-heading"><div><p class="cabin-eyebrow">CAPACIDAD DEL ESPACIO</p><h2>Dos capacidades que conviene distinguir.</h2></div></div><div class="cabin-capacity-grid"><article><strong>80</strong><h3>Asistentes en eventos</h3><p>Capacidad máxima informada para celebraciones y encuentros.</p></article><article><strong>24</strong><h3>Personas alojadas</h3><p>La capacidad máxima comercial para dormir en la cabaña. No se amplía por el aforo del evento.</p></article></div></section>

  <section class="cabin-section cabin-booking-section" id="cotizar"><div class="cabin-section-heading"><div><p class="cabin-eyebrow">SOLICITA UNA COTIZACIÓN</p><h2>Cuéntanos la idea de tu evento.</h2></div><p>Selecciona una fecha propuesta y comparte el tipo de celebración y el número de asistentes. El precio se acuerda directamente con la administración.</p></div>
''' + booking_widget("event", "Selecciona una fecha propuesta", "El calendario solo permite consultar fechas; no confirma la disponibilidad de un evento.") + '''
  </section>

  <section class="cabin-section cabin-event-conditions"><div class="cabin-section-heading"><div><p class="cabin-eyebrow">CONDICIONES A REVISAR</p><h2>Detalles que se confirman antes de contratar.</h2></div><p>Las condiciones de eventos se establecen de acuerdo con el tipo y alcance de cada celebración.</p></div><div class="cabin-facts-grid"><article><span>01</span><h3>Fecha y horario</h3><p>La administración debe confirmar la disponibilidad y el horario permitido para el evento.</p></article><article><span>02</span><h3>Montaje y proveedores</h3><p>Consulta las condiciones de decoración, música, montaje, mobiliario y proveedores externos.</p></article><article><span>03</span><h3>Uso de habitaciones</h3><p>El alojamiento se cotiza por separado y admite máximo 24 personas.</p></article><article><span>04</span><h3>Precio y depósito</h3><p>La cotización y las condiciones de pago, depósito y cancelación deben confirmarse con la administración.</p></article></div><p class="cabin-pending-note"><strong>Importante:</strong> los precios, horarios, reglas de montaje y condiciones de cancelación para eventos no están publicados porque requieren validación de la administración.</p></section>
  <section class="cabin-closing-section"><p class="cabin-eyebrow cabin-eyebrow-light">CABAÑA ZABDI · EVENTOS</p><h2>Cuéntanos qué quieres celebrar.</h2><p>Comparte la fecha, el tipo de encuentro y el número de invitados para solicitar una cotización.</p><a class="cabin-button cabin-button-brass" href="#cotizar">Preparar solicitud <span class="cabin-arrow" aria-hidden="true">{icon('arrow-up-right')}</span></a></section>
</main>'''
    return page_document(
        "Eventos | Cabaña ZABDI · Salinas del Rey",
        "Organiza eventos en Cabaña ZABDI en Salinas del Rey. Espacio para celebraciones de hasta 80 asistentes, con cotización directa por WhatsApp.",
        "/cabana/eventos/", "/cabana/eventos/", content
    )


def tour_page() -> str:
    content = hero(
        "Recorre Cabaña Zabdi desde donde estés.",
        "Explora las escenas disponibles en el recorrido virtual y conoce algunos de sus espacios antes de visitarla.",
        "RECORRIDO VIRTUAL · 360°", photo="hero-recorrido.webp", cta="Consultar fechas", cta_href="/cabana/#fechas", second="Abrir recorrido", second_href=TOUR_URL + "?fullscreen=true"
    ) + f'''<main id="contenido"><section class="cabin-section cabin-tour-page-section"><div class="cabin-section-heading"><div><p class="cabin-eyebrow">EXPLORA EL TOUR</p><h2>Gira la vista y observa los detalles.</h2></div><p>El recorrido incluye las escenas Exterior/Entrada y Cocina_01. Elige las escenas disponibles desde el menú del visor.</p></div><div class="cabin-tour-embed"><iframe title="Tour 360 de Cabaña Zabdi" src="{TOUR_URL}?embed&fullscreen=true" loading="lazy" allow="fullscreen; gyroscope; accelerometer" allowfullscreen></iframe></div><a class="cabin-text-link" href="{TOUR_URL}?fullscreen=true" target="_blank" rel="noopener noreferrer">Abrir en pantalla completa <span class="cabin-arrow" aria-hidden="true">{icon('arrow-up-right')}</span></a><p class="cabin-pending-note">Antes de publicar, actualiza en Pano.cool los datos de muestra que aún aparecen en su menú lateral. El recorrido no debe mostrar datos de contacto de Pano.cool.</p></section></main>'''
    return page_document("Recorrido 360° | Cabaña ZABDI", "Explora el recorrido virtual 360° de Cabaña ZABDI en Salinas del Rey, Atlántico.", "/cabana/recorrido-360/", "/cabana/recorrido-360/", content)


def location_page() -> str:
    content = hero(
        "Encuentra tu próximo lugar para compartir.",
        "Cabaña Zabdi se encuentra en Salinas del Rey, Atlántico, a unos 500 metros de la playa.",
        "UBICACIÓN · SALINAS DEL REY", photo="hero-ubicacion.webp", cta="Abrir Google Maps", cta_href="https://www.google.com/maps/search/?api=1&query=Carrera+24+8-26+Salinas+del+Rey+Atlantico+Colombia", second="Consultar por WhatsApp", second_href=f"https://wa.me/{WHATSAPP}"
    ) + '''<main id="contenido"><section class="cabin-section cabin-location-page"><div class="cabin-location-copy"><p class="cabin-eyebrow">DIRECCIÓN</p><h2>Salinas del Rey, Atlántico.</h2><p>Carrera 24 #8-26, Salinas del Rey, Atlántico, Colombia.</p><p>La cabaña se encuentra aproximadamente a 500 metros de la playa. La referencia municipal se mantiene pendiente de validación; por eso, el contenido público utiliza Salinas del Rey, Atlántico.</p><a class="cabin-button cabin-button-brass" href="https://www.google.com/maps/search/?api=1&query=Carrera+24+8-26+Salinas+del+Rey+Atlantico+Colombia" target="_blank" rel="noopener noreferrer">Abrir en Google Maps <span class="cabin-arrow" aria-hidden="true">{icon('arrow-up-right')}</span></a></div>''' + photo_slot("ubicacion-cabana.webp", "Entorno de la cabaña", "cabin-location-map-slot") + '''</section><section class="cabin-section cabin-travel-notes"><div class="cabin-section-heading"><div><p class="cabin-eyebrow">ANTES DE SALIR</p><h2>Prepara tu llegada.</h2></div></div><div class="cabin-facts-grid"><article><span>01</span><h3>Consulta la ruta</h3><p>Abre Google Maps para obtener las indicaciones actualizadas desde tu ubicación.</p></article><article><span>02</span><h3>Coordina tu llegada</h3><p>Confirma con la administración los detalles de acceso y recepción antes del viaje.</p></article><article><span>03</span><h3>Guarda el contacto</h3><p>WhatsApp de la cabaña: 312 378 7799.</p></article></div></section></main>'''
    return page_document("Cómo llegar | Cabaña ZABDI · Salinas del Rey", "Ubica Cabaña ZABDI en Carrera 24 #8-26, Salinas del Rey, Atlántico, a unos 500 metros de la playa.", "/cabana/como-llegar/", "/cabana/como-llegar/", content)


def page_document(title: str, description: str, path: str, active: str, content: str, schema: str = "") -> str:
    canonical = BASE + path
    robots = "noindex,follow"  # Se habilitará indexación al validar el registro turístico y los datos legales.
    # Los bloques de contenido largos usan triples comillas para conservar legibilidad.
    # Resolver aquí los iconos SVG marcados, incluso dentro de esos bloques.
    import re
    content = re.sub(r"\{icon\('([a-z-]+)'\)\}", lambda match: icon(match.group(1)), content)
    return f'''<!doctype html>
<html lang="es-CO">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="theme-color" content="#f5f2ec">
  <meta name="description" content="{escape(description, quote=True)}">
  <meta name="robots" content="{robots}">
  <link rel="canonical" href="{canonical}">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="{version('/assets/css/site.css')}">
  <link rel="stylesheet" href="{version('/assets/css/cabana.css')}">
  <title>{escape(title)}</title>
  {schema}
  <script src="{version('/assets/js/cabana-config.js')}" defer></script>
  <script src="{version('/assets/js/cabana.js')}" defer></script>
</head>
<body class="cabin-body" data-cabin-page data-page-path="{path}">
  <div class="cabin-site">{header(active)}
  {content}
  {footer()}
  <div class="cabin-mobile-cta" data-mobile-cta><a href="https://wa.me/{WHATSAPP}?text=Hola%2C%20quiero%20informaci%C3%B3n%20de%20Caba%C3%B1a%20Zabdi." target="_blank" rel="noopener noreferrer">Consultar <span class="cabin-arrow" aria-hidden="true">{icon('arrow-up-right')}</span></a><a href="/cabana/#fechas">Ver fechas</a></div>
  </div>
  <dialog class="cabin-lightbox" data-lightbox aria-label="Visor de fotografías"><button type="button" class="cabin-lightbox-close" data-lightbox-close aria-label="Cerrar fotografía">{icon('close')}</button><button type="button" class="cabin-lightbox-prev" data-lightbox-prev aria-label="Fotografía anterior">{icon('chevron-left')}</button><figure><img data-lightbox-image alt=""><figcaption data-lightbox-caption></figcaption></figure><button type="button" class="cabin-lightbox-next" data-lightbox-next aria-label="Fotografía siguiente">{icon('chevron-right')}</button></dialog>
</body>
</html>'''


def build() -> int:
    pages = {
        "index.html": home_page(),
        "pasadia/index.html": daypass_page(),
        "eventos/index.html": events_page(),
        "recorrido-360/index.html": tour_page(),
        "como-llegar/index.html": location_page(),
    }
    base = PUBLIC / "cabana"
    for rel, html in pages.items():
        target = base / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8")
    print(f"Generadas {len(pages)} páginas de Cabaña ZABDI en {base}")
    return len(pages)


if __name__ == "__main__":
    build()
