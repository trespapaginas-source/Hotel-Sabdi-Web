# Cabaña ZABDI · Checklist antes de publicar

## Requisitos que bloquean producción

- [ ] Recibir y copiar las 21 fotografías seleccionadas de `fotos-web/` a `public/assets/images/cabana/` según el inventario de assets. Mantener fotografías reales y autorizadas; no reemplazar por stock.
- [x] Incorporar el logo oficial aprobado de ZABDI en el header y footer compartidos.
- [ ] Recibir el enlace `.ics` de Google Calendar y configurar `CABANA_ICS_URL` como variable privada en Cloudflare Pages.
- [ ] Verificar el calendario en vivo en escritorio y móvil, eventos de día completo, alojamiento con salida al mediodía, pasadía y cruces de mes.
- [ ] Comprobar si el Google Calendar contiene eventos recurrentes. La función actual falla de forma segura ante RRULE/RDATE/EXDATE; ampliar el parser si se necesitan.
- [ ] Confirmar la convención de inicio y fin de eventos del calendario de la propietaria.
- [ ] Actualizar el menú lateral de Pano.cool: retirar `PANOCOOL`, `Company Name`, `info@pano.cool` y `+123 456 7890`.
- [ ] Revisar el visor 360 real en navegador, escritorio y móvil. Confirmar que la relación de aspecto vertical móvil es correcta.
- [ ] Confirmar RNT propio de la cabaña, razón social, NIT y responsable de tratamiento. No utilizar el registro del hotel.
- [ ] Confirmar municipio/dirección oficial; mientras tanto, mostrar únicamente Salinas del Rey, Atlántico.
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
