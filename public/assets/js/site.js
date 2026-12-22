(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const cfg = window.ZABDI || {};

  // Iconos de línea del mismo juego que usan las páginas (Lucide): se ven igual en cualquier dispositivo.
  const icono = (clase, trazos) => `<svg class="${clase}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">${trazos}</svg>`;
  const ICONO_CERRAR = icono('icono', '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>');
  const ICONO_FLECHA = icono('icono flecha', '<path d="M7 7h10v10"/><path d="M7 17 17 7"/>');

  // Enlaces operativos centralizados en site-config.js.
  document.querySelectorAll('[data-booking]').forEach(link => {
    const key = link.dataset.booking;
    const url = key === 'general' ? cfg.generalBooking : cfg.rooms?.[key]?.url;
    if (url) link.href = url;
  });
  document.querySelectorAll('[data-tour360]').forEach(frame => { if (cfg.tour360) frame.src = cfg.tour360; });
  document.querySelectorAll('[data-tour360-link]').forEach(link => {
    if (cfg.tour360) link.href = cfg.tour360.replace('?embed&fullscreen=true', '?fullscreen=true');
  });

  function modal(title, body, actionLabel = 'Entendido', actionHref = '') {
    let root = $('#siteModal');
    if (!root) {
      root = document.createElement('div');
      root.id = 'siteModal'; root.className = 'modal-backdrop';
      root.innerHTML = `<section class="modal" role="dialog" aria-modal="true" aria-labelledby="modalTitle"><button class="modal-close" aria-label="Cerrar">${ICONO_CERRAR}</button><div class="modal-content"></div></section>`;
      document.body.appendChild(root);
      root.addEventListener('click', e => { if (e.target === root || e.target.closest('.modal-close')) closeModal(); });
    }
    $('.modal-content', root).innerHTML = `<p class="eyebrow">Hotel Zabdi · Coveñas</p><h2 id="modalTitle">${title}</h2><p>${body}</p>${actionHref ? `<a class="modal-action" href="${actionHref}" target="_blank" rel="noopener">${actionLabel} ${ICONO_FLECHA}</a>` : `<button class="modal-action" type="button" data-close>${actionLabel}</button>`}`;
    $('[data-close]', root)?.addEventListener('click', closeModal);
    root.classList.add('open'); document.body.classList.add('modal-open'); $('.modal-close', root)?.focus();
  }
  function closeModal() { $('#siteModal')?.classList.remove('open'); document.body.classList.remove('modal-open'); }
  document.addEventListener('keydown', e => { if (e.key === 'Escape') closeModal(); });

  function contact(message = 'Hola, quisiera recibir información del Hotel Zabdi.') {
    const number = (cfg.whatsapp || '').replace(/\D/g, '');
    if (number.length >= 11 && !number.includes('XXXXXXXX')) {
      window.open(`https://wa.me/${number}?text=${encodeURIComponent(message)}`, '_blank', 'noopener');
    } else {
      modal('Contacto del hotel', 'El botón de contacto está preparado. Falta reemplazar el número provisional en <strong>assets/js/site-config.js</strong> antes de activar WhatsApp. La reserva de habitaciones sí está disponible mediante Lobby PMS.');
    }
  }
  window.ZabdiContact = contact;
  window.ZabdiModal = modal;

  // Menú móvil accesible.
  const menu = $('[data-menu-toggle]');
  const mobileNav = $('#mobileNav');
  menu?.addEventListener('click', () => {
    const open = menu.getAttribute('aria-expanded') !== 'true';
    menu.setAttribute('aria-expanded', String(open));
    mobileNav?.classList.toggle('open', open);
    menu.setAttribute('aria-label', open ? 'Cerrar menú' : 'Abrir menú');   // el icono cambia solo con aria-expanded
  });
  $$('#mobileNav a').forEach(a => a.addEventListener('click', () => {
    mobileNav?.classList.remove('open'); menu?.setAttribute('aria-expanded', 'false'); menu?.setAttribute('aria-label', 'Abrir menú');
  }));

  // Contacto provisional y consultas de tours.
  $$('[data-contact]').forEach(btn => btn.addEventListener('click', () => contact(btn.dataset.message || undefined)));
  $$('[data-tour]').forEach(btn => btn.addEventListener('click', () => {
    const name = btn.dataset.tour;
    modal(name, 'Esta experiencia se ofrece a través de operadores turísticos locales. El hotel puede orientarte sobre cómo consultar disponibilidad y condiciones; el operador, itinerario y precio deben confirmarse antes de ofrecerla.', 'Consultar con el hotel');
    $('[data-close]', $('#siteModal'))?.addEventListener('click', () => contact(`Hola, quisiera consultar por el tour: ${name}.`));
  }));

  // Carruseles horizontales con controles y teclado nativo.
  $$('[data-scroll-target]').forEach(btn => btn.addEventListener('click', () => {
    const track = document.getElementById(btn.dataset.scrollTarget); if (!track) return;
    track.scrollBy({ left: (btn.dataset.direction === 'prev' ? -1 : 1) * track.clientWidth * .78, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  }));

  // Lightbox para fotografías.
  $$('[data-lightbox]').forEach(el => el.addEventListener('click', () => {
    const src = el.dataset.lightbox || $('img', el)?.src;
    if (!src) return;
    let box = $('#photoLightbox');
    if (!box) { box = document.createElement('div'); box.id = 'photoLightbox'; box.className = 'modal-backdrop'; box.innerHTML = `<div class="modal" role="dialog" aria-modal="true" aria-label="Fotografía ampliada" style="background:transparent;box-shadow:none;text-align:center"><button class="modal-close" aria-label="Cerrar">${ICONO_CERRAR}</button><img class="lightbox" alt="Fotografía ampliada"></div>`; document.body.appendChild(box); box.addEventListener('click', e => { if (e.target === box || e.target.closest('.modal-close')) closeLightbox(); }); }
    $('img', box).src = src; box.classList.add('open'); document.body.classList.add('modal-open');
  }));
  function closeLightbox() { $('#photoLightbox')?.classList.remove('open'); document.body.classList.remove('modal-open'); }
  document.addEventListener('keydown', e => { if (e.key === 'Escape') closeLightbox(); });

  // Animación discreta al entrar en viewport, desactivada con reduced motion.
  if (!matchMedia('(prefers-reduced-motion: reduce)').matches && 'IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => entries.forEach(entry => { if (entry.isIntersecting) { entry.target.classList.add('in-view'); observer.unobserve(entry.target); } }), { threshold: .12 });
    $$('.reveal').forEach(el => observer.observe(el));
  } else $$('.reveal').forEach(el => el.classList.add('in-view'));

  // Precios de temporada: la columna navideña desaparece después del 31/01/2027.
  const end = cfg.holidayPeriod?.end;
  if (end && new Date(`${end}T23:59:59`) < new Date()) $$('[data-holiday-column]').forEach(el => el.remove());


  // Parallax muy discreto; se desactiva en móvil y con movimiento reducido.
  const parallaxNodes = $$('[data-parallax]');
  if (parallaxNodes.length && !matchMedia('(prefers-reduced-motion: reduce)').matches && matchMedia('(min-width: 861px)').matches) {
    let parallaxTick = false;
    const paintParallax = () => {
      parallaxNodes.forEach(node => {
        const rect = node.getBoundingClientRect();
        if (rect.bottom > 0 && rect.top < innerHeight) {
          const centerDelta = (rect.top + rect.height / 2 - innerHeight / 2) / innerHeight;
          node.style.setProperty('--parallax-y', `${Math.max(-18, Math.min(18, centerDelta * -16))}px`);
        }
      });
      parallaxTick = false;
    };
    addEventListener('scroll', () => { if (!parallaxTick) { requestAnimationFrame(paintParallax); parallaxTick = true; } }, { passive: true });
    paintParallax();
  }

  // Marca rutas activas del menú.
  const path = location.pathname.replace(/\/$/, '') || '/';
  $$('[data-nav-path]').forEach(a => { if (a.dataset.navPath.replace(/\/$/, '') === path) a.setAttribute('aria-current', 'page'); });

  // Widget de fechas de Lobby PMS. Se carga sin bloquear la página: si Lobby tarda o falla, el sitio sigue funcionando.
  const widget = cfg.lobbyWidget;
  if (widget) {
    const link = document.createElement('link');
    link.rel = 'stylesheet';
    link.href = widget.css;
    link.media = 'print';
    link.onload = () => { link.media = 'all'; };
    document.head.appendChild(link);
    const script = document.createElement('script');
    script.src = widget.js;
    script.async = true;
    script.onload = () => {
      try {
        new window.LobbyDateRangeSelector({ apiBaseUrl: widget.apiBaseUrl, token: widget.token, lang: widget.lang });
      } catch (e) {
        console.warn('El widget de Lobby PMS no está disponible:', e);
      }
      // Cuando el widget aparece, el sitio le cede el borde inferior al botón «Consultar» y al pie.
      const cederSitio = () => {
        const barra = document.querySelector('.ldrs-main-container');
        if (!barra) return false;
        const raiz = document.documentElement;
        const medir = () => raiz.style.setProperty('--lobby-alto', `${Math.ceil(barra.getBoundingClientRect().height)}px`);
        medir();
        addEventListener('resize', medir);
        raiz.classList.add('con-widget-lobby');
        return true;
      };
      if (!cederSitio()) {
        const observador = new MutationObserver(() => { if (cederSitio()) observador.disconnect(); });
        observador.observe(document.body, { childList: true });
      }
    };
    document.head.appendChild(script);
  }
})();
