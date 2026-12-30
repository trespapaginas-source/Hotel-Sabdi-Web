(() => {
  "use strict";

  const CONFIG = window.ZABDI_CABANA_CONFIG;
  if (!CONFIG || !document.body.matches("[data-cabin-page]")) return;

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));
  const pad = (value) => String(value).padStart(2, "0");
  const toISO = (date) => `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`;
  const fromISO = (value) => {
    const [year, month, day] = value.split("-").map(Number);
    return new Date(year, month - 1, day, 12, 0, 0);
  };
  const addDays = (date, amount) => {
    const result = new Date(date);
    result.setDate(result.getDate() + amount);
    return result;
  };
  const addMonths = (date, amount) => {
    const result = new Date(date.getFullYear(), date.getMonth() + amount, 1, 12);
    return result;
  };
  const formatDate = (iso, options = { day: "numeric", month: "long", year: "numeric" }) =>
    new Intl.DateTimeFormat("es-CO", options).format(fromISO(iso));
  const currency = (value) => new Intl.NumberFormat("es-CO", {
    style: "currency", currency: "COP", maximumFractionDigits: 0
  }).format(value);
  const compactPrice = (value, mode) => {
    if (mode === "daypass" && value < 1000000) return `${Math.round(value / 1000)}<i> mil</i>`;
    return `$${(value / 1000000).toLocaleString("es-CO", { minimumFractionDigits: 1, maximumFractionDigits: 1 })}M`;
  };
  const seasonFor = (iso) => CONFIG.rates.lowMonths.includes(fromISO(iso).getMonth() + 1) ? "low" : "high";
  const stayRate = (iso, guests) => {
    const set = guests <= 10 ? CONFIG.rates.stay.smallGroup : CONFIG.rates.stay.largeGroup;
    return set[seasonFor(iso)];
  };
  const daypassRate = (iso, guests) => {
    const range = CONFIG.rates.daypass.find((item) => guests >= item.min && guests <= item.max);
    return range ? range[seasonFor(iso)] : null;
  };
  const whatsappURL = (message) => `https://wa.me/${CONFIG.whatsapp}?text=${encodeURIComponent(message)}`;
  const todayISO = toISO(new Date());

  /* Menú móvil, cabecera translúcida y aparición suave de secciones. */
  const header = $("[data-cabin-header]");
  const menuButton = $("[data-menu-toggle]");
  const mobileNav = $("#cabin-mobile-nav");
  if (menuButton && mobileNav) {
    menuButton.addEventListener("click", () => {
      const open = menuButton.getAttribute("aria-expanded") === "true";
      menuButton.setAttribute("aria-expanded", String(!open));
      menuButton.setAttribute("aria-label", open ? "Abrir menú" : "Cerrar menú");
      mobileNav.hidden = open;
    });
    $$('a', mobileNav).forEach((link) => link.addEventListener("click", () => {
      mobileNav.hidden = true;
      menuButton.setAttribute("aria-expanded", "false");
      menuButton.setAttribute("aria-label", "Abrir menú");
    }));
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && mobileNav && !mobileNav.hidden) {
        mobileNav.hidden = true;
        menuButton.setAttribute("aria-expanded", "false");
        menuButton.focus();
      }
    });
  }
  const updateHeader = () => header?.classList.toggle("is-scrolled", window.scrollY > 16);
  updateHeader();
  window.addEventListener("scroll", updateHeader, { passive: true });

  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  /* Secciones expansibles en escritorio; en móvil permanecen como carrusel táctil. */
  $$('[data-expanding-panels]').forEach((container) => {
    const panels = $$('[data-mode-panel]', container);
    const activate = (panel) => {
      panels.forEach((item) => {
        const active = item === panel;
        item.classList.toggle("is-active", active);
      });
    };
    panels.forEach((panel) => {
      panel.addEventListener("mouseenter", () => {
        if (window.matchMedia("(min-width: 701px)").matches) activate(panel);
      });
      panel.addEventListener("focusin", () => activate(panel));
    });
  });

  /* Video de fondo: se pide al acercarse, se pausa al salir de pantalla y con movimiento reducido queda la imagen fija. */
  $$('[data-video-bg]').forEach((video) => {
    const sufijo = matchMedia("(max-width: 700px)").matches ? "Movil" : "";
    /* La portada solo tiene video para celular: en pantallas grandes queda la foto. */
    if (!video.dataset[`src${sufijo}`]) { video.remove(); return; }
    video.muted = true;
    const poster = video.dataset[`poster${sufijo}`];
    /* La imagen fija del video también espera a que la persona se acerque. */
    if (poster && "IntersectionObserver" in window) {
      const cerca = new IntersectionObserver(([entry]) => {
        if (entry.isIntersecting) { video.poster = poster; cerca.disconnect(); }
      }, { rootMargin: "1200px 0px" });
      cerca.observe(video);
    } else if (poster) video.poster = poster;
    video.addEventListener("playing", () => video.classList.add("is-playing"), { once: true });
    if (reducedMotion || !("IntersectionObserver" in window)) return;
    const vigilarVideo = () => new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) { video.pause(); return; }
        if (!video.src) video.src = video.dataset[`src${sufijo}`];
        video.play().catch(() => {});
      });
    }, { rootMargin: "250px 0px" }).observe(video);
    /* El de la portada empieza cuando la página terminó de abrir; mientras tanto se ve su primer cuadro. */
    if (document.readyState === "complete") vigilarVideo();
    else window.addEventListener("load", vigilarVideo, { once: true });
  });

  /* Sustitución de fotografía por archivo local; si no está, el patrón editorial evita un icono roto.
     En celular se usa el recorte vertical cuando existe (data-photo-slot-movil). La versión del archivo
     (data-photo-version) obliga al navegador a volver a pedir la foto si se reemplaza. */
  $$('[data-photo-slot]').forEach((slot) => {
    const movil = matchMedia("(max-width: 700px)").matches && slot.hasAttribute("data-photo-slot-movil");
    const file = slot.getAttribute(movil ? "data-photo-slot-movil" : "data-photo-slot");
    const version = slot.getAttribute(movil ? "data-photo-version-movil" : "data-photo-version");
    const label = slot.getAttribute("data-photo-label") || "Fotografía de la Cabaña ZABDI";
    const image = new Image();
    image.alt = label;
    image.decoding = "async";
    image.loading = "lazy";
    if (slot.dataset.photoMini) {
      image.sizes = "(max-width: 700px) 46vw, 42vw";
      image.srcset = `${slot.dataset.photoMini} 700w, /assets/images/cabana/${file}${version ? `?v=${version}` : ""} ${slot.dataset.photoAncho}w`;
    }
    image.src = `/assets/images/cabana/${file}${version ? `?v=${version}` : ""}`;
    /* La foto va al espacio desde el principio (oculta tras el patrón) para que el navegador la cargue solo cuando se acerque;
       un <img> perezoso fuera del documento nunca llega a pedirse. */
    slot.prepend(image);
    image.addEventListener("load", () => {
      slot.classList.add("has-photo");
      slot.querySelector(".photo-placeholder")?.remove();
    }, { once: true });
    image.addEventListener("error", () => {
      image.remove();
      slot.classList.remove("has-photo");
      if (slot.matches("[data-gallery-item]")) slot.disabled = true;
    }, { once: true });
  });

  /* Visor accesible de galería. Las imágenes ausentes no se pueden abrir. */
  const galleryItems = $$('[data-gallery-item]');
  const lightbox = $("[data-lightbox]");
  const lightboxImage = $("[data-lightbox-image]");
  let lightboxIndex = 0;
  let lastGalleryTrigger = null;
  const openLightbox = (index, trigger) => {
    const available = galleryItems.filter((item) => item.querySelector("img"));
    const target = available[index];
    if (!target || !lightbox || !lightboxImage) return;
    lightboxIndex = index;
    lastGalleryTrigger = trigger;
    lightboxImage.src = target.querySelector("img").src;
    lightboxImage.alt = target.querySelector("img").alt;
    if (lightbox.open) return;
    if (typeof lightbox.showModal === "function") lightbox.showModal();
    else lightbox.setAttribute("open", "");
    $("[data-lightbox-close]", lightbox)?.focus();
  };
  const moveLightbox = (direction) => {
    const available = galleryItems.filter((item) => item.querySelector("img"));
    if (!available.length) return;
    const next = (lightboxIndex + direction + available.length) % available.length;
    openLightbox(next, lastGalleryTrigger);
  };
  galleryItems.forEach((item) => item.addEventListener("click", () => openLightbox(
    galleryItems.filter((node) => node.querySelector("img")).indexOf(item), item
  )));
  $("[data-lightbox-close]")?.addEventListener("click", () => lightbox?.close());
  $("[data-lightbox-prev]")?.addEventListener("click", () => moveLightbox(-1));
  $("[data-lightbox-next]")?.addEventListener("click", () => moveLightbox(1));
  lightbox?.addEventListener("click", (event) => { if (event.target === lightbox) lightbox.close(); });
  lightbox?.addEventListener("keydown", (event) => {
    if (event.key === "ArrowLeft") moveLightbox(-1);
    if (event.key === "ArrowRight") moveLightbox(1);
  });
  let touchStart = null;
  lightbox?.addEventListener("touchstart", (event) => { touchStart = event.touches.length === 1 ? event.touches[0].clientX : null; }, { passive: true });
  lightbox?.addEventListener("touchend", (event) => {
    if (touchStart === null) return;
    const distance = event.changedTouches[0].clientX - touchStart;
    if (Math.abs(distance) > 45) moveLightbox(distance < 0 ? 1 : -1);
    touchStart = null;
  });
  lightbox?.addEventListener("close", () => lastGalleryTrigger?.focus());

  /* Parallax discreto de la fotografía panorámica. Se desactiva en móvil y con movimiento reducido. */
  if (!reducedMotion && window.matchMedia("(min-width: 901px)").matches) {
    const parallax = $$('[data-parallax-section] [data-photo-slot]');
    if (parallax.length) {
      let frame = 0;
      const updateParallax = () => {
        cancelAnimationFrame(frame);
        frame = requestAnimationFrame(() => {
          parallax.forEach((element) => {
            const bounds = element.parentElement.getBoundingClientRect();
            const progress = (window.innerHeight - bounds.top) / (window.innerHeight + bounds.height);
            const offset = Math.max(-18, Math.min(18, (progress - 0.5) * 34));
            const image = element.querySelector("img");
            if (image) image.style.transform = `translate3d(0, ${offset}px, 0) scale(1.07)`;
          });
        });
      };
      window.addEventListener("scroll", updateParallax, { passive: true });
      updateParallax();
    }
  }

  /* El botón de WhatsApp se esconde mientras el calendario está en pantalla, para no tapar los días. */
  const botonWhatsapp = $("[data-whatsapp-flotante]");
  const calendarSection = $(".cabin-booking-section");
  if (botonWhatsapp && calendarSection && "IntersectionObserver" in window) {
    new IntersectionObserver(([entry]) => botonWhatsapp.classList.toggle("is-hidden", entry.isIntersecting), { rootMargin: "-35% 0px -35% 0px" }).observe(calendarSection);
  }

  /* Calendarios de solicitud. Los días ocupados salen de la Function de disponibilidad.
     En localhost esa Function no corre: solo ahí se muestran días de ejemplo, nunca en la página publicada. */
  const monthFormatter = new Intl.DateTimeFormat("es-CO", { month: "long", year: "numeric" });
  const weekdayNames = ["D", "L", "M", "X", "J", "V", "S"];
  const isLocalPreview = ["localhost", "127.0.0.1"].includes(window.location.hostname);
  const exampleDates = () => [5, 6, 12, 13, 20].map((n) => toISO(addDays(new Date(), n)));

  const widgets = $$('[data-booking-widget]');
  widgets.forEach((widget) => initBookingWidget(widget));

  function initBookingWidget(widget) {
    const mode = widget.dataset.bookingMode;
    const monthsRoot = $("[data-calendar-months]", widget);
    const status = $("[data-calendar-status]", widget);
    const help = $("[data-calendar-help]", widget);
    const guests = $("[data-guests]", widget);
    const summary = $("[data-booking-summary]", widget);
    const requestLink = $("[data-request-link]", widget);
    const prev = $("[data-calendar-prev]", widget);
    const next = $("[data-calendar-next]", widget);
    const todayButton = $("[data-calendar-today]", widget);
    const clearButton = $("[data-calendar-clear]", widget);
    if (!monthsRoot || !guests || !summary || !requestLink) return;

    const now = new Date();
    const currentMonth = new Date(now.getFullYear(), now.getMonth(), 1, 12);
    let monthCursor = currentMonth;
    let checkIn = null;
    let checkOut = null;
    let selectedDate = null;
    let hoverDate = null;
    let busyDates = new Set();
    let availabilityReady = false;
    let availabilityFailed = false;
    let availabilityRangeEnd = null;
    let lastFocusedDate = null;

    const mobileView = () => window.matchMedia("(max-width: 700px)").matches;
    const moveMonths = () => mobileView() ? 1 : 2;

    const clearSelection = () => {
      checkIn = null;
      checkOut = null;
      selectedDate = null;
      hoverDate = null;
      render();
    };

    const getGuests = () => Number(guests.value || 1);
    const groupLabel = () => guests.selectedOptions[0].textContent;
    const isPast = (iso) => iso < todayISO;
    const isBusy = (iso) => busyDates.has(iso);
    const rangeHasBusyNight = (start, end) => {
      let cursor = fromISO(start);
      while (toISO(cursor) < end) {
        if (isBusy(toISO(cursor))) return true;
        cursor = addDays(cursor, 1);
      }
      return false;
    };
    const stayNightList = () => {
      if (!checkIn || !checkOut) return [];
      const nights = [];
      let cursor = fromISO(checkIn);
      while (toISO(cursor) < checkOut) {
        const iso = toISO(cursor);
        nights.push({ date: iso, amount: stayRate(iso, getGuests()) });
        cursor = addDays(cursor, 1);
      }
      return nights;
    };
    const setStatus = (message, error = false) => {
      status.textContent = message;
      status.hidden = !message;
      status.classList.toggle("is-error", error);
    };

    // Actualiza la previsualización sin reconstruir el calendario: así el hover
    // no desmonta el botón que está a punto de recibir un clic.
    const updateRangePreview = () => {
      $$('[data-date]', monthsRoot).forEach((button) => {
        const iso = button.dataset.date;
        const active = mode === "stay" && Boolean(checkIn) && !checkOut && Boolean(hoverDate) && iso > checkIn && iso <= hoverDate;
        button.classList.toggle("is-preview", active);
      });
    };

    const calendarMonths = () => {
      const monthCount = 2;
      const fragments = [];
      for (let offset = 0; offset < monthCount; offset++) {
        const month = addMonths(monthCursor, offset);
        const year = month.getFullYear();
        const monthIndex = month.getMonth();
        const first = new Date(year, monthIndex, 1, 12);
        const daysInMonth = new Date(year, monthIndex + 1, 0).getDate();
        const leading = first.getDay();
        let cells = weekdayNames.map((day) => `<span class="cabin-weekday" aria-hidden="true">${day}</span>`).join("");
        for (let empty = 0; empty < leading; empty++) cells += '<span class="cabin-calendar-day is-empty" aria-hidden="true"></span>';
        for (let day = 1; day <= daysInMonth; day++) {
          const date = new Date(year, monthIndex, day, 12);
          const iso = toISO(date);
          const occupied = isBusy(iso);
          // El día en que entra otro grupo sirve como salida: se sale a las 12:00 y se entra a la 1:30 p. m.
          const checkoutOnly = occupied && mode === "stay" && Boolean(checkIn) && iso > checkIn
            && (checkOut ? iso === checkOut : !rangeHasBusyNight(checkIn, iso));
          const busy = occupied && !checkoutOnly;
          const past = isPast(iso);
          const selected = mode === "stay" ? iso === checkIn || iso === checkOut : iso === selectedDate;
          const inRange = mode === "stay" && checkIn && checkOut && iso > checkIn && iso < checkOut;
          const previewRange = mode === "stay" && checkIn && !checkOut && hoverDate && iso > checkIn && iso <= hoverDate;
          const beyondHorizon = availabilityRangeEnd && iso >= availabilityRangeEnd;
          const disabled = past || beyondHorizon || availabilityFailed || !availabilityReady || busy;
          let amount = null;
          if (!occupied && !past && !availabilityFailed && availabilityReady) {
            if (mode === "stay") amount = stayRate(iso, getGuests());
            if (mode === "daypass") amount = daypassRate(iso, getGuests());
          }
          const classes = ["cabin-calendar-day", busy ? "is-blocked" : "", selected ? "is-selected" : "", inRange ? "is-in-range" : "", previewRange ? "is-preview" : "", iso === todayISO ? "is-today" : ""].filter(Boolean).join(" ");
          const priceLabel = amount ? `<span class="day-price">${compactPrice(amount, mode)}</span>` : "";
          const accessibleState = past ? "fecha anterior no seleccionable"
            : beyondHorizon ? "fuera del periodo consultado"
            : busy ? "ocupado, no seleccionable"
            : checkoutOnly ? "disponible solo como día de salida"
            : "disponible para consultar";
          cells += `<button class="${classes}" type="button" data-date="${iso}" data-busy="${busy}" ${disabled ? "disabled" : ""} aria-label="${day} de ${monthFormatter.format(month)}, ${accessibleState}${amount ? `, tarifa referencial ${currency(amount)}` : ""}" aria-pressed="${selected ? "true" : "false"}"><span class="day-number">${day}</span>${priceLabel}</button>`;
        }
        fragments.push(`<section class="cabin-month-view" aria-label="${monthFormatter.format(month)}"><div class="cabin-month-title">${monthFormatter.format(month)}</div><div class="cabin-month-grid">${cells}</div></section>`);
      }
      monthsRoot.innerHTML = fragments.join("");
      $$('[data-date]', monthsRoot).forEach((button) => {
        button.addEventListener("click", () => selectDate(button.dataset.date));
        button.addEventListener("mouseenter", () => {
          if (mode === "stay" && checkIn && !checkOut && button.dataset.date > checkIn) {
            hoverDate = button.dataset.date;
            updateRangePreview();
          }
        });
        button.addEventListener("mouseleave", () => {
          if (hoverDate === button.dataset.date) {
            hoverDate = null;
            updateRangePreview();
          }
        });
        button.addEventListener("keydown", handleCalendarKeydown);
      });
      const dateButtons = $$('[data-date]', monthsRoot);
      dateButtons.forEach((button) => { button.tabIndex = -1; });
      const focusTarget = lastFocusedDate && $(`[data-date="${lastFocusedDate}"]`, monthsRoot);
      if (focusTarget && !focusTarget.disabled) focusTarget.tabIndex = 0;
      else {
        const firstEnabled = $('[data-date]:not(:disabled)', monthsRoot);
        if (firstEnabled) firstEnabled.tabIndex = 0;
      }
    };

    function handleCalendarKeydown(event) {
      const current = fromISO(event.currentTarget.dataset.date);
      let target = new Date(current);
      let step = 1;
      if (event.key === "ArrowLeft") { target = addDays(target, -1); step = -1; }
      else if (event.key === "ArrowRight") { target = addDays(target, 1); step = 1; }
      else if (event.key === "ArrowUp") { target = addDays(target, -7); step = -1; }
      else if (event.key === "ArrowDown") { target = addDays(target, 7); step = 1; }
      else if (event.key === "Home") { target = addDays(target, -target.getDay()); step = 1; }
      else if (event.key === "End") { target = addDays(target, 6 - target.getDay()); step = -1; }
      else if (event.key === "PageUp" || event.key === "PageDown") {
        const direction = event.key === "PageUp" ? -1 : 1;
        const month = addMonths(target, direction);
        const finalDay = new Date(month.getFullYear(), month.getMonth() + 1, 0).getDate();
        target = new Date(month.getFullYear(), month.getMonth(), Math.min(current.getDate(), finalDay), 12);
        step = 1;
      } else return;

      event.preventDefault();
      for (let attempt = 0; attempt < 62; attempt++) {
        const targetIso = toISO(target);
        const monthOffset = (target.getFullYear() - monthCursor.getFullYear()) * 12 + target.getMonth() - monthCursor.getMonth();
        if (monthOffset < 0 || monthOffset > (mobileView() ? 0 : 1)) {
          monthCursor = new Date(target.getFullYear(), target.getMonth(), 1, 12);
          render();
        }
        const targetButton = $(`[data-date="${targetIso}"]`, monthsRoot);
        if (targetButton && !targetButton.disabled) {
          lastFocusedDate = targetIso;
          $$('[data-date]', monthsRoot).forEach((button) => { button.tabIndex = -1; });
          targetButton.tabIndex = 0;
          targetButton.focus();
          return;
        }
        target = addDays(target, step);
      }
    }

    function selectDate(iso) {
      if (mode === "stay") {
        if (!checkIn || checkOut || iso <= checkIn) {
          if (isBusy(iso) || isPast(iso)) {
            help.textContent = "Ese día está ocupado. Selecciona otra fecha de llegada.";
            return;
          }
          checkIn = iso;
          checkOut = null;
          hoverDate = null;
          help.textContent = "Ahora selecciona la fecha de salida.";
        } else {
          if (rangeHasBusyNight(checkIn, iso)) {
            help.textContent = "En esas fechas hay una noche ocupada. Selecciona una salida anterior o cambia la llegada.";
            return;
          }
          checkOut = iso;
          hoverDate = null;
          help.textContent = "Revisa el total y envía tu consulta. Para cambiar las fechas, selecciona otro día de llegada.";
        }
      } else {
        if (isBusy(iso) || isPast(iso)) return;
        selectedDate = iso;
      }
      lastFocusedDate = iso;
      render();
      const selectedButton = $(`[data-date="${iso}"]`, monthsRoot);
      selectedButton?.focus({ preventScroll: true });
    }

    function buildRequestMessage() {
      const count = getGuests();
      if (mode === "event") {
        return [
          "Hola, quiero cotizar un evento en la Cabaña Zabdi.",
          "",
          `*Tipo de evento:* ${$("[data-event-kind]", widget)?.value || "Por definir"}`,
          `*Fecha:* ${formatDate(selectedDate)}`,
          `*Asistentes:* hasta ${count} personas`,
          "",
          "¿Está disponible y qué precio tendría?"
        ].join("\n");
      }
      if (mode === "daypass") {
        const amount = daypassRate(selectedDate, count);
        return [
          "Hola, quiero pasar el día en la Cabaña Zabdi.",
          "",
          `*Fecha:* ${formatDate(selectedDate)}`,
          `*Grupo:* ${groupLabel().toLowerCase()}`,
          `*Valor:* ${amount ? currency(amount) : "por cotizar"}`,
          "",
          "¿Está disponible y qué debo hacer para reservar?"
        ].join("\n");
      }
      const nights = stayNightList();
      return [
        "Hola, quiero hospedarme en la Cabaña Zabdi.",
        "",
        `*Llegada:* ${formatDate(checkIn)}`,
        `*Salida:* ${formatDate(checkOut)}`,
        `*Noches:* ${nights.length}`,
        `*Personas:* ${count}`,
        `*Total:* ${currency(nights.reduce((sum, night) => sum + night.amount, 0))}`,
        "",
        "¿Está disponible y qué debo hacer para reservar?"
      ].join("\n");
    }

    function renderSummary() {
      const count = getGuests();
      requestLink.classList.add("is-disabled");
      requestLink.setAttribute("aria-disabled", "true");
      requestLink.href = `https://wa.me/${CONFIG.whatsapp}`;
      const label = $("[data-request-label]", widget);
      if (mode === "stay") {
        const day = (iso) => iso
          ? `<strong>${formatDate(iso, { weekday: "short", day: "numeric", month: "short" }).replace(/\./g, "").replace(",", "").replace(" de ", " ")}</strong>`
          : '<strong class="is-pending">Por elegir</strong>';
        summary.innerHTML = `<div class="cabin-booking-pair"><div><span>Llegada</span>${day(checkIn)}</div><div><span>Salida</span>${day(checkOut)}</div></div>`;
        label.textContent = !checkIn ? "Elige la llegada" : !checkOut ? "Elige la salida" : "Consultar por WhatsApp";
        if (!checkIn || !checkOut) return;
        const nights = stayNightList();
        const total = nights.reduce((sum, night) => sum + night.amount, 0);
        const groups = new Map();
        nights.forEach((night) => groups.set(night.amount, (groups.get(night.amount) || 0) + 1));
        const detail = [...groups].map(([amount, n]) => `${n} ${n === 1 ? "noche" : "noches"} a ${currency(amount)}`).join("<br>");
        summary.innerHTML += `<span>Total para todo el grupo</span><strong class="is-total">${currency(total)}</strong><small>${detail}</small><small>Anticipo para reservar: ${currency(total * CONFIG.rates.advanceRate)}. Depósito de garantía: ${currency(CONFIG.rates.deposit)}, se devuelve después de la salida.</small>`;
        requestLink.href = whatsappURL(buildRequestMessage());
        requestLink.classList.remove("is-disabled");
        requestLink.setAttribute("aria-disabled", "false");
      } else {
        const amount = mode === "daypass" && selectedDate ? daypassRate(selectedDate, count) : null;
        const quote = mode === "event" || count > 50;
        summary.innerHTML = selectedDate
          ? `<span>Fecha</span><strong>${formatDate(selectedDate)}</strong>`
          : "<span>Fecha</span><strong class=\"is-pending\">Elígela en el calendario</strong>";
        if (mode === "daypass" && selectedDate) {
          summary.innerHTML += amount
            ? `<span>Tarifa para todo el grupo</span><strong class="is-total">${currency(amount)}</strong><small>De 8:00 a. m. a 5:00 p. m. Se reserva con el 50 % de anticipo.</small>`
            : "<small>Para grupos de más de 50 personas preparamos una cotización.</small>";
        }
        if (label) label.textContent = !selectedDate ? "Elige una fecha" : quote ? "Solicitar cotización" : "Consultar por WhatsApp";
        if (!selectedDate) return;
        requestLink.href = whatsappURL(buildRequestMessage());
        requestLink.classList.remove("is-disabled");
        requestLink.setAttribute("aria-disabled", "false");
      }
    }

    function render() {
      calendarMonths();
      renderSummary();
      // No hay nada que consultar antes del mes actual.
      if (prev) prev.disabled = monthCursor <= currentMonth;
      if (clearButton) clearButton.disabled = !(checkIn || checkOut || selectedDate);
      if (mode === "stay" && !checkIn) help.textContent = "Selecciona la fecha de llegada y después la de salida.";
      if (mode !== "stay" && !selectedDate) help.textContent = mode === "daypass" ? "Selecciona el día de tu visita. Los días tachados están ocupados." : "Selecciona la fecha de tu evento. Los días tachados están ocupados.";
    }

    prev?.addEventListener("click", () => {
      const target = addMonths(monthCursor, -moveMonths());
      monthCursor = target < currentMonth ? currentMonth : target;
      render();
    });
    next?.addEventListener("click", () => { monthCursor = addMonths(monthCursor, moveMonths()); render(); });
    todayButton?.addEventListener("click", () => { monthCursor = new Date(now.getFullYear(), now.getMonth(), 1, 12); render(); });
    clearButton?.addEventListener("click", clearSelection);
    guests.addEventListener("change", render);
    const eventKind = $("[data-event-kind]", widget);
    eventKind?.addEventListener("change", renderSummary);
    /* «¿Qué vas a celebrar?»: al escoger una opción, el formulario ya queda con ese tipo de evento. */
    if (eventKind) $$('[data-event-pick]').forEach((link) => link.addEventListener("click", () => {
      eventKind.value = link.dataset.eventPick;
      renderSummary();
    }));

    setStatus("Consultando fechas…");
    render();
    fetchAvailability().catch((error) => {
      if (isLocalPreview) return exampleDates();
      throw error;
    }).then((dates) => {
      busyDates = new Set(dates);
      availabilityRangeEnd = toISO(addMonths(new Date(now.getFullYear(), now.getMonth(), 1, 12), 14));
      availabilityReady = true;
      setStatus("");
      render();
    }).catch(() => {
      availabilityFailed = true;
      setStatus("No pudimos consultar las fechas. Escríbenos por WhatsApp para confirmarlas.", true);
      render();
    });

    async function fetchAvailability() {
      const start = toISO(new Date(now.getFullYear(), now.getMonth(), 1, 12));
      const endDate = addMonths(new Date(now.getFullYear(), now.getMonth(), 1, 12), 14);
      const response = await fetch(`${CONFIG.availability.endpoint}?from=${start}&to=${toISO(endDate)}`, { headers: { Accept: "application/json" }, cache: "no-store" });
      if (!response.ok) throw new Error("Calendar endpoint unavailable");
      const data = await response.json();
      if (!data || data.configured !== true || !Array.isArray(data.occupiedDates)) throw new Error("Calendar not configured");
      return data.occupiedDates.filter((date) => /^\d{4}-\d{2}-\d{2}$/.test(date));
    }
  }
})();
