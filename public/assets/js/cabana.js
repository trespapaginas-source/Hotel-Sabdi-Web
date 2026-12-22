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
    if (mode === "daypass") return `$${Math.round(value / 1000)}k`;
    return `$${(value / 1000000).toLocaleString("es-CO", { minimumFractionDigits: 1, maximumFractionDigits: 1 })} M`;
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
  if (!reducedMotion && "IntersectionObserver" in window) {
    document.documentElement.classList.add("js-reveal");
    const revealObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12, rootMargin: "0px 0px -30px 0px" });
    $$('[data-reveal]').forEach((element) => revealObserver.observe(element));
  }

  /* Secciones expansibles en escritorio; en móvil permanecen como carrusel táctil. */
  $$('[data-expanding-panels]').forEach((container) => {
    const panels = $$('[data-mode-panel]', container);
    const activate = (panel) => {
      panels.forEach((item) => {
        const active = item === panel;
        item.classList.toggle("is-active", active);
        item.setAttribute("aria-expanded", String(active));
      });
    };
    panels.forEach((panel) => {
      panel.addEventListener("mouseenter", () => {
        if (window.matchMedia("(min-width: 701px)").matches) activate(panel);
      });
      panel.addEventListener("focus", () => activate(panel));
      panel.addEventListener("click", (event) => {
        if (!event.target.closest("a")) activate(panel);
      });
      panel.addEventListener("keydown", (event) => {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          activate(panel);
        }
      });
    });
  });

  /* Sustitución de fotografía por archivo local; si no está, el patrón editorial evita un icono roto. */
  $$('[data-photo-slot]').forEach((slot) => {
    const file = slot.getAttribute("data-photo-slot");
    const label = slot.getAttribute("data-photo-label") || "Fotografía de Cabaña Zabdi";
    const image = new Image();
    image.alt = label;
    image.decoding = "async";
    image.loading = slot.classList.contains("cabin-hero-media") ? "eager" : "lazy";
    image.src = `/assets/images/cabana/${file}`;
    image.addEventListener("load", () => {
      slot.classList.add("has-photo");
      slot.querySelector(".photo-placeholder")?.remove();
      slot.prepend(image);
    }, { once: true });
    image.addEventListener("error", () => {
      slot.classList.remove("has-photo");
      if (slot.matches("[data-gallery-item]")) slot.disabled = true;
    }, { once: true });
  });

  /* Filtros y visor accesible de galería. Las imágenes ausentes no se pueden abrir. */
  const galleryItems = $$('[data-gallery-item]');
  $$('[data-gallery-filter]').forEach((button) => {
    button.addEventListener("click", () => {
      const filter = button.dataset.galleryFilter;
      $$('[data-gallery-filter]').forEach((item) => item.setAttribute("aria-pressed", String(item === button)));
      galleryItems.forEach((item) => { item.hidden = filter !== "all" && item.dataset.category !== filter; });
    });
  });
  const lightbox = $("[data-lightbox]");
  const lightboxImage = $("[data-lightbox-image]");
  const lightboxCaption = $("[data-lightbox-caption]");
  let lightboxIndex = 0;
  let lastGalleryTrigger = null;
  const openLightbox = (index, trigger) => {
    const available = galleryItems.filter((item) => !item.hidden && item.querySelector("img"));
    const target = available[index];
    if (!target || !lightbox || !lightboxImage) return;
    lightboxIndex = index;
    lastGalleryTrigger = trigger;
    lightboxImage.src = target.querySelector("img").src;
    lightboxImage.alt = target.querySelector("img").alt;
    lightboxCaption.textContent = target.querySelector(".gallery-item-caption strong")?.textContent || "Cabaña Zabdi";
    if (typeof lightbox.showModal === "function") lightbox.showModal();
    else lightbox.setAttribute("open", "");
    $("[data-lightbox-close]", lightbox)?.focus();
  };
  const moveLightbox = (direction) => {
    const available = galleryItems.filter((item) => !item.hidden && item.querySelector("img"));
    if (!available.length) return;
    const next = (lightboxIndex + direction + available.length) % available.length;
    openLightbox(next, lastGalleryTrigger);
  };
  galleryItems.forEach((item) => item.addEventListener("click", () => openLightbox(
    galleryItems.filter((node) => !node.hidden && node.querySelector("img")).indexOf(item), item
  )));
  $("[data-lightbox-close]")?.addEventListener("click", () => lightbox?.close());
  $("[data-lightbox-prev]")?.addEventListener("click", () => moveLightbox(-1));
  $("[data-lightbox-next]")?.addEventListener("click", () => moveLightbox(1));
  lightbox?.addEventListener("click", (event) => { if (event.target === lightbox) lightbox.close(); });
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

  /* Calendarios de solicitud. En modo demo las fechas son ilustrativas, no disponibilidad real. */
  const monthFormatter = new Intl.DateTimeFormat("es-CO", { month: "long", year: "numeric" });
  const weekdayNames = ["D", "L", "M", "X", "J", "V", "S"];
  const demoBlockedDates = (() => {
    const base = new Date();
    const values = [5, 6, 12, 13, 20].map((n) => toISO(addDays(base, n)));
    return new Set(values);
  })();

  const widgets = $$('[data-booking-widget]');
  widgets.forEach((widget) => initBookingWidget(widget));

  function initBookingWidget(widget) {
    const mode = widget.dataset.bookingMode;
    const monthsRoot = $("[data-calendar-months]", widget);
    const status = $("[data-calendar-status]", widget);
    const help = $("[data-calendar-help]", widget);
    const guests = $("[data-guests]", widget);
    const summary = $("[data-booking-summary]", widget);
    const summaryTitle = $("[data-summary-title]", widget);
    const requestLink = $("[data-request-link]", widget);
    const prev = $("[data-calendar-prev]", widget);
    const next = $("[data-calendar-next]", widget);
    const todayButton = $("[data-calendar-today]", widget);
    const clearButton = $("[data-calendar-clear]", widget);
    if (!monthsRoot || !guests || !summary || !requestLink) return;

    const now = new Date();
    let monthCursor = new Date(now.getFullYear(), now.getMonth(), 1, 12);
    let checkIn = null;
    let checkOut = null;
    let selectedDate = null;
    let hoverDate = null;
    let busyDates = new Set();
    let availabilityReady = CONFIG.availability.mode === "demo";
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
          const busy = isBusy(iso);
          const past = isPast(iso);
          const selected = mode === "stay" ? iso === checkIn || iso === checkOut : iso === selectedDate;
          const inRange = mode === "stay" && checkIn && checkOut && iso > checkIn && iso < checkOut;
          const previewRange = mode === "stay" && checkIn && !checkOut && hoverDate && iso > checkIn && iso <= hoverDate;
          const beyondHorizon = CONFIG.availability.mode === "api" && availabilityRangeEnd && iso >= availabilityRangeEnd;
          const disabled = past || beyondHorizon || availabilityFailed || !availabilityReady || busy;
          let amount = null;
          if (!busy && !past && !availabilityFailed && availabilityReady) {
            if (mode === "stay") amount = stayRate(iso, getGuests());
            if (mode === "daypass") amount = daypassRate(iso, getGuests());
          }
          const classes = ["cabin-calendar-day", busy ? "is-blocked" : "", selected ? "is-selected" : "", inRange ? "is-in-range" : "", previewRange ? "is-preview" : "", iso === todayISO ? "is-today" : ""].filter(Boolean).join(" ");
          const priceLabel = amount ? `<span class="day-price">${compactPrice(amount, mode)}</span>` : "";
          const accessibleState = past ? "fecha anterior no seleccionable"
            : beyondHorizon ? "fuera del periodo consultado"
            : busy ? "ocupado, no seleccionable"
            : (CONFIG.availability.mode === "demo" ? "fecha ilustrativa, confirma por WhatsApp" : "sin bloqueo en la fuente consultada");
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
            help.textContent = "Elige una fecha de entrada que no esté bloqueada.";
            return;
          }
          checkIn = iso;
          checkOut = null;
          hoverDate = null;
          help.textContent = "Ahora selecciona la fecha de salida. La salida puede coincidir con la entrada de otra reserva.";
        } else {
          if (rangeHasBusyNight(checkIn, iso)) {
            help.textContent = "Ese rango incluye una noche ocupada. Selecciona otra salida o una nueva entrada.";
            return;
          }
          checkOut = iso;
          hoverDate = null;
          help.textContent = "Fechas seleccionadas. Revisa el cálculo y envía tu solicitud para confirmar la disponibilidad.";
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
      const isDemo = CONFIG.availability.mode === "demo";
      const modeLabel = mode === "stay" ? "Alojamiento" : mode === "daypass" ? "Pasadía" : "Evento";
      const lines = [
        `Hola, quiero consultar ${modeLabel.toLowerCase()} en Cabaña ZABDI, Salinas del Rey.`,
        `Personas: ${mode === "daypass" && count > 50 ? "más de 50 (cotización)" : `${count} ${count === 1 ? "persona" : "personas"}`}.`
      ];
      if (mode === "stay" && checkIn && checkOut) {
        lines.push(`Entrada: ${formatDate(checkIn)} (2:00 p. m.).`);
        lines.push(`Salida: ${formatDate(checkOut)} (12:00 p. m.).`);
        lines.push(`Noches: ${stayNightList().length}.`);
        lines.push(`Total referencial: ${currency(stayNightList().reduce((sum, night) => sum + night.amount, 0))}.`);
      }
      if (mode === "daypass" && selectedDate) {
        lines.push(`Fecha propuesta: ${formatDate(selectedDate)}.`);
        const amount = daypassRate(selectedDate, count);
        lines.push(amount ? `Tarifa referencial del grupo: ${currency(amount)}.` : "Grupo superior a 50 personas: solicito cotización personalizada.");
      }
      if (mode === "event" && selectedDate) {
        lines.push(`Fecha propuesta: ${formatDate(selectedDate)}.`);
        lines.push(`Tipo de evento: ${$("[data-event-kind]", widget)?.value || "Por definir"}.`);
        lines.push("Solicito una cotización personalizada y confirmación de condiciones.");
      }
      lines.push(isDemo ? "Nota: el calendario está en modo demostración. Por favor confirmar disponibilidad real." : "Entiendo que esta solicitud no confirma ni bloquea la fecha.");
      return lines.join("\n");
    }

    function renderSummary() {
      const count = getGuests();
      requestLink.classList.add("is-disabled");
      requestLink.setAttribute("aria-disabled", "true");
      requestLink.href = `https://wa.me/${CONFIG.whatsapp}`;
      if (mode === "stay") {
        summaryTitle.textContent = checkOut ? "Resumen de estadía" : checkIn ? "Completa la salida" : "Selecciona las fechas";
        if (!checkIn) {
          summary.innerHTML = '<p class="cabin-summary-empty">Selecciona la fecha de entrada y la fecha de salida para calcular el valor por noche.</p>';
          return;
        }
        const nights = stayNightList();
        if (!checkOut) {
          summary.innerHTML = `<div class="cabin-summary-lines"><div class="cabin-summary-line"><span>Entrada</span><strong>${formatDate(checkIn)}</strong></div><div class="cabin-summary-line"><span>Personas</span><strong>${count} ${count === 1 ? "persona" : "personas"}</strong></div></div><p class="cabin-summary-caption">Ahora selecciona la fecha de salida para obtener el total de la estadía.</p>`;
          return;
        }
        const total = nights.reduce((sum, night) => sum + night.amount, 0);
        const breakdown = nights.length > 1 && new Set(nights.map((night) => night.amount)).size > 1
          ? nights.map((night) => `<div class="cabin-summary-line"><span>${formatDate(night.date, { day: "numeric", month: "short" })}</span><strong>${currency(night.amount)}</strong></div>`).join("")
          : `<div class="cabin-summary-line"><span>${nights.length} ${nights.length === 1 ? "noche" : "noches"}</span><strong>${currency(total)}</strong></div>`;
        summary.innerHTML = `<div class="cabin-summary-lines"><div class="cabin-summary-line"><span>Entrada</span><strong>${formatDate(checkIn)}</strong></div><div class="cabin-summary-line"><span>Salida</span><strong>${formatDate(checkOut)}</strong></div><div class="cabin-summary-line"><span>Personas</span><strong>${count} ${count === 1 ? "persona" : "personas"}</strong></div><hr class="cabin-summary-divider">${breakdown}<hr class="cabin-summary-divider"><div class="cabin-summary-line"><span>Total de estadía</span><strong>${currency(total)}</strong></div></div><p class="cabin-summary-total">${currency(total)}</p><p class="cabin-summary-caption">Anticipo del 50%: ${currency(total * CONFIG.rates.advanceRate)}.<br>Depósito de garantía: ${currency(CONFIG.rates.deposit)}.<br>Check-in 2:00 p. m. · Check-out 12:00 p. m.</p>`;
        requestLink.href = whatsappURL(buildRequestMessage());
        requestLink.classList.remove("is-disabled");
        requestLink.setAttribute("aria-disabled", "false");
      } else if (mode === "daypass") {
        summaryTitle.textContent = selectedDate ? "Resumen de pasadía" : "Selecciona un día";
        if (!selectedDate) {
          summary.innerHTML = '<p class="cabin-summary-empty">Selecciona una fecha para consultar la tarifa correspondiente a tu grupo.</p>';
          return;
        }
        const amount = daypassRate(selectedDate, count);
        if (amount === null) {
          summary.innerHTML = `<div class="cabin-summary-lines"><div class="cabin-summary-line"><span>Fecha</span><strong>${formatDate(selectedDate)}</strong></div><div class="cabin-summary-line"><span>Personas</span><strong>${count > 50 ? "Más de 50 personas" : `${count} ${count === 1 ? "persona" : "personas"}`}</strong></div></div><p class="cabin-summary-total">Cotización directa</p><p class="cabin-summary-caption">Los grupos superiores a 50 personas se cotizan con la administración. No hay una tarifa pública para este rango.</p>`;
        } else {
          summary.innerHTML = `<div class="cabin-summary-lines"><div class="cabin-summary-line"><span>Fecha</span><strong>${formatDate(selectedDate)}</strong></div><div class="cabin-summary-line"><span>Grupo</span><strong>${count > 50 ? "Más de 50 personas" : `${count} ${count === 1 ? "persona" : "personas"}`}</strong></div><div class="cabin-summary-line"><span>Horario</span><strong>8:00 a. m. – 5:00 p. m.</strong></div></div><p class="cabin-summary-total">${currency(amount)}</p><p class="cabin-summary-caption">Tarifa total del grupo.<br>El anticipo y las condiciones de pago deben confirmarse por WhatsApp.<br>No aplica depósito de garantía para pasadía.</p>`;
        }
        requestLink.href = whatsappURL(buildRequestMessage());
        requestLink.classList.remove("is-disabled");
        requestLink.setAttribute("aria-disabled", "false");
      } else {
        summaryTitle.textContent = selectedDate ? "Solicitud de evento" : "Selecciona una fecha";
        if (!selectedDate) {
          summary.innerHTML = '<p class="cabin-summary-empty">Indica una fecha propuesta para continuar con la solicitud de cotización.</p>';
          return;
        }
        if (count > 80 || count < 1) {
          summary.innerHTML = '<p class="cabin-summary-empty">El límite informado para eventos es de 80 asistentes. Ajusta el número de personas.</p>';
          return;
        }
        summary.innerHTML = `<div class="cabin-summary-lines"><div class="cabin-summary-line"><span>Fecha propuesta</span><strong>${formatDate(selectedDate)}</strong></div><div class="cabin-summary-line"><span>Asistentes</span><strong>${count} personas</strong></div><div class="cabin-summary-line"><span>Tipo</span><strong>${$("[data-event-kind]", widget)?.value || "Por definir"}</strong></div></div><p class="cabin-summary-total">Cotización directa</p><p class="cabin-summary-caption">El precio, horario, depósito y condiciones se coordinan directamente con la administración.</p>`;
        requestLink.href = whatsappURL(buildRequestMessage());
        requestLink.classList.remove("is-disabled");
        requestLink.setAttribute("aria-disabled", "false");
      }
    }

    function render() {
      calendarMonths();
      renderSummary();
      if (clearButton) clearButton.disabled = !(checkIn || checkOut || selectedDate);
      if (mode === "stay" && !checkIn) help.textContent = "Selecciona la fecha de entrada. Después podrás elegir la salida.";
      if (mode !== "stay" && !selectedDate) help.textContent = mode === "daypass" ? "Selecciona un día para consultar el precio del grupo." : "Selecciona una fecha propuesta para cotizar.";
    }

    prev?.addEventListener("click", () => { monthCursor = addMonths(monthCursor, -moveMonths()); render(); });
    next?.addEventListener("click", () => { monthCursor = addMonths(monthCursor, moveMonths()); render(); });
    todayButton?.addEventListener("click", () => { monthCursor = new Date(now.getFullYear(), now.getMonth(), 1, 12); render(); });
    clearButton?.addEventListener("click", clearSelection);
    guests.addEventListener("change", render);
    $("[data-event-kind]", widget)?.addEventListener("change", renderSummary);

    if (CONFIG.availability.mode === "demo") {
      busyDates = new Set(demoBlockedDates);
      setStatus(CONFIG.availability.demoNotice, false);
      availabilityReady = true;
      render();
    } else {
      availabilityReady = false;
      setStatus("Consultando el calendario privado de la cabaña…");
      render();
      fetchAvailability().then((dates) => {
        busyDates = new Set(dates);
        availabilityRangeEnd = toISO(addMonths(new Date(now.getFullYear(), now.getMonth(), 1, 12), 14));
        availabilityReady = true;
        availabilityFailed = false;
        setStatus("Disponibilidad consultada desde el calendario de la administración. La solicitud aún requiere confirmación por WhatsApp.");
        render();
      }).catch(() => {
        availabilityFailed = true;
        availabilityReady = false;
        availabilityRangeEnd = null;
        setStatus("No fue posible verificar la disponibilidad. No selecciones ni pagues fechas hasta confirmarlas directamente con la administración.", true);
        render();
      });
    }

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
