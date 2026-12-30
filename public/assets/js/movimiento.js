/* Movimiento del sitio, igual para el hotel y la cabaña. Se carga en el <head>.
   1. Paso entre páginas: el navegador funde una con otra (@view-transition en site.css); entre hotel y cabaña va más despacio.
      Los navegadores que no lo tienen usan un fundido simple hecho aquí.
   2. Al bajar: textos, fotos y tarjetas aparecen una sola vez. Portadas, precios, calendario, mapa, 360 y políticas no se mueven.
   Con «reducir movimiento» activado, o sin JavaScript, todo queda visible y quieto. */
(() => {
  const raiz = document.documentElement;

  /* ---------- 0. Carga por partes ----------
     Las fotos de fondo, el 360 y el mapa se piden al acercarse a ellos, para que la portada llegue primero. */
  const porPartes = 'IntersectionObserver' in window;
  if (porPartes) raiz.classList.add('carga-por-partes');
  document.addEventListener('DOMContentLoaded', () => {
    const celular = matchMedia('(max-width: 500px)').matches;
    const traer = el => {
      if (el.dataset.src) { el.src = el.dataset.src; return; }
      if (celular && el.dataset.fondo) el.style.backgroundImage = `url("${el.dataset.fondo}")`;   // en celular basta la foto de 800 px
      el.classList.add('cerca');
    };
    const vigilar = (selector, margen) => {
      const lista = document.querySelectorAll(`${selector}:not(.cerca, [src])`);
      if (!porPartes) { lista.forEach(traer); return; }
      /* En un carrusel se vigila la fila completa: las tarjetas de la derecha llegan antes de deslizar. */
      const vigilados = new Map();
      lista.forEach(el => {
        const fila = el.closest('.room-track') || el;
        vigilados.set(fila, [...(vigilados.get(fila) || []), el]);
      });
      const vigia = new IntersectionObserver(entradas => entradas.forEach(entrada => {
        if (!entrada.isIntersecting) return;
        vigia.unobserve(entrada.target);
        vigilados.get(entrada.target).forEach(traer);
      }), { rootMargin: `${margen}px 0px` });
      vigilados.forEach((_, fila) => vigia.observe(fila));
    };
    /* Primero solo lo que ya está a la vista; lo cercano, cuando la portada terminó de llegar. */
    vigilar('[data-fondo]', 0);
    const cercanos = () => { vigilar('[data-fondo]', 900); vigilar('iframe[data-src]', 600); };
    if (document.readyState === 'complete') cercanos(); else addEventListener('load', cercanos, { once: true });
    addEventListener('beforeprint', () => document.querySelectorAll('[data-fondo]').forEach(traer));
  });

  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  /* ---------- 1. Paso entre páginas ---------- */
  const lado = url => new URL(url, location.href).pathname.startsWith('/cabana/') ? 'cabana' : 'hotel';
  const fundidoNativo = 'CSSViewTransitionRule' in window;

  /* «portada-a-la-vista» separa el titular de la foto: el que se va termina de irse antes de que entre el otro. */
  const marcar = () => {
    raiz.classList.add('cambia-sede');
    if (scrollY < 80) raiz.classList.add('portada-a-la-vista');
  };
  const desmarcar = () => raiz.classList.remove('cambia-sede', 'portada-a-la-vista');
  addEventListener('pageswap', evento => {
    const destino = evento.activation?.entry?.url;
    if (evento.viewTransition && destino && lado(destino) !== lado(location.href)) marcar();
  });
  addEventListener('pagereveal', evento => {
    if (!evento.viewTransition) { desmarcar(); return; }
    const anterior = window.navigation?.activation?.from?.url || document.referrer;
    if (anterior && lado(anterior) !== lado(location.href)) marcar();
    evento.viewTransition.finished.finally(desmarcar);
  });

  if (!fundidoNativo) {
    try {
      if (sessionStorage.getItem('cambia-sede')) {
        sessionStorage.removeItem('cambia-sede');
        raiz.classList.add('llega');
        setTimeout(() => raiz.classList.remove('llega'), 1200);
      }
    } catch { /* sin almacenamiento: la página entra directo */ }
    addEventListener('click', evento => {
      const enlace = evento.target.closest?.('a[data-sede]');
      if (!enlace || evento.defaultPrevented || evento.button || evento.metaKey || evento.ctrlKey || evento.shiftKey || evento.altKey) return;
      evento.preventDefault();
      try { sessionStorage.setItem('cambia-sede', '1'); } catch { /* igual cambia de página */ }
      raiz.classList.add('sale');
      setTimeout(() => { location.href = enlace.href; }, 320);
    });
    /* Al volver con «atrás» la página puede salir de la memoria tal como quedó: apagada. */
    addEventListener('pageshow', () => raiz.classList.remove('sale'));
  }

  document.addEventListener('DOMContentLoaded', () => {
    /* La portada de la otra sede se pide al acercarse al menú, para que ya esté lista durante el fundido. */
    const cabecera = document.querySelector('.site-header, .cabin-header');
    const adelantar = () => {
      const enlace = document.querySelector('a[data-portada]');
      if (!enlace) return;
      const { portada, portadaMovil, portadaSet, portadaHasta = 700 } = enlace.dataset;
      const celular = portadaMovil && matchMedia(`(max-width: ${portadaHasta}px)`).matches;
      const imagen = new Image();
      if (portadaSet && !celular) { imagen.sizes = '100vw'; imagen.srcset = portadaSet; }
      imagen.src = celular ? portadaMovil : portada;
    };
    ['pointerover', 'touchstart', 'focusin'].forEach(tipo => cabecera?.addEventListener(tipo, adelantar, { once: true, passive: true }));

    /* ---------- 2. Al bajar ---------- */
    if (!('IntersectionObserver' in window) || !Element.prototype.animate) return;
    const GRUPOS = {
      texto: '.intro-copy, .section-heading, .feature-copy, .restaurant-copy, .tour-copy, .copy-column, .tour-page-copy, .closing-section > h2, .closing-section > p, .booking-band h2, .booking-band h2 + p,'
        + '.cabin-section-heading, .cabin-intro-copy, .cabin-mirador-overlay, .cabin-feature-copy, .cabin-tour-copy, .cabin-location-copy, .cabin-event-visual-copy, .cabin-closing-section > h2, .cabin-closing-section > p',
      foto: '.intro-photo-main, .intro-photo-small, .feature-photo, .restaurant-photo, .cabin-intro-photo, .cabin-events-photo, .cabin-daypass-photo',
      tarjeta: '.room-card, .hotel-tour-card, .room-detail, .hotel-space, .tour-list > *, .booking-steps > *,'
        + '.cabin-mode-panel, .cabin-gallery-item, .cabin-route-card, .cabin-facts-grid > article, .cabin-event-type-list > *'
    };
    const PASO = {
      texto: [{ opacity: 0, translate: '0 14px' }, { opacity: 1, translate: '0 0' }],
      foto: [{ opacity: 0, scale: '.985' }, { opacity: 1, scale: '1' }],
      tarjeta: [{ opacity: 0, translate: '0 10px' }, { opacity: 1, translate: '0 0' }]
    };
    const DURACION = { texto: 800, foto: 1000, tarjeta: 700 };

    const pendientes = new Map();   // elemento vigilado -> [{ el, tipo }]
    const mostrar = (vigilado, orden, animar) => {
      const lista = pendientes.get(vigilado);
      if (!lista) return 0;
      pendientes.delete(vigilado);
      vigia.unobserve(vigilado);
      lista.forEach(({ el, tipo }, i) => {
        el.classList.remove('por-aparecer');
        if (animar) el.animate(PASO[tipo], { duration: DURACION[tipo], delay: Math.min(orden + i, 4) * 90, easing: 'cubic-bezier(.22,.61,.36,1)', fill: 'backwards' });
      });
      return lista.length;
    };
    const vigia = new IntersectionObserver(entradas => {
      let orden = 0;
      /* De arriba abajo y de izquierda a derecha, como se lee: en la galería el código va por columnas. */
      const lugar = entrada => [entrada.boundingClientRect.top, entrada.boundingClientRect.left];
      [...entradas].sort((a, b) => lugar(a)[0] - lugar(b)[0] || lugar(a)[1] - lugar(b)[1]).forEach(entrada => {
        if (entrada.isIntersecting) orden += mostrar(entrada.target, orden, true);
        else if (entrada.boundingClientRect.bottom < 0) mostrar(entrada.target, 0, false);   // ya quedó arriba: no se anima
      });
    }, { rootMargin: '0px 0px -7% 0px' });

    /* En un carrusel las tarjetas de la derecha están fuera de la vista: se vigila la fila completa. */
    const carrusel = el => {
      const fila = el.parentElement;
      return fila.scrollWidth > fila.clientWidth + 4 && /auto|scroll/.test(getComputedStyle(fila).overflowX) ? fila : el;
    };
    /* Se prepara después de pintar la portada: así medir no la retrasa. */
    requestAnimationFrame(() => setTimeout(() => {
    /* Primero se mide todo y después se oculta. Lo que ya se ve al abrir la página nunca se esconde. */
    const elegidos = Object.entries(GRUPOS).flatMap(([tipo, selector]) => [...document.querySelectorAll(selector)]
      .filter(el => el.getBoundingClientRect().top > innerHeight)
      .map(el => ({ el, tipo, vigilado: tipo === 'tarjeta' ? carrusel(el) : el })));
    elegidos.forEach(({ el, tipo, vigilado }) => {
      el.classList.add('por-aparecer');
      if (!pendientes.has(vigilado)) pendientes.set(vigilado, []);
      pendientes.get(vigilado).push({ el, tipo });
    });
    pendientes.forEach((_, vigilado) => vigia.observe(vigilado));
    addEventListener('beforeprint', () => [...pendientes.keys()].forEach(vigilado => mostrar(vigilado, 0, false)));
    }));
  });
})();
