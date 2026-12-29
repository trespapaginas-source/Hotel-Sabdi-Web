"""Página de enlaces del perfil de Instagram (/enlaces/): cabaña, hotel y redes, pensada para celular.

El fondo es una foto fija de las palmeras (1080×1920), segundo 6 de `material visual/videos/fondo hero movil.mp4`.
Andrés probó el video de fondo y prefirió la imagen quieta.

«Ver disponibilidad» abre, en la misma página, tres pasos: fechas, servicio y personas, y nombre. No guarda nada:
al final abre WhatsApp con el mensaje escrito. Los días ocupados salen de /api/cabana/availability, que lee el
calendario privado (secreto CABANA_ICS_URL en Cloudflare). Es solo consulta: no bloquea fechas ni cobra.
"""
import re
from pathlib import Path

from cabana_builder import BASE, WHATSAPP, version

PUBLIC = Path(__file__).parent / "public"
ICONOS = PUBLIC / "assets" / "icons" / "enlaces"

# Perfiles de la cabaña. Si uno queda vacío, su círculo se ve pero no abre nada.
INSTAGRAM = "https://www.instagram.com/zabdicabana/"
TIKTOK = "https://www.tiktok.com/@cabana.zabdi"

# Los mismos datos del hotel que están en public/assets/js/site-config.js.
HOTEL_WHATSAPP = "573014267885"
HOTEL_RESERVAS = "https://engine.lobbypms.com/hotel-zabdi"

MAPA_CABANA = ("https://www.google.com/maps/search/?api=1&amp;query="
               "Carrera+24+8-26+Santa+Ver%C3%B3nica+Juan+de+Acosta+Atlantico+Colombia")
MAPA_HOTEL = ("https://www.google.com/maps/search/?api=1&amp;query=Hotel%20Zabdi%2C%20Cove%C3%B1as%2C%20Sucre"
              "&amp;query_place_id=0x8e5909006383fd17%3A0x7bed75d988fe60c8")
FUERA = ' target="_blank" rel="noopener noreferrer"'


def icono(nombre: str, lado: int) -> str:
    svg = (ICONOS / f"{nombre}.svg").read_text(encoding="utf-8").strip()
    return svg.replace('width="1em" height="1em"', f'width="{lado}" height="{lado}" aria-hidden="true" focusable="false"')


def contenido(dibujo: str, titulo: str, detalle: str) -> str:
    return (f'<span class="fila-icono">{dibujo}</span>'
            f'<span class="fila-texto"><span class="titulo">{titulo}</span><span class="detalle">{detalle}</span></span>'
            f'{icono("flecha", 21)}')


def fila(href: str, dibujo: str, titulo: str, detalle: str) -> str:
    return f'<a class="fila boton" href="{href}">{contenido(dibujo, titulo, detalle)}</a>'


def doble(href: str, dibujo: str, texto: str, fuera: bool = False) -> str:
    return f'<a class="doble boton" href="{href}"{FUERA if fuera else ""}>{dibujo}<span>{texto}</span></a>'


def red(href: str, nombre: str, etiqueta: str) -> str:
    if not href:
        return f'<span class="red" role="img" aria-label="{etiqueta} (pendiente)">{icono(nombre, 24)}</span>'
    return f'<a class="red" href="{href}"{FUERA} aria-label="{etiqueta}">{icono(nombre, 24)}</a>'


def lugar(mapa: str, nombre: str) -> str:
    return f'<a class="lugar" href="{mapa}"{FUERA}><span>{nombre}</span><span class="ver-mapa">Ver en el mapa</span></a>'


# Las medidas en vh se convierten en alto de pantalla visible (svh): así la barra del navegador no obliga a deslizar.
ESTILOS = """
*{box-sizing:border-box}
body{margin:0;background:#17130c;font-family:Arial,Helvetica,sans-serif;color:#30241b;-webkit-text-size-adjust:100%}
a{color:inherit;text-decoration:none;-webkit-tap-highlight-color:rgba(48,36,27,.18)}
.escena{position:relative;max-width:480px;min-height:100vh;margin:0 auto;overflow:hidden;background:#3d4426}
.fondo,.velo{position:absolute;inset:0;width:100%;height:100%}
.fondo{object-fit:cover;object-position:50% 0}
.velo{background:linear-gradient(180deg,rgba(14,10,4,0) 0%,rgba(14,10,4,0) 9%,rgba(14,10,4,.24) 24%,rgba(14,10,4,.24) 70%,rgba(14,10,4,.10) 100%)}
main{position:relative;display:flex;flex-direction:column;gap:clamp(8px,1.7vh,16px);max-width:430px;min-height:100vh;margin:0 auto;padding:max(clamp(8px,3.4vh,34px),env(safe-area-inset-top)) 22px max(8px,env(safe-area-inset-bottom))}
h1,h2{margin:0}
h1{display:flex;justify-content:center}
.logo{display:block;width:clamp(108px,17.5vh,162px);height:auto}
.aire{flex:1 1 0;min-height:0}
.aire-final{flex:2.4 1 0}
.tarjeta{display:flex;flex-direction:column;gap:clamp(6px,1.1vh,10px);padding:clamp(8px,1.4vh,12px);border-radius:14px;background:rgba(20,14,6,.30)}
.cabeza{display:flex;align-items:center;gap:clamp(9px,3vw,14px);color:#fff;text-shadow:0 1px 8px rgba(0,0,0,.45)}
.foto{width:min(clamp(66px,14.4vh,134px),33vw);height:auto;aspect-ratio:1;flex:none;border-radius:50%;object-fit:cover}
.foto-hotel{width:min(clamp(46px,8.8vh,82px),22vw)}
.datos{flex:1;min-width:0}
h2{font-family:Georgia,'Times New Roman',serif;font-size:min(clamp(21px,3.4vh,32px),7.6vw);font-weight:700;line-height:1.2;white-space:nowrap}
.hotel h2{font-size:min(clamp(19px,2.9vh,27px),6.6vw)}
.lugar{display:flex;width:max-content;flex-direction:column;align-items:flex-start;gap:1px;padding:3px 0;font-size:min(clamp(11.5px,1.55vh,14px),3.4vw);line-height:1.4}
.ver-mapa{text-decoration:underline;text-underline-offset:3px}
.boton{background:#f6f0e4;border-radius:10px}
.fila{display:flex;align-items:center;gap:clamp(9px,3vw,14px);min-height:clamp(42px,6.4vh,58px);padding:0 clamp(12px,4vw,18px)}
.fila svg{display:block;flex:none}
.fila-icono{display:flex;justify-content:center;width:32px;flex:none}
.fila-texto{display:flex;flex-direction:column;flex:1;min-width:0}
.titulo{font-family:Georgia,'Times New Roman',serif;font-size:min(clamp(14px,1.9vh,17px),4.2vw);line-height:1.25}
.detalle{color:#4a382a;font-size:min(clamp(11px,1.35vh,12.5px),3.1vw);line-height:1.3}
.desplegar{display:flex;align-items:center;justify-content:center;width:44px;height:44px;flex:none;padding:0;border:0;background:none;color:inherit;cursor:pointer}
.desplegar svg{transition:transform .2s ease}
.desplegar[aria-expanded="true"] svg{transform:rotate(180deg)}
.par{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
.par[hidden]{display:none}
.doble{display:flex;align-items:center;justify-content:center;gap:6px;min-height:clamp(36px,5.2vh,46px);font-size:min(12.5px,3.05vw);font-weight:700;white-space:nowrap}
.doble svg{display:block;flex:none}
.redes{display:flex;justify-content:center;gap:18px}
.red{display:flex;align-items:center;justify-content:center;width:clamp(40px,5.8vh,54px);aspect-ratio:1;border-radius:50%;background:#fff;color:#111}
.red svg{display:block}
.vista{display:contents}
.vista[hidden],.paso[hidden]{display:none}
button{font-family:inherit;color:#30241b;-webkit-tap-highlight-color:rgba(48,36,27,.18);touch-action:manipulation}
button.fila{width:100%;border:0;text-align:left;cursor:pointer}
main.en-pasos .aire:not(.aire-final){flex:0 1 8vh}
.paso{display:flex;flex-direction:column;gap:clamp(6px,1.1vh,10px)}
.paso-cabeza{display:flex;align-items:center;gap:6px;color:#fff;text-shadow:0 1px 8px rgba(0,0,0,.45)}
.paso-cabeza h2{font-size:min(clamp(19px,2.7vh,24px),5.8vw);outline:0}
.volver{display:flex;align-items:center;justify-content:center;width:44px;height:clamp(36px,4.8vh,44px);flex:none;padding:0;border:0;background:none;color:#fff;cursor:pointer}
.volver svg,.cambiar-mes svg{display:block}
.volver svg{transform:rotate(180deg)}
.avance{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}
.avance span{height:3px;border-radius:2px;background:rgba(255,255,255,.34)}
.avance span.hecho{background:#f6f0e4}
.panel{margin:0;background:#f6f0e4;border-radius:10px;padding:clamp(4px,1vh,10px) clamp(6px,2.2vw,10px)}
.mes{display:flex;align-items:center;justify-content:space-between;font-family:Georgia,'Times New Roman',serif;font-size:clamp(15px,2.1vh,18px)}
.cambiar-mes{display:flex;align-items:center;justify-content:center;width:44px;height:clamp(32px,4.8vh,44px);padding:0;border:0;background:none;cursor:pointer}
.cambiar-mes svg{transform:rotate(-90deg)}
.cambiar-mes.antes svg{transform:rotate(90deg)}
.cambiar-mes:disabled{opacity:.25;cursor:default}
.cambiar-mes.sigue{position:relative;color:#f6f0e4}
.cambiar-mes.sigue svg{position:relative;z-index:1}
.cambiar-mes.sigue::before,.cambiar-mes.sigue::after{content:'';position:absolute;left:50%;top:50%;width:32px;height:32px;margin:-16px 0 0 -16px;border-radius:50%;background:#30241b}
.cambiar-mes.sigue::before{animation:latido 2.2s ease-in-out infinite}
.cambiar-mes.sigue::after{opacity:0;animation:onda 2.2s ease-out infinite}
.continuar,.enviar,.caja-nombre{position:relative}
.continuar.sigue::after,.enviar.sigue::after,.caja-nombre.sigue::after{content:'';position:absolute;inset:0;border-radius:10px;box-shadow:0 0 0 3px rgba(246,240,228,.5),0 0 20px 3px rgba(246,240,228,.45);opacity:0;pointer-events:none;animation:halo 2.4s ease-in-out infinite}
.enviar.sigue::after{box-shadow:0 0 0 3px rgba(37,211,102,.5),0 0 22px 4px rgba(37,211,102,.5)}
.estancia{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px;margin-bottom:clamp(2px,.6vh,6px)}
.estancia div{position:relative;padding:clamp(3px,.75vh,8px) 11px;border-radius:7px;background:#ebe2cf;color:#6b5a46;transition:background-color .25s ease,color .25s ease}
.estancia span,.tramo span{display:block;font-size:clamp(11px,1.4vh,12.5px);line-height:1.25}
.estancia strong{display:block;font-family:Georgia,'Times New Roman',serif;font-size:clamp(14px,1.9vh,17px);line-height:1.25}
.estancia .falta strong{font-weight:400}
.estancia .toca{background:#30241b;color:#f6f0e4}
.estancia .elegida{color:#30241b}
.estancia .toca.sigue::after{content:'';position:absolute;inset:0;border-radius:inherit;box-shadow:0 0 0 3px rgba(48,36,27,.3);opacity:0;pointer-events:none;animation:halo 2.4s ease-in-out infinite}
@keyframes latido{0%,60%,100%{transform:scale(1)}25%{transform:scale(1.1)}}
@keyframes onda{0%,15%{transform:scale(1);opacity:.4}80%,100%{transform:scale(1.65);opacity:0}}
@keyframes halo{0%,85%,100%{opacity:0}42%{opacity:1}}
.rejilla{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));row-gap:2px}
.rejilla.cargando{opacity:.4}
.semana{padding:2px 0 4px;text-align:center;font-size:11.5px;color:#6b5a46}
.dia{height:clamp(29px,5vh,44px);padding:0;border:0;border-radius:8px;background:none;font-size:clamp(13px,1.8vh,15px);cursor:pointer}
.dia:disabled{cursor:default}
.dia.pasado{color:#b3a791}
.dia.ocupado{color:#8d7f6a;background:#e6dcc6;text-decoration:line-through}
.dia.extremo{background:#30241b;color:#f6f0e4;font-weight:700}
.dia.medio{background:#d8c9a8;border-radius:0}
.nota{margin:0;text-align:center;color:#fff;font-size:clamp(11.5px,1.55vh,13.5px);line-height:1.35;text-shadow:0 1px 8px rgba(0,0,0,.55)}
.continuar{width:100%;min-height:clamp(40px,6vh,54px);border:0;font-family:Georgia,'Times New Roman',serif;font-size:clamp(15px,2vh,18px);cursor:pointer}
.continuar:disabled{opacity:.45;cursor:default}
.opcion{min-height:clamp(42px,6.4vh,58px);border:0;font-family:Georgia,'Times New Roman',serif;font-size:clamp(15px,2vh,18px);cursor:pointer}
.opcion:disabled{opacity:.45;cursor:default}
.opcion[aria-pressed="true"]{background:#30241b;color:#f6f0e4}
.pregunta{margin:clamp(2px,.8vh,8px) 0 0;color:#fff;font-family:Georgia,'Times New Roman',serif;font-size:clamp(16px,2.2vh,19px);font-weight:700;text-align:center;text-shadow:0 1px 8px rgba(0,0,0,.5)}
.contador{display:flex;align-items:center;justify-content:space-between}
.contador button{width:56px;height:clamp(40px,5.8vh,52px);border:0;background:none;font-size:28px;cursor:pointer}
.contador input{width:90px;padding:0;border:0;border-radius:6px;background:none;color:inherit;text-align:center;font-family:Georgia,'Times New Roman',serif;font-size:clamp(24px,3.6vh,32px);font-weight:700}
.campo{width:100%;min-height:clamp(44px,6.4vh,56px);padding:0 16px;border:0;border-radius:10px;background:#fff;color:#30241b;font-family:inherit;font-size:16px}
.campo::placeholder{color:#7a6a55;opacity:1}
.caja-nombre .campo{display:block}
.resumen{padding:clamp(8px,1.3vh,12px)}
.reserva{display:flex;align-items:center;gap:12px}
.reserva img{display:block;width:clamp(44px,6.4vh,56px);height:clamp(44px,6.4vh,56px);flex:none;border-radius:7px;object-fit:cover}
.reserva strong{display:block;font-family:Georgia,'Times New Roman',serif;font-size:min(clamp(15px,2vh,17.5px),4.3vw);line-height:1.25}
.reserva span{display:block;margin-top:2px;color:#6b5a46;font-size:clamp(12.5px,1.6vh,14px);line-height:1.3}
.tramo{display:flex;align-items:center;gap:10px;margin-top:clamp(7px,1.1vh,11px);padding:clamp(6px,1vh,10px) 12px;border-radius:7px;background:#ebe2cf}
.tramo div{flex:1;min-width:0}
.tramo div[hidden],.tramo svg[hidden]{display:none}
.tramo span{color:#6b5a46}
.tramo strong{display:block;font-family:Georgia,'Times New Roman',serif;font-size:min(clamp(15px,2.1vh,18px),4.5vw);line-height:1.3;white-space:nowrap}
.tramo svg{display:block;flex:none}
.enviar{display:flex;align-items:center;justify-content:center;gap:10px;min-height:clamp(48px,7.4vh,64px);border-radius:10px;background:#25d366;color:#07240f;font-size:clamp(15.5px,2.1vh,18px);font-weight:700}
.enviar svg{display:block;flex:none}
.enviar[aria-disabled="true"]{opacity:.5}
input:focus-visible{outline:2px solid #30241b;outline-offset:-2px}
a:focus-visible,button:focus-visible{outline:2px solid #fff;outline-offset:2px}
@media (max-height:600px){main{gap:6px;padding-top:max(6px,env(safe-area-inset-top))}.par{gap:6px}}
.panel button:focus-visible{outline-color:#30241b;outline-offset:-2px}
@media (prefers-reduced-motion:reduce){.desplegar svg{transition:none}.sigue::before,.sigue::after{animation:none!important}}
"""


def estilos() -> str:
    reglas = re.sub(r"(\d*\.?\d+)vh\b", r"calc(var(--alto)*\1)", ESTILOS.strip())
    return ":root{--alto:1vh}\n@supports (height:1svh){:root{--alto:1svh}}\n" + reglas


# Consulta de fechas en tres pasos. El botón atrás del teléfono vuelve al paso anterior.
# Palpita solo lo que sigue (clase «sigue»): la flecha del mes (hasta que la usen una vez), la salida,
# Continuar con las dos fechas, el nombre y Quiero reservar.
# Si el calendario no responde, se pueden elegir fechas igual y la nota lo dice; los días de ejemplo salen solo en
# este computador (localhost), nunca en la página publicada.
PASOS = r"""
(function () {
  var WHATSAPP = '__WHATSAPP__', MESES_VISIBLES = 14, MAX_PERSONAS = 80;
  var MESES = ['enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre'];
  var DIAS = ['domingo','lunes','martes','miércoles','jueves','viernes','sábado'];
  var $ = function (id) { return document.getElementById(id); };
  var principal = document.querySelector('main'), rejilla = $('dias'), nota = $('nota-fechas');
  var pasos = [].slice.call(document.querySelectorAll('.paso'));
  var opciones = [].slice.call(document.querySelectorAll('.opcion'));
  var titulos = ['Fechas de la cabaña', 'Elige el servicio', '¿A nombre de quién?'];

  var ocupados = new Set(), carga = '', consulta = 0;
  var desde = null, hasta = null, aviso = '', mes = 0, mesUsado = false, servicio = null, personas = 2, hoy;

  function dia(d) { return new Date(d.getFullYear(), d.getMonth(), d.getDate(), 12); }
  function clave(d) { return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); }
  function fecha(k) { var p = k.split('-').map(Number); return new Date(p[0], p[1] - 1, p[2], 12); }
  function sumar(n) { var d = new Date(hoy); d.setDate(d.getDate() + n); return clave(d); }
  function larga(k) { var d = fecha(k); return d.getDate() + ' de ' + MESES[d.getMonth()] + ' de ' + d.getFullYear(); }
  function conDia(k) { return DIAS[fecha(k).getDay()] + ' ' + larga(k); }
  function corta(k) { var d = fecha(k), t = DIAS[d.getDay()].slice(0, 3); return t.charAt(0).toUpperCase() + t.slice(1) + ' ' + d.getDate() + ' ' + MESES[d.getMonth()].slice(0, 3); }
  function rango() {
    if (!hasta) return larga(desde);
    var a = fecha(desde), b = fecha(hasta), inicio = String(a.getDate());
    if (a.getFullYear() !== b.getFullYear()) inicio = larga(desde);
    else if (a.getMonth() !== b.getMonth()) inicio += ' de ' + MESES[a.getMonth()];
    return inicio + ' al ' + larga(hasta);
  }
  // El último día puede estar ocupado: se sale a las 12:00 y el otro grupo entra a la 1:30 p. m.
  // Eso solo vale para alojamiento, así que en ese caso es el único servicio que se puede elegir.
  function hayOcupado(a, b) {
    if (ocupados.has(a)) return true;
    for (var d = fecha(a); clave(d) < b; d.setDate(d.getDate() + 1)) if (ocupados.has(clave(d))) return true;
    return false;
  }
  function invitar(id, si) { $(id).classList.toggle('sigue', si); }
  function soloSalida() { return Boolean(hasta) && ocupados.has(hasta); }

  function consultar() {
    var turno = ++consulta, control = new AbortController();
    var limite = setTimeout(function () { control.abort(); }, 10000);
    var fin = clave(new Date(hoy.getFullYear(), hoy.getMonth() + MESES_VISIBLES, 1, 12));
    carga = 'cargando';
    fetch('/api/cabana/availability?from=' + clave(hoy) + '&to=' + fin, { cache: 'no-store', signal: control.signal })
      .then(function (r) { if (!r.ok) throw new Error(); return r.json(); })
      .then(function (datos) {
        if (!datos.configured || !Array.isArray(datos.occupiedDates)) throw new Error();
        return { dias: datos.occupiedDates, carga: 'lista' };
      })
      .catch(function () {
        var local = location.hostname === 'localhost' || location.hostname === '127.0.0.1';
        return local ? { dias: [5, 6, 12, 13, 20, 24, 25].map(sumar), carga: 'lista' } : { dias: [], carga: 'fallo' };
      })
      .then(function (resultado) {
        clearTimeout(limite);
        if (turno !== consulta) return;
        ocupados = new Set(resultado.dias);
        carga = resultado.carga;
        if (desde && hayOcupado(desde, hasta || desde)) {
          desde = hasta = null;
          aviso = 'Esas fechas ya se ocuparon. Elige otras.';
          if (pasoActual() > 1) return history.go(1 - pasoActual());
        }
        if (soloSalida()) servicio = 'Alojamiento';
        pintarFechas();
      });
  }

  function pintarFechas() {
    var primero = new Date(hoy.getFullYear(), hoy.getMonth() + mes, 1, 12);
    var nombreMes = MESES[primero.getMonth()];
    var largo = new Date(primero.getFullYear(), primero.getMonth() + 1, 0).getDate();
    $('mes').textContent = nombreMes.charAt(0).toUpperCase() + nombreMes.slice(1) + ' ' + primero.getFullYear();
    $('mes-antes').disabled = mes <= 0;
    $('mes-despues').disabled = mes >= MESES_VISIBLES - 1;
    rejilla.classList.toggle('cargando', carga === 'cargando');
    rejilla.textContent = '';
    for (var n = 1; n <= largo; n++) {
      var k = clave(new Date(primero.getFullYear(), primero.getMonth(), n, 12));
      var salida = desde && k > desde && (hasta ? k === hasta : !hayOcupado(desde, k));
      var pasado = k < clave(hoy), ocupado = ocupados.has(k) && !salida;
      var extremo = k === desde || k === hasta, medio = Boolean(hasta) && k > desde && k < hasta;
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'dia' + (pasado ? ' pasado' : ocupado ? ' ocupado' : extremo ? ' extremo' : medio ? ' medio' : '');
      b.disabled = pasado || ocupado || carga === 'cargando';
      b.textContent = n;
      b.dataset.dia = k;
      b.setAttribute('aria-label', conDia(k) + (ocupado ? ', ocupado' : ocupados.has(k) ? ', solo como día de salida' : ''));
      b.setAttribute('aria-pressed', String(extremo || medio));
      if (n === 1) b.style.gridColumnStart = primero.getDay() + 1;
      rejilla.appendChild(b);
    }
    var texto = 'Toca el día de llegada. Los tachados ya están reservados.';
    if (carga === 'cargando') texto = 'Consultando fechas…';
    else if (aviso) texto = aviso;
    else if (soloSalida()) texto = 'Ese día sales a las 12:00 m. porque entra otro grupo.';
    else if (hasta) texto = 'Listo, ya puedes continuar.';
    else if (desde) texto = 'Ahora toca el día de salida. Si es un solo día, continúa.';
    else if (carga === 'fallo') texto = 'No pudimos consultar las reservas. Elige tus fechas y las confirmamos por WhatsApp.';
    nota.textContent = texto;
    $('a-servicio').disabled = !desde || carga === 'cargando';
    // Una sola señal a la vez: la flecha hasta que la usen, luego la salida y, con las dos fechas, Continuar.
    var lista = carga !== 'cargando';
    $('ver-llegada').textContent = desde ? corta(desde) : 'Elige el día';
    $('ver-salida').textContent = hasta ? corta(hasta) : 'Elige el día';
    $('caja-llegada').className = desde ? 'elegida' : 'falta toca';
    $('caja-salida').className = hasta ? 'elegida' : desde ? 'falta toca' : 'falta';
    invitar('mes-despues', !mesUsado && !desde && lista);
    invitar('caja-llegada', mesUsado && !desde && lista);
    invitar('caja-salida', Boolean(desde) && !hasta && lista);
    invitar('a-servicio', Boolean(hasta) && lista);
  }

  rejilla.addEventListener('click', function (e) {
    var b = e.target.closest('button');
    if (!b || b.disabled) return;
    var k = b.dataset.dia;
    if (k === hasta && ocupados.has(k)) return;
    aviso = '';
    if (!desde || hasta || k < desde) { desde = k; hasta = null; }
    else if (k !== desde) {
      if (hayOcupado(desde, k)) { desde = k; aviso = 'Entre esas fechas hay días ocupados.'; }
      else hasta = k;
    }
    if (soloSalida()) servicio = 'Alojamiento';
    pintarFechas();
    rejilla.querySelector('[data-dia="' + k + '"]').focus({ preventScroll: true });
  });
  $('mes-antes').addEventListener('click', function () { mes--; pintarFechas(); });
  $('mes-despues').addEventListener('click', function () { mes++; mesUsado = true; pintarFechas(); });

  function pintarServicio() {
    opciones.forEach(function (o) {
      o.setAttribute('aria-pressed', String(o.textContent === servicio));
      o.disabled = soloSalida() && o.textContent !== 'Alojamiento';
    });
    $('personas').value = personas;
    $('a-nombre').disabled = !servicio;
    invitar('a-nombre', Boolean(servicio));
  }
  function ponerPersonas(n) { personas = Math.min(MAX_PERSONAS, Math.max(1, Math.round(n) || 1)); pintarServicio(); }
  opciones.forEach(function (o) { o.addEventListener('click', function () { servicio = o.textContent; pintarServicio(); }); });
  $('menos').addEventListener('click', function () { ponerPersonas(personas - 1); });
  $('mas').addEventListener('click', function () { ponerPersonas(personas + 1); });
  $('personas').addEventListener('focus', function () { this.select(); });
  $('personas').addEventListener('change', function () { ponerPersonas(Number(this.value.replace(/\D/g, ''))); });

  // En WhatsApp, lo que va entre asteriscos se ve en negrilla.
  function mensaje(nombre) {
    var hora = new Date().getHours();
    var saludo = hora < 5 || hora > 18 ? 'buenas noches' : hora < 12 ? 'buenos días' : 'buenas tardes';
    var fechas = !hasta ? ['Fecha: *' + conDia(desde) + '*']
      : servicio === 'Alojamiento' ? ['Llegada: *' + conDia(desde) + '*', 'Salida: *' + conDia(hasta) + '*']
      : ['Fechas: *' + rango() + '*'];
    return ['Hola, ' + saludo + '.', 'Mi nombre es *' + nombre + '* y quisiera cotizar en Cabaña Zabdi:', '',
      'Servicio: *' + servicio + '*', 'Personas: *' + personas + '*'].concat(fechas, '', '¿Qué debo hacer para reservar?').join('\n');
  }
  function pintarEnvio() {
    var nombre = $('nombre').value.replace(/[*_~`]/g, '').replace(/\s+/g, ' ').trim();
    var enlace = $('enviar'), listo = nombre.length > 1;
    var aloja = servicio === 'Alojamiento', noches = hasta ? Math.round((fecha(hasta) - fecha(desde)) / 864e5) : 0;
    $('ver-servicio').textContent = servicio + ' en Cabaña Zabdi';
    $('ver-personas').textContent = (aloja && noches ? noches + (noches === 1 ? ' noche, ' : ' noches, ') : '') + personas + (personas === 1 ? ' persona' : ' personas');
    $('rotulo-desde').textContent = !hasta ? 'Fecha' : aloja ? 'Llegada' : 'Desde';
    $('rotulo-hasta').textContent = aloja ? 'Salida' : 'Hasta';
    $('ver-desde').textContent = corta(desde);
    $('ver-hasta').textContent = hasta ? corta(hasta) : '';
    $('tramo-hasta').hidden = !hasta;
    invitar('caja-nombre', !listo && document.activeElement !== $('nombre'));
    enlace.setAttribute('aria-disabled', String(!listo));
    invitar('enviar', listo);
    if (listo) enlace.href = 'https://wa.me/' + WHATSAPP + '?text=' + encodeURIComponent(mensaje(nombre));
    else enlace.removeAttribute('href');
  }
  ['input', 'focus', 'blur'].forEach(function (t) { $('nombre').addEventListener(t, pintarEnvio); });
  $('nombre').addEventListener('keydown', function (e) { if (e.key === 'Enter') this.blur(); });

  function pasoActual() { return (history.state && history.state.paso) || 0; }
  function mostrar(enfocar) {
    var paso = Math.min(pasoActual(), !desde ? 1 : !servicio ? 2 : 3);
    $('inicio').hidden = paso > 0;
    $('consulta').hidden = paso === 0;
    principal.classList.toggle('en-pasos', paso > 0);
    if (paso) {
      pasos.forEach(function (p, i) { p.hidden = i !== paso - 1; });
      $('titulo-paso').textContent = titulos[paso - 1];
      $('avance').setAttribute('aria-label', 'Paso ' + paso + ' de 3');
      [].forEach.call($('avance').children, function (b, i) { b.className = i < paso ? 'hecho' : ''; });
      [pintarFechas, pintarServicio, pintarEnvio][paso - 1]();
    }
    if (!enfocar) return;
    scrollTo(0, 0);
    (paso ? $('titulo-paso') : $('ver-disponibilidad')).focus({ preventScroll: true });
  }
  function avanzar(paso) { history.pushState({ paso: paso }, ''); mostrar(true); }
  function empezar() { hoy = dia(new Date()); aviso = ''; if (desde && desde < clave(hoy)) desde = hasta = null; consultar(); }

  $('ver-disponibilidad').addEventListener('click', function () { empezar(); avanzar(1); });
  $('a-servicio').addEventListener('click', function () { avanzar(2); });
  $('a-nombre').addEventListener('click', function () { avanzar(3); });
  $('volver').addEventListener('click', function () { history.back(); });
  addEventListener('popstate', function () { if (pasoActual() && !carga) empezar(); mostrar(true); });
  if (pasoActual()) { history.replaceState({ paso: 1 }, ''); empezar(); mostrar(false); }
})();
"""


SCRIPT = """
(function () {
  var boton = document.querySelector('.desplegar');
  var mas = document.getElementById('mas-hotel');
  boton.addEventListener('click', function () {
    var abrir = mas.hidden;
    mas.hidden = !abrir;
    boton.setAttribute('aria-expanded', String(abrir));
  });
})();
"""


def pagina() -> str:
    foto = version("/assets/images/enlaces/palmeras.webp")
    wa_cabana = f"https://wa.me/{WHATSAPP}?text=Hola%2C%20quiero%20informaci%C3%B3n%20de%20Caba%C3%B1a%20Zabdi."
    titulo = "Zabdi · Cabaña en Santa Verónica y Hotel en Coveñas"
    descripcion = "Disponibilidad, recorridos 360°, sitios web y contacto de Cabaña Zabdi y Hotel Zabdi."
    url = BASE + "/enlaces/"

    return f"""<!doctype html><html lang="es"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{titulo}</title><meta name="description" content="{descripcion}"><meta name="robots" content="noindex,follow">
<link rel="canonical" href="{url}"><meta property="og:type" content="website"><meta property="og:title" content="{titulo}"><meta property="og:description" content="{descripcion}"><meta property="og:url" content="{url}">
<meta name="theme-color" content="#30241b"><link rel="icon" href="{version('/favicon.ico')}" sizes="32x32"><link rel="icon" href="{version('/favicon.svg')}" type="image/svg+xml"><link rel="apple-touch-icon" href="{version('/apple-touch-icon.png')}">
<link rel="preload" as="image" href="{foto}" fetchpriority="high">
<style>
{estilos()}
</style>
</head><body>
<div class="escena">
<img class="fondo" src="{foto}" alt="" width="1080" height="1920">
<div class="velo" aria-hidden="true"></div>
<main>
<h1><img class="logo" src="{version('/assets/logo/zabdi-oscuro.webp')}" alt="Zabdi · Siente, vive, goza" width="640" height="211"></h1>
<div class="aire"></div>
<div class="vista" id="inicio">
<section class="tarjeta" aria-label="Cabaña Zabdi">
<div class="cabeza"><img class="foto" src="{version('/assets/images/enlaces/cabana.webp')}" alt="Fachada y piscina de Cabaña Zabdi" width="420" height="420"><div class="datos"><h2>Cabaña Zabdi</h2>{lugar(MAPA_CABANA, "Santa Verónica, Atlántico")}</div></div>
<button type="button" class="fila boton" id="ver-disponibilidad">{contenido(icono("calendario", 28), "Ver disponibilidad", "Consulta fechas de la cabaña")}</button>
{fila("/cabana/recorrido-360/", icono("vista-360", 31), "Tour 360° de la Cabaña", "Recorrido virtual interactivo")}
{fila("/cabana/", icono("sitio-web", 29), "Sitio web de la Cabaña", "Toda la información y reservas")}
</section>
<section class="tarjeta hotel" aria-label="Hotel Zabdi">
<div class="cabeza"><img class="foto foto-hotel" src="{version('/assets/images/enlaces/hotel.webp')}" alt="Piscina del Hotel Zabdi" width="320" height="320"><div class="datos"><h2>Hotel Zabdi</h2>{lugar(MAPA_HOTEL, "Coveñas, Sucre")}</div>
<button type="button" class="desplegar" aria-expanded="false" aria-controls="mas-hotel" aria-label="Más opciones del hotel">{icono("desplegar", 21)}</button></div>
<div class="par" id="mas-hotel" hidden>{doble(HOTEL_RESERVAS, icono("calendario", 20), "Reservar habitación", fuera=True)}{doble(f"https://wa.me/{HOTEL_WHATSAPP}", icono("whatsapp-linea", 20), "WhatsApp del Hotel", fuera=True)}</div>
<div class="par">{doble("/recorrido-360/", icono("vista-360", 21), "Tour 360° del Hotel")}{doble("/", icono("sitio-web", 20), "Sitio web del Hotel")}</div>
</section>
<nav class="redes" aria-label="Redes sociales">{red(INSTAGRAM, "instagram", "Instagram de Cabaña Zabdi")}{red(TIKTOK, "tiktok", "TikTok de Cabaña Zabdi")}{red(wa_cabana, "whatsapp", "Escribir por WhatsApp a Cabaña Zabdi")}</nav>
</div>
<div class="vista" id="consulta" hidden>
<section class="tarjeta" aria-labelledby="titulo-paso">
<div class="paso-cabeza"><button type="button" class="volver" id="volver" aria-label="Volver">{icono("flecha", 22)}</button><h2 id="titulo-paso" tabindex="-1">Fechas de la cabaña</h2></div>
<div class="avance" id="avance" role="img" aria-label="Paso 1 de 3"><span></span><span></span><span></span></div>
<div class="paso">
<div class="panel">
<div class="estancia"><div id="caja-llegada"><span>Llegada</span><strong id="ver-llegada"></strong></div><div id="caja-salida"><span>Salida</span><strong id="ver-salida"></strong></div></div>
<div class="mes"><button type="button" class="cambiar-mes antes" id="mes-antes" aria-label="Mes anterior">{icono("desplegar", 20)}</button><strong id="mes" aria-live="polite"></strong><button type="button" class="cambiar-mes" id="mes-despues" aria-label="Mes siguiente">{icono("desplegar", 20)}</button></div>
<div class="rejilla semana" aria-hidden="true"><span>Do</span><span>Lu</span><span>Ma</span><span>Mi</span><span>Ju</span><span>Vi</span><span>Sá</span></div>
<div class="rejilla" id="dias"></div>
</div>
<p class="nota" id="nota-fechas" aria-live="polite"></p>
<button type="button" class="continuar boton" id="a-servicio" disabled>Continuar</button>
</div>
<div class="paso" hidden>
<button type="button" class="opcion boton" aria-pressed="false">Pasadía</button>
<button type="button" class="opcion boton" aria-pressed="false">Alojamiento</button>
<button type="button" class="opcion boton" aria-pressed="false">Evento</button>
<p class="pregunta" id="pregunta-personas">¿Cuántas personas van?</p>
<div class="panel contador"><button type="button" id="menos" aria-label="Quitar una persona">−</button><input id="personas" type="text" inputmode="numeric" maxlength="2" autocomplete="off" value="2" aria-labelledby="pregunta-personas"><button type="button" id="mas" aria-label="Agregar una persona">+</button></div>
<button type="button" class="continuar boton" id="a-nombre" disabled>Continuar</button>
</div>
<div class="paso" hidden>
<div class="caja-nombre" id="caja-nombre"><input class="campo" id="nombre" type="text" autocomplete="name" autocapitalize="words" enterkeyhint="done" maxlength="60" aria-label="Tu nombre" placeholder="Escribe tu nombre"></div>
<div class="panel resumen">
<div class="reserva"><img src="{version('/assets/images/enlaces/cabana.webp')}" alt="" width="420" height="420"><div><strong id="ver-servicio"></strong><span id="ver-personas"></span></div></div>
<div class="tramo"><div><span id="rotulo-desde"></span><strong id="ver-desde"></strong></div><div id="tramo-hasta"><span id="rotulo-hasta"></span><strong id="ver-hasta"></strong></div></div>
</div>
<a class="enviar" id="enviar" role="link" aria-disabled="true"{FUERA}>{icono("whatsapp", 24)}<span>Quiero reservar</span></a>
</div>
</section>
</div>
<div class="aire aire-final"></div>
</main>
</div>
<script>{PASOS.replace("__WHATSAPP__", WHATSAPP)}{SCRIPT}</script>
</body></html>"""


def build() -> None:
    destino = PUBLIC / "enlaces" / "index.html"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(pagina(), encoding="utf-8")
    print(f"Generada la página de enlaces en {destino}")


if __name__ == "__main__":
    build()
