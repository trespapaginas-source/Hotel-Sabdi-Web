/* Editor de fotos del sitio · lo incorpora al vuelo herramientas/editor.py; nunca va dentro de public/ */
(() => {
  if (!document.querySelector('[data-slot]')) return;
  document.documentElement.classList.add('modo-edicion');

  const estilos = document.createElement('style');
  estilos.textContent = `
html.modo-edicion [data-slot]{cursor:pointer;touch-action:none}
html.modo-edicion [data-slot]:hover{outline:3px dashed #b49a6a;outline-offset:-3px}
html.modo-edicion [data-slot].elegida{outline:3px solid #2f6f4f;outline-offset:-3px}
#editor-foto{position:fixed;left:0;right:0;bottom:0;z-index:2147483000;display:flex;flex-direction:column;background:#fff;color:#251d17;font:13px/1.45 system-ui,-apple-system,sans-serif;border-top:1px solid #d9d2c6;box-shadow:0 -10px 40px #0006;animation:subir .22s ease-out}
@keyframes subir{from{transform:translateY(100%)}}
#editor-foto[hidden],#editor-foto [hidden]{display:none}
#editor-foto header{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:6px 10px 6px 16px;border-bottom:1px solid #e6e0d6}
#editor-foto h2{margin:0;font-size:14px;font-weight:600}
#editor-foto .cerrar{border:0;background:none;font-size:22px;line-height:1;cursor:pointer;color:#251d17;padding:4px 8px}
#editor-foto .cuerpo{display:grid;grid-template-columns:minmax(230px,320px) 230px auto 150px;gap:24px;align-items:start;padding:10px 16px 14px}
#editor-foto .grupo{font-size:11px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#7a7166;margin:0 0 6px;min-height:20px}
#editor-foto .elegir{display:block;width:100%;padding:13px 10px;border:1px solid #b9b1a5;background:#faf8f4;color:#251d17;font:600 12px/1.3 system-ui,sans-serif;letter-spacing:.05em;text-transform:uppercase;cursor:pointer}
#editor-foto .elegir:hover{border-color:#b49a6a;background:#fff}
#editor-foto .archivo{font-size:12px;color:#7a7166;margin:6px 0 0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#editor-foto label{display:flex;justify-content:space-between;align-items:baseline;font-weight:600;margin:0 0 1px;font-size:13px}
#editor-foto output{font-weight:400;font-variant-numeric:tabular-nums;color:#5c544a}
#editor-foto input[type=range]{width:100%;margin:0 0 8px;accent-color:#b49a6a}
#editor-foto input:disabled{opacity:.35}
#editor-foto .nota{font-size:12px;color:#7a7166;margin:0}
#editor-foto .proporciones{display:grid;grid-template-columns:72px 1fr;gap:6px 10px;align-items:center;margin-bottom:4px}
#editor-foto .proporciones>span{font-size:12px;color:#5c544a}
#editor-foto .opciones{display:flex;gap:6px}
#editor-foto .opciones button{padding:5px 10px;border:1px solid #c9c1b4;background:#fff;color:#251d17;font:500 12px/1.2 system-ui,sans-serif;cursor:pointer}
#editor-foto .opciones button:hover{border-color:#b49a6a}
#editor-foto .opciones button[aria-pressed=true]{background:#2f6f4f;border-color:#2f6f4f;color:#fff}
#editor-foto .original{display:block;border:0;background:none;padding:0;margin-top:2px;color:#34566b;font:12px system-ui,sans-serif;text-decoration:underline;cursor:pointer;text-align:left}
#editor-foto .acciones{display:grid;gap:8px;align-content:start}
#editor-foto .acciones button{padding:11px;font:600 12px/1 system-ui,sans-serif;letter-spacing:.06em;text-transform:uppercase;cursor:pointer}
#editor-foto .guardar{border:0;background:#b49a6a;color:#241b14}
#editor-foto .guardar:disabled{opacity:.6;cursor:wait}
#editor-foto .cancelar{border:1px solid #b9b1a5;background:#fff;color:#251d17}
#editor-foto .estado{font-size:12px;margin:0;white-space:pre-line;color:#8a2f22}
#editor-foto .estado.bien{color:#2f6f4f}
#editor-aviso{position:fixed;left:16px;bottom:16px;z-index:2147483000;display:flex;align-items:center;gap:10px;padding:10px 14px;background:#211a15;color:#fff;font:13px system-ui,sans-serif;box-shadow:0 6px 20px #0006}
#editor-aviso[hidden]{display:none}
#editor-aviso button{border:0;background:none;color:#fff;font-size:18px;line-height:1;cursor:pointer}
@media(max-width:1000px){#editor-foto .cuerpo{grid-template-columns:1fr 1fr}}
@media(max-width:760px){#editor-foto .cuerpo{grid-template-columns:1fr;max-height:62vh;overflow:auto}#editor-aviso{bottom:84px}}
`;
  document.head.appendChild(estilos);

  const panel = document.createElement('aside');
  panel.id = 'editor-foto';
  panel.hidden = true;
  panel.innerHTML = `
    <header><h2></h2><button type="button" class="cerrar" aria-label="Cerrar el editor">×</button></header>
    <div class="cuerpo">
      <div>
        <div class="grupo">1 · La foto</div>
        <button type="button" class="elegir">Buscar una foto en mi computador…</button>
        <p class="archivo"></p>
      </div>
      <div>
        <div class="grupo">2 · Mueve el encuadre</div>
        <label>Horizontal <output id="editor-ox">50 %</output></label>
        <input type="range" id="editor-x" min="0" max="100" step="0.5" aria-label="Encuadre horizontal">
        <label>Vertical <output id="editor-oy">50 %</output></label>
        <input type="range" id="editor-y" min="0" max="100" step="0.5" aria-label="Encuadre vertical">
        <p class="nota">O arrastra la foto directamente en la página.</p>
      </div>
      <div id="editor-proporcion">
        <div class="grupo">3 · Proporción del espacio</div>
        <div class="proporciones">
          <span>Horizontal</span><div class="opciones"><button type="button" data-r="1.7778">16:9</button><button type="button" data-r="1.5">3:2</button><button type="button" data-r="1.3333">4:3</button></div>
          <span>Cuadrada</span><div class="opciones"><button type="button" data-r="1">1:1</button></div>
          <span>Vertical</span><div class="opciones"><button type="button" data-r="0.8">4:5</button><button type="button" data-r="0.75">3:4</button><button type="button" data-r="0.6667">2:3</button></div>
        </div>
        <button type="button" class="original">Usar la proporción original del diseño</button>
      </div>
      <div class="acciones">
        <button type="button" class="guardar">Guardar</button>
        <button type="button" class="cancelar">Cancelar</button>
        <p class="estado"></p>
      </div>
    </div>`;
  document.body.appendChild(panel);

  // El buscador de archivos del computador: se abre con un clic en la foto (o con el botón del panel).
  const buscador = document.createElement('input');
  buscador.type = 'file';
  buscador.accept = 'image/*';
  buscador.hidden = true;
  document.body.appendChild(buscador);

  const aviso = document.createElement('div');
  aviso.id = 'editor-aviso';
  aviso.innerHTML = '<span>Modo edición: haz clic en cualquier foto para cambiarla.</span><button type="button" aria-label="Ocultar aviso">×</button>';
  aviso.querySelector('button').onclick = () => aviso.remove();
  document.body.appendChild(aviso);

  const $ = s => panel.querySelector(s);
  const sx = $('#editor-x'), sy = $('#editor-y');
  const botonesRatio = Array.from(panel.querySelectorAll('.opciones button'));
  const clamp = v => Math.min(100, Math.max(0, v));
  const urlDe = f => '/__editor/foto?id=' + encodeURIComponent(f.id);
  let actual = null, foto = null, x = 50, y = 50, ratio = null, ratioOriginal = false;

  function estado(texto, bien) {
    const e = $('.estado');
    e.textContent = texto || '';
    e.className = 'estado' + (bien ? ' bien' : '');
  }

  const imagenDe = el => el.querySelector(':scope > img');   // espacio tipo <img> (tarjeta) o de fondo
  const posicion = el => el.hasAttribute('data-parallax') ? `${x}% calc(${y}% + var(--parallax-y,0px))` : `${x}% ${y}%`;

  function desborda(el) {
    // píxeles de foto que quedan fuera del espacio en cada eje (con "cover"); en 0 no hay nada que mover
    const img = imagenDe(el), w = el.clientWidth, h = el.clientHeight;
    const fw = foto && foto.w ? foto.w : (img ? img.naturalWidth || w : w);
    const fh = foto && foto.h ? foto.h : (img ? img.naturalHeight || h : h);
    const esc = Math.max(w / fw, h / fh);
    return [fw * esc - w, fh * esc - h];
  }

  function aplicar() {
    const url = foto ? urlDe(foto) : null;
    const img = imagenDe(actual);
    if (img) {
      if (url) {
        img.removeAttribute('srcset'); img.removeAttribute('sizes'); img.src = url;
      }
      img.style.objectPosition = `${x}% ${y}%`;
    } else if (url) {
      actual.style.backgroundImage = `url("${url}")`;
      actual.style.backgroundPosition = posicion(actual);
    }
    if (actual.dataset.slotFijo === undefined) {
      if (ratio !== null) {
        actual.style.aspectRatio = ratio; actual.style.height = 'auto'; actual.style.minHeight = '0';
      } else if (ratioOriginal) {
        for (const p of ['aspect-ratio', 'height', 'min-height']) actual.style.removeProperty(p);
      }
    }
    $('#editor-ox').textContent = `${x.toFixed(0)} %`;
    $('#editor-oy').textContent = `${y.toFixed(0)} %`;
  }

  function refrescar() {
    const [dx, dy] = desborda(actual);
    sx.disabled = dx < 1; sy.disabled = dy < 1;
    $('.archivo').textContent = foto ? foto.nombre : 'Sin foto propia todavía: elige una.';
    aplicar();
  }

  function marcarRatio(valor) {
    for (const b of botonesRatio) b.setAttribute('aria-pressed', String(valor !== null && Math.abs(+b.dataset.r - valor) < 0.01));
  }

  function fijarRatio(valor) {
    ratio = valor; ratioOriginal = false;
    marcarRatio(valor);
    refrescar();
  }

  function dejarVer(el) {
    // sube la página hasta dejar la foto a la vista, en el espacio libre encima del panel.
    // Comprueba un par de veces (la página puede tardar en asentarse tras recargar), salvo que el usuario ya se mueva por su cuenta.
    const salto = () => {
      const arriba = (document.querySelector('.site-header')?.offsetHeight || 0) + 16;
      const libre = innerHeight - panel.offsetHeight - arriba - 16;
      const r = el.getBoundingClientRect();
      const destino = r.height <= libre ? r.top - arriba - (libre - r.height) / 2
        : (r.top < arriba - 8 || r.top > libre - 100) ? r.top - arriba : 0;
      return Math.abs(destino) > 8 ? destino : 0;
    };
    let manual = false;
    for (const tipo of ['wheel', 'touchmove', 'keydown']) {
      document.addEventListener(tipo, () => { manual = true; }, { once: true, passive: true, capture: true });
    }
    for (const espera of [0, 700, 1600]) {
      setTimeout(() => {
        const destino = manual || arrastre ? 0 : salto();
        if (destino) window.scrollBy({ top: destino, behavior: 'smooth' });
      }, espera);
    }
  }

  function elegir(el) {
    actual = el;
    document.querySelectorAll('[data-slot].elegida').forEach(n => n.classList.remove('elegida'));
    el.classList.add('elegida');
    panel.hidden = false;
    aviso.hidden = true;
    $('h2').textContent = el.dataset.slotTitulo || el.dataset.slot;
    [x, y] = (el.dataset.slotPos || '50,50').split(',').map(Number);
    const id = el.dataset.slotFuente;
    foto = id ? { id, nombre: id.split('/').pop(), w: 0, h: 0 } : null;
    ratio = null; ratioOriginal = false;
    const fijo = el.dataset.slotFijo !== undefined;
    $('#editor-proporcion').hidden = fijo;
    const guardada = parseFloat(el.style.aspectRatio);   // la proporción ya guardada queda marcada
    marcarRatio(Number.isFinite(guardada) ? guardada : null);
    sx.value = x; sy.value = y;
    refrescar();
    if (foto) {   // el tamaño real de la foto actual define cuánto se puede mover el encuadre
      const medir = new Image();
      medir.onload = () => {
        if (actual === el && foto && foto.id === id) {
          foto.w = medir.naturalWidth; foto.h = medir.naturalHeight;
          refrescar();
        }
      };
      medir.src = urlDe(foto);
    }
  }

  function usarFoto(f) {
    foto = f; x = 50; y = 50; sx.value = 50; sy.value = 50;
    estado('');
    refrescar();
  }

  buscador.onchange = async () => {
    const archivo = buscador.files[0];
    buscador.value = '';   // permite volver a elegir el mismo archivo
    if (!archivo || !actual) return;
    estado('Abriendo la foto…');
    try {
      const r = await fetch('/__editor/subir?nombre=' + encodeURIComponent(archivo.name), { method: 'POST', body: archivo });
      const dato = await r.json();
      if (!r.ok || dato.error) throw new Error(dato.error || 'No se pudo abrir esa foto.');
      usarFoto(dato);
    } catch (err) {
      estado(err.message || 'No se pudo abrir esa foto.');
    }
  };
  $('.elegir').onclick = () => buscador.click();

  // Un clic en una foto la elige y abre el buscador del computador; arrastrarla mueve el encuadre.
  let arrastre = null, movio = 0, cx0 = 0, cy0 = 0;
  document.addEventListener('pointerdown', e => {
    const el = e.target.closest('[data-slot]');
    if (!el || e.button !== 0) return;
    if (actual !== el) {   // otra foto: se elige y se deja a la vista; la misma: solo se ajusta
      elegir(el);
      dejarVer(el);
    }
    const [dx, dy] = desborda(el);
    movio = 0; cx0 = e.clientX; cy0 = e.clientY;
    arrastre = { el, id: e.pointerId, cx: cx0, cy: cy0, x0: x, y0: y, dx, dy };
    try { el.setPointerCapture(e.pointerId); } catch { /* sin captura (eventos simulados) el arrastre sigue funcionando */ }
    e.preventDefault();
  }, true);
  document.addEventListener('pointermove', e => {
    if (!arrastre || e.pointerId !== arrastre.id) return;
    movio = Math.max(movio, Math.hypot(e.clientX - cx0, e.clientY - cy0));
    const a = arrastre;
    x = a.dx > 1 ? clamp(a.x0 - (e.clientX - a.cx) / a.dx * 100) : a.x0;
    y = a.dy > 1 ? clamp(a.y0 - (e.clientY - a.cy) / a.dy * 100) : a.y0;
    sx.value = x; sy.value = y;
    aplicar();
  });
  for (const tipo of ['pointerup', 'pointercancel']) {
    document.addEventListener(tipo, e => { if (arrastre && e.pointerId === arrastre.id) arrastre = null; });
  }
  document.addEventListener('click', e => {
    const el = e.target.closest('[data-slot]');
    if (!el || panel.contains(e.target)) return;
    e.preventDefault(); e.stopPropagation();   // anula los clics del sitio (visores, botones internos)
    if (movio < 6) buscador.click();
  }, true);

  $('.cerrar').onclick = () => {
    panel.hidden = true;
    aviso.hidden = false;
    if (actual) actual.classList.remove('elegida');
    actual = null;
  };
  sx.oninput = () => { x = +sx.value; aplicar(); };
  sy.oninput = () => { y = +sy.value; aplicar(); };
  for (const b of botonesRatio) b.onclick = () => fijarRatio(+b.dataset.r);
  $('.original').onclick = () => {
    ratio = null; ratioOriginal = true;
    marcarRatio(null);
    aplicar();
    refrescar();
  };
  $('.cancelar').onclick = () => location.reload();
  $('.guardar').onclick = async () => {
    if (!foto) return estado('Elige primero una foto de tu computador.');
    const b = $('.guardar');
    b.disabled = true;
    estado('Guardando…');
    try {
      const r = await fetch('/__editor/guardar', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ slot: actual.dataset.slot, fuente: foto.id, x, y, ratio, borrar_ratio: ratioOriginal }),
      });
      const dato = await r.json();
      if (!r.ok || dato.error) throw new Error(dato.error || 'No se pudo guardar.');
      estado('Guardado. La página se vuelve a cargar…', true);
      location.reload();
    } catch (err) {
      estado(err.message || 'No se pudo guardar.');
      b.disabled = false;
    }
  };
})();
