"""Políticas de privacidad, reservas y cookies del Hotel Zabdi y la Cabaña Zabdi.

Los datos legales van en LEGAL. Lo que esté vacío no se muestra en la página.
Los plazos de cancelación y devolución los debe aprobar el cliente (docs/VALIDACIONES-ANTES-DE-PUBLICAR.md).
"""

VIGENCIA = "29 de diciembre de 2026"

LEGAL = {
    "Razón social": "Hotel y Turismo del Caribe S.A.S.",
    "NIT": "901.482.018-8",
    "Registro Nacional de Turismo del Hotel Zabdi": "135515",
    "Registro Nacional de Turismo de la Cabaña Zabdi": "",   # propio de la cabaña; no usar el del hotel
    "Correo": "hytcaribe@gmail.com",
    "Notificaciones judiciales": "hytcaribe@gmail.com",
}
RNT_HOTEL = LEGAL["Registro Nacional de Turismo del Hotel Zabdi"]
RNT_CABANA = LEGAL["Registro Nacional de Turismo de la Cabaña Zabdi"]
SIC = '<a href="https://www.sic.gov.co" target="_blank" rel="noopener">Superintendencia de Industria y Comercio</a>'


def linea_empresa(rnt: str) -> str:
    """Identificación de la empresa para el pie de página (Ley 1480 de 2011, art. 50; Decreto 1836 de 2021)."""
    registro = f", Registro Nacional de Turismo {rnt}" if rnt else ""
    return f'{LEGAL["Razón social"]}, NIT {LEGAL["NIT"]}{registro}. <a href="mailto:{LEGAL["Correo"]}">{LEGAL["Correo"]}</a>'

WHATSAPP_HOTEL = '<a href="https://wa.me/573014267885" target="_blank" rel="noopener">+57 301 426 7885</a>'
WHATSAPP_CABANA = '<a href="https://wa.me/573123787799" target="_blank" rel="noopener">+57 312 378 7799</a>'


def _datos_legales() -> str:
    enlace = lambda campo, valor: f'<a href="mailto:{valor}">{valor}</a>' if "@" in valor else valor
    filas = "".join(f"<li>{campo}: {enlace(campo, valor)}</li>" for campo, valor in LEGAL.items() if valor)
    return f"<ul>{filas}</ul>" if filas else ""


def privacidad() -> str:
    return f'''
<h2>Quién cuida tus datos</h2>
<p>{LEGAL["Razón social"]} opera el Hotel Zabdi (Calle 10 #9-227, Coveñas, Sucre) y la Cabaña Zabdi (Carrera 24 #8-26, Santa Verónica, Juan de Acosta, Atlántico), y es responsable de los datos que nos compartes, según la Ley 1581 de 2012.</p>
{_datos_legales()}
<p>Para cualquier asunto sobre tus datos, escríbenos a ese correo o por WhatsApp: {WHATSAPP_HOTEL} para el hotel o {WHATSAPP_CABANA} para la cabaña.</p>

<h2>Qué datos usamos</h2>
<ul>
<li><strong>Cuando nos escribes por WhatsApp:</strong> tu nombre, tu número, las fechas, cuántas personas vienen y lo que nos cuentes en la conversación.</li>
<li><strong>Cuando reservas en línea una habitación del hotel:</strong> los datos que llenas en el sistema de reservas Lobby PMS, que tiene sus propias condiciones de privacidad.</li>
<li><strong>Cuando te alojas:</strong> los datos y documentos necesarios para el registro de huéspedes.</li>
<li><strong>Cuando visitas esta página:</strong> datos técnicos como la dirección IP, el tipo de navegador y las páginas vistas, para proteger el sitio y contar visitas.</li>
</ul>
<p>El calendario de la cabaña calcula el valor en tu propio celular o computador. Las fechas y el número de personas solo nos llegan si envías el mensaje por WhatsApp.</p>

<h2>Para qué los usamos</h2>
<ul>
<li>Responder tus preguntas y enviarte cotizaciones.</li>
<li>Hacer, cambiar o cancelar tu reserva, y registrar pagos y devoluciones.</li>
<li>Atenderte durante la estadía, el pasadía o el evento.</li>
<li>Cumplir las obligaciones legales, contables y de registro de huéspedes.</li>
</ul>
<p>Al escribirnos o reservar, nos autorizas a usar tus datos para estos fines. Si algún día queremos enviarte promociones o publicar una foto tuya, te pediremos permiso antes.</p>

<h2>Con quién los compartimos</h2>
<p>No vendemos tus datos. Los conocen los servicios que usamos para atenderte: WhatsApp para los mensajes, Lobby PMS para las reservas del hotel, Google para los mapas y el calendario de la cabaña, y Cloudflare para mantener la página en línea. Algunos guardan información en otros países. También podemos entregarlos a una autoridad cuando la ley lo exija.</p>

<h2>Datos de niños, niñas y adolescentes</h2>
<p>Pedimos los datos de menores de edad solo cuando hacen falta para la estadía, y debe entregarlos su madre, su padre o el adulto responsable.</p>

<h2>Tus derechos</h2>
<p>Puedes conocer tus datos, corregirlos, pedir prueba de la autorización, saber cómo los hemos usado, retirar tu permiso o pedir que los eliminemos cuando no exista una obligación legal de conservarlos. Consultarlos es gratis.</p>
<ul>
<li><strong>Consultas:</strong> respondemos en máximo 10 días hábiles. Si necesitamos más tiempo te avisamos, y la respuesta llega en los 5 días hábiles siguientes.</li>
<li><strong>Reclamos para corregir o eliminar datos:</strong> respondemos en máximo 15 días hábiles, que se pueden ampliar 8 más si te explicamos el motivo.</li>
</ul>
<p>En tu mensaje cuéntanos tu nombre, qué necesitas y cómo responderte. Si no quedas conforme, puedes acudir a la {SIC}.</p>

<h2>Cuánto tiempo los guardamos</h2>
<p>Los guardamos mientras hagan falta para tu reserva y durante el tiempo que exijan las normas contables y legales. Después los eliminamos.</p>

<h2>Vigencia</h2>
<p>Esta política rige desde el {VIGENCIA}. Si cambia, publicaremos aquí la nueva versión. Consulta también la <a href="/politica-de-cookies/">política de cookies</a> y la <a href="/politica-de-reservas/">política de reservas</a>.</p>
'''


def reservas() -> str:
    return f'''
<h2>Habitaciones del hotel</h2>
<ul>
<li>La reserva se hace en línea, desde esta página. Queda confirmada cuando recibes la confirmación.</li>
<li>El precio es por habitación y por noche. Aplican el total y las condiciones que aceptas al terminar la reserva. Si tienes dudas sobre pagos, horarios o cancelación, pregúntanos antes de reservar.</li>
<li>El desayuno (desde $12.000 por persona) y el almuerzo (desde $20.000 por persona) se pagan aparte.</li>
</ul>
<p>Si necesitas ayuda con tu reserva, escríbenos al {WHATSAPP_HOTEL}.</p>

<h2>Estadía en la cabaña</h2>
<ul>
<li>La solicitud que envías desde la página no aparta la fecha. La reserva queda en firme cuando te confirmamos por WhatsApp y recibimos el anticipo del 50 %.</li>
<li>El saldo se paga a más tardar al ingresar.</li>
<li>El ingreso es desde la 1:30 p. m. y la salida hasta las 12:00 p. m. La estadía mínima es de una noche.</li>
<li>Se pueden alojar hasta 24 personas. El precio depende de la fecha y del tamaño del grupo que nos informes.</li>
<li>Las mascotas son bienvenidas y no pagan.</li>
</ul>

<h2>Depósito de garantía</h2>
<p>Para las estadías en la cabaña pedimos un depósito de $200.000. Lo devolvemos completo en los 3 días hábiles siguientes a la salida, después de revisar la cabaña. Si hay un daño, te mostramos cuál es y cuánto cuesta antes de descontarlo. Los pasadías no pagan depósito.</p>

<h2>Pasadía</h2>
<p>El pasadía va de 8:00 a. m. a 5:00 p. m. y se cobra por grupo. Se aparta con el 50 % y el saldo se paga al ingresar. Para más de 50 personas hacemos una cotización.</p>

<h2>Eventos</h2>
<p>Recibimos hasta 80 invitados, y hasta 24 pueden quedarse a dormir. Cada evento tiene su propia cotización, con el precio, el horario, el montaje, los pagos y la cancelación. Esas condiciones son las que aplican.</p>

<h2>Cambios y cancelaciones en la cabaña</h2>
<p>Estos plazos aplican para estadías y pasadías, y se cuentan hasta el día de llegada:</p>
<div class="table-wrap"><table class="price-table"><thead><tr><th>Cuándo nos avisas</th><th>Qué pasa con tu anticipo</th></tr></thead><tbody>
<tr><td>15 días antes o más</td><td>Te lo devolvemos completo</td></tr>
<tr><td>Entre 7 y 14 días antes</td><td>Te devolvemos la mitad, o cambias la fecha una vez sin costo</td></tr>
<tr><td>Menos de 7 días antes, o si no llegas</td><td>No se devuelve</td></tr>
</tbody></table></div>
<p>El cambio de fecha depende de la disponibilidad y del precio de los días nuevos. Si una situación de fuerza mayor impide el viaje, o si somos nosotros quienes no podemos recibirte, eliges entre otra fecha o la devolución completa.</p>
<p>Para cambiar o cancelar, escríbenos al {WHATSAPP_CABANA}. Cuenta la fecha en que enviaste el mensaje.</p>

<h2>Derecho de retracto</h2>
<p>Si reservaste a distancia, puedes arrepentirte en los 5 días hábiles siguientes y te devolvemos todo lo pagado en máximo 15 días calendario. Este derecho, del artículo 47 de la Ley 1480 de 2011, no aplica cuando el servicio empieza antes de cumplirse 5 días desde la reserva. Cuando aplica, está por encima de la tabla anterior.</p>

<h2>Menores de edad</h2>
<p>Los menores deben estar acompañados por un adulto responsable, también en la piscina. Rechazamos la explotación sexual de niñas, niños y adolescentes, que en Colombia es delito, y la denunciamos ante las autoridades (Ley 679 de 2001).</p>

<h2>Vigencia</h2>
<p>Estas condiciones rigen desde el {VIGENCIA} para las reservas nuevas. Nada de lo que dicen limita tus derechos como consumidor.</p>
'''


def cookies() -> str:
    return f'''
<h2>Qué es una cookie</h2>
<p>Es un archivo pequeño que una página guarda en tu navegador para recordar algo, por ejemplo que ya pasaste un control de seguridad.</p>

<h2>Qué usa esta página</h2>
<div class="table-wrap"><table class="price-table"><thead><tr><th>Cookie</th><th>Para qué sirve</th><th>Duración</th></tr></thead><tbody>
<tr><td>cf_clearance, de Cloudflare</td><td>Protege el sitio de programas automáticos</td><td>Hasta un año</td></tr>
</tbody></table></div>
<p>Es una cookie de seguridad. No usamos cookies de publicidad. Las visitas las contamos con una herramienta de Cloudflare que funciona sin cookies.</p>

<h2>Servicios de otras empresas</h2>
<p>Algunas secciones muestran contenido de otros servicios, que pueden guardar sus propias cookies cuando los usas:</p>
<ul>
<li>Google Maps, en los mapas de ubicación.</li>
<li>El visor de los recorridos 360, de pano.cool.</li>
<li>Lobby PMS, cuando buscas fechas o reservas una habitación.</li>
<li>WhatsApp, cuando abres una conversación con nosotros.</li>
</ul>
<p>Cada uno tiene su propia política.</p>

<h2>Cómo borrarlas o bloquearlas</h2>
<p>Puedes hacerlo en la configuración de tu navegador, en la sección de privacidad. Si bloqueas la cookie de seguridad, es posible que el sitio te pida comprobar que eres una persona.</p>

<h2>Vigencia</h2>
<p>Esta política rige desde el {VIGENCIA}. Si empezamos a usar otras cookies, la actualizaremos y te pediremos permiso cuando haga falta. Consulta también la <a href="/politica-de-privacidad/">política de privacidad</a>.</p>
'''
