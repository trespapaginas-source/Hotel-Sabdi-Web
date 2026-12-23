# Cabaña ZABDI · Checklist antes de publicar

## Requisitos que bloquean producción

- [x] Incorporar fotografías reales de la cabaña en `public/assets/images/cabana/` (29 archivos WebP; el README de la carpeta indica la foto original de cada espacio).
- [ ] La propietaria revisa la selección de fotografías y confirma la autorización de uso. Mantener fotografías reales; no reemplazar por stock.
- [x] Fotos de «Qué hay cerca»: las cinco tienen foto. Las de La Casa Voltiá y las salinas las entregó Andrés, que confirmó que son de uso libre (detalle en `ASSETS-LICENSES.md`).
- [ ] Fotos del Sombrero Vueltiao y del volcán: su licencia (CC BY-SA) exige nombrar al autor y la web no lo muestra. Cambiarlas por fotos propias o sin esa obligación, o volver a poner el crédito.
- [ ] Mapa embebido de la portada (Google Maps, buscado por la dirección): confirmar que el pin cae en la cabaña y mencionar el mapa en la política de privacidad.
- [ ] Confirmar en el mapa las direcciones y distancias de los destinos (La Casa Voltiá publica «km 65» y el Sombrero Vueltiao figura en el «km 37») y que las salinas de Galerazamba se pueden visitar: el acceso ya se ha cerrado antes y el color rosado es de temporada.
- [ ] Si el cliente aprueba el video de cierre: optimizarlo (web y celular), guardarlo sin el sufijo `-original` y actualizar `video_fondo` en `cabana_builder.py`. El original de escritorio pesa 39 MiB y Cloudflare Pages no admite archivos de más de 25 MiB; los `-original.mp4` están fuera del repositorio.
- [x] Incorporar el logo oficial aprobado de ZABDI en el header y footer compartidos.
- [ ] Configurar `CABANA_ICS_URL` en Cloudflare Pages con el `.ics` de «Cabaña Zabdi - Reservas» (ya recibido y probado). Sin ella, los calendarios publicados no muestran reservas.
- [ ] Explicar al cliente cómo anotar reservas en «Cabaña Zabdi - Reservas»: un evento de «todo el día» por reserva, desde la llegada hasta la última noche, sin incluir el día de salida (si lo incluye, ese día sale ocupado); marcado «Ocupado», no «Disponible»; en ese calendario y no en el personal; y sin eventos repetidos, porque la consulta falla completa. Alternativa con horas: si termina a las 12:00 o antes, el día de salida queda libre.
- [ ] Con el `.ics` conectado, probar `/enlaces/` → «Ver disponibilidad» en un celular real.
- [x] Quitar el modo de demostración: los calendarios de la cabaña leen el Google Calendar real (23 de diciembre de 2026).
- [ ] Verificar el calendario en vivo en escritorio y móvil, eventos de día completo, alojamiento con salida al mediodía, pasadía y cruces de mes.
- [ ] Comprobar si el Google Calendar contiene eventos recurrentes. La función actual falla de forma segura ante RRULE/RDATE/EXDATE; ampliar el parser si se necesitan.
- [ ] Confirmar la convención de inicio y fin de eventos del calendario de la propietaria.
- [ ] Actualizar el menú lateral de Pano.cool: retirar `PANOCOOL`, `Company Name`, `info@pano.cool` y `+123 456 7890`.
- [ ] Revisar el visor 360 real en navegador, escritorio y móvil. Confirmar que la relación de aspecto vertical móvil es correcta.
- [ ] Confirmar RNT propio de la cabaña, razón social, NIT y responsable de tratamiento. No utilizar el registro del hotel.
- [x] Municipio y dirección confirmados por el cliente: Carrera 24 #8-26, Salinas del Rey (Juan de Acosta), Atlántico, Colombia.
- [ ] Aprobar política de cancelación, modificación y devolución del depósito.
- [ ] Aprobar condiciones de eventos: horario, música, decoración, proveedores, depósito, anticipo, cancelaciones y capacidad de parqueo alternativa para reuniones grandes.
- [ ] Confirmar si cocina, salón y zonas concretas están disponibles durante el pasadía.
- [ ] Confirmar reglas sobre niños, visitas no hospedadas, piscina y demás normas internas.
- [ ] Revisar que el anticipo de 50% y el depósito de $200.000 aplican a eventos, o ajustar el texto del modo eventos si no aplican.
- [ ] Validar medios y datos de pago por canal privado. No publicar números bancarios ni implementar pasarela.
- [ ] Reemplazar `noindex,follow` por `index,follow` y añadir rutas al sitemap cuando todos los requisitos legales y comerciales estén completos.

## Pruebas de aceptación

- [ ] Alojamiento no permite más de 24 personas.
- [ ] El grupo 1–10 y el grupo 11–24 aplican sus tarifas correctas.
- [ ] Pasadía usa rangos 1–5, 6–15, 16–30 y 31–50; más de 50 genera cotización directa sin cifra inventada.
- [ ] Tarifas son totales por grupo, no por huésped.
- [ ] El checkout no se cobra como noche.
- [ ] Una reserva que cruza de mes suma cada noche con su tarifa correspondiente.
- [ ] Pasadía bloquea alojamiento del mismo día.
- [ ] Los días ocupados no se pueden elegir como entrada ni como noche dentro de una estadía.
- [ ] Una fecha ocupada puede actuar como fecha de salida cuando la convención del feed indique que ese día ya queda libre para una nueva entrada.
- [ ] El botón prepara un WhatsApp con modalidad, fecha, huéspedes, tarifa/resumen y aviso de confirmación, pero no anuncia reserva confirmada.
- [ ] No hay pagos en línea ni números de cuenta publicados.
- [ ] Se prueba teclado, foco, Escape, lector de pantalla, movimiento reducido y ausencia de scroll horizontal en móvil.
- [ ] Los enlaces hotel/cabaña y las cuatro URLs de Lobby existentes siguen funcionando.
