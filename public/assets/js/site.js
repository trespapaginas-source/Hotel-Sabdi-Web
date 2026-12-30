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
  document.querySelectorAll('[data-tour360]').forEach(frame => { if (cfg.tour360) frame.dataset.src = cfg.tour360; });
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
    $('.modal-content', root).innerHTML = `<h2 id="modalTitle">${title}</h2><p>${body}</p>${actionHref ? `<a class="modal-action" href="${actionHref}" target="_blank" rel="noopener">${actionLabel} ${ICONO_FLECHA}</a>` : `<button class="modal-action" type="button" data-close>${actionLabel}</button>`}`;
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
      modal('Contacto del hotel', 'El contacto por WhatsApp no está disponible en este momento. Puedes reservar tu habitación en línea.');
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
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && mobileNav?.classList.contains('open')) { menu.click(); menu.focus(); }
  });
  $$('#mobileNav a').forEach(a => a.addEventListener('click', () => {
    mobileNav?.classList.remove('open'); menu?.setAttribute('aria-expanded', 'false'); menu?.setAttribute('aria-label', 'Abrir menú');
  }));

  // Botones que abren WhatsApp con el mensaje escrito.
  $$('[data-contact]').forEach(btn => btn.addEventListener('click', () => contact(btn.dataset.message || undefined)));

  // Llegada y salida: no deja elegir días pasados y la salida siempre queda después de la llegada.
  const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  const masDias = (valor, n) => { const d = new Date(`${valor}T12:00:00`); d.setDate(d.getDate() + n); return iso(d); };
  $$('[data-date-search]').forEach(form => {
    const [llegada, salida] = $$('input[type="date"]', form);
    llegada.min = iso(new Date());
    salida.min = masDias(llegada.min, 1);
    llegada.addEventListener('change', () => {
      if (!llegada.value) return;
      salida.min = masDias(llegada.value, 1);
      if (!salida.value || salida.value <= llegada.value) salida.value = salida.min;
    });
    [llegada, salida].forEach(campo => campo.addEventListener('click', () => { try { campo.showPicker(); } catch { /* el navegador abre el suyo */ } }));
  });

  // Carruseles horizontales con controles y teclado nativo.
  $$('[data-scroll-target]').forEach(btn => btn.addEventListener('click', () => {
    const track = document.getElementById(btn.dataset.scrollTarget); if (!track) return;
    track.scrollBy({ left: (btn.dataset.direction === 'prev' ? -1 : 1) * track.clientWidth * .78, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  }));

  // Visor de fotografías: se pasa de una a otra con las flechas, el teclado o deslizando.
  const fotos = $$('[data-lightbox]');
  let visor = null, actual = 0, origen = null;
  const mostrar = n => {
    actual = (n + fotos.length) % fotos.length;
    const el = fotos[actual], img = $('img', visor);
    img.src = el.dataset.lightbox; img.alt = $('img', el)?.alt || el.dataset.slotTitulo || 'Fotografía del hotel';
  };
  const cerrarVisor = () => { if (visor?.open) visor.close(); };
  function abrirVisor(n) {
    if (!visor) {
      visor = document.createElement('dialog');
      visor.className = 'photo-viewer'; visor.setAttribute('aria-label', 'Fotografías del hotel');
      visor.innerHTML = `<button type="button" class="pv-close" aria-label="Cerrar">${ICONO_CERRAR}</button><button type="button" class="pv-prev" aria-label="Foto anterior">${icono('icono', '<path d="m15 18-6-6 6-6"/>')}</button><img alt=""><button type="button" class="pv-next" aria-label="Foto siguiente">${icono('icono', '<path d="m9 18 6-6-6-6"/>')}</button>`;
      document.body.appendChild(visor);
      $('.pv-close', visor).addEventListener('click', cerrarVisor);
      $('.pv-prev', visor).addEventListener('click', () => mostrar(actual - 1));
      $('.pv-next', visor).addEventListener('click', () => mostrar(actual + 1));
      visor.addEventListener('click', e => { if (e.target === visor) cerrarVisor(); });
      visor.addEventListener('keydown', e => { if (e.key === 'ArrowLeft') mostrar(actual - 1); if (e.key === 'ArrowRight') mostrar(actual + 1); });
      visor.addEventListener('close', () => { document.body.classList.remove('modal-open'); origen?.focus({ preventScroll: true }); });
      let x0 = null;
      visor.addEventListener('touchstart', e => { x0 = e.touches.length === 1 ? e.touches[0].clientX : null; }, { passive: true });
      visor.addEventListener('touchend', e => { if (x0 === null) return; const d = e.changedTouches[0].clientX - x0; if (Math.abs(d) > 45) mostrar(actual + (d < 0 ? 1 : -1)); x0 = null; });
    }
    origen = fotos[n]; mostrar(n); visor.showModal(); document.body.classList.add('modal-open');
  }
  fotos.forEach((el, n) => {
    if (el.tagName !== 'BUTTON') {
      el.setAttribute('role', 'button'); el.tabIndex = 0;
      el.setAttribute('aria-label', `Ampliar foto: ${$('img', el)?.alt || el.dataset.slotTitulo || 'hotel'}`);
      el.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); abrirVisor(n); } });
    }
    el.addEventListener('click', () => abrirVisor(n));
  });

  // Precios de temporada: la columna navideña desaparece después del 31/01/2027.
  const end = cfg.holidayPeriod?.end;
  if (end && new Date(`${end}T23:59:59`) < new Date()) $$('[data-holiday-column]').forEach(el => el.remove());


  // Marca rutas activas del menú.
  const path = location.pathname.replace(/\/$/, '') || '/';
  $$('[data-nav-path]').forEach(a => { if (a.dataset.navPath.replace(/\/$/, '') === path) a.setAttribute('aria-current', 'page'); });
})();
