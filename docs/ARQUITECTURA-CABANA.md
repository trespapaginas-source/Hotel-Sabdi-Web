# Cabaña ZABDI · Arquitectura y reglas de implementación

## Propósito

La cabaña es una unidad comercial independiente de Hotel ZABDI. Comparte el dominio, el nombre de marca y el lenguaje visual, pero no debe heredar disponibilidad, dirección, tarifas ni proceso de reserva del hotel.

## Rutas

| Ruta | Contenido |
|---|---|
| `/cabana/` | Portada, alojamiento, espacios, recorrido, calendario de estancia y condiciones confirmadas. |
| `/cabana/pasadia/` | Horario de 8:00 a. m. a 5:00 p. m., tarifas por grupo y solicitud. |
| `/cabana/eventos/` | Celebraciones, aforo máximo, tipos de evento y cotización. |
| `/cabana/recorrido-360/` | Iframe Pano.cool de la cabaña y escenas realmente disponibles. |
| `/cabana/como-llegar/` | Dirección, mapa y orientación de llegada. |

## Contenido confirmado

- Nombre comercial: Cabaña Zabdi.
- Dirección pública: Carrera 24 #8-26, Santa Verónica (Juan de Acosta), Atlántico, Colombia. El cliente pidió el 2026-12-23 no usar «Salinas del Rey» y escribir «la Cabaña ZABDI». Municipio confirmado por el cliente el 22 de diciembre de 2026.
- Distancia: aproximadamente 500 m de la playa.
- La portada incluye la sección «Qué hay cerca», antes de la ubicación: cinco destinos en zigzag (en celular una columna y en tablet dos, con la foto al lado del texto, alternando; la galería mantiene tres columnas en celular) sobre una textura de curvas de nivel. Los datos viven en `destinos.py`; las distancias y tiempos se entregaron con el encargo el 22 de diciembre de 2026.
- Seis habitaciones en dos pisos: dos en el primero y cuatro en el segundo. El tercer piso es solo zona social; la habitación que hay allí es privada y no se ofrece (cliente, 2026-12-28).
- Máximo comercial: 24 personas alojadas. No elevarlo por la capacidad teórica de cada habitación.
- Eventos: hasta 80 asistentes. Esto no amplía la capacidad de alojamiento.
- Piscina privada para adultos y niños, BBQ, jardín, zonas verdes, hamacas, terraza, balcón, sala, comedor, cocina equipada, mirador, salón para eventos, Wi-Fi y parqueadero privado para seis vehículos.
- Pet friendly sin cobro adicional.
- WhatsApp: 312 378 7799 (`https://wa.me/573123787799`). Correo: `cabanazabdi@gmail.com`.
- Alojamiento: entrada 1:30 p. m., salida 12:00 p. m., mínimo una noche.
- Pasadía: entrada 8:00 a. m., salida 5:00 p. m.

No anunciar aire acondicionado, televisor ni baño privado hasta que se confirmen. No afirmar acceso directo o propiedad frente al mar: la distancia confirmada es aproximadamente 500 m.

## Tarifas (COP)

Todos los valores son por grupo, no por persona.

### Alojamiento por noche

| Huéspedes | Tarifa base | Tarifa en meses de valor alto |
|---|---:|---:|
| 1–10 | $1.000.000 | $1.200.000 |
| 11–24 | $1.500.000 | $2.500.000 |

### Pasadía por jornada

| Personas | Tarifa base | Tarifa en meses de valor alto |
|---|---:|---:|
| 1–5 | $250.000 | $300.000 |
| 6–15 | $750.000 | $900.000 |
| 16–30 | $1.500.000 | $1.800.000 |
| 31–50 | $2.500.000 | $3.000.000 |

Grupos de pasadía superiores a 50 se cotizan directamente; no inventar tarifa. Los meses se configuran en JavaScript solo para cálculo, nunca se anuncian como “temporada alta/baja”. Si la estadía cruza de mes/temporada, sumar el precio de cada noche individualmente. La fecha de salida no es una noche cobrable.

### Anticipo y depósito

- Anticipo de reserva: 50%.
- Depósito de garantía: $200.000 para alojamiento y eventos; no aplica al pasadía.
- No hay pago en línea. No publicar números de cuenta, claves o enlaces de pago.
- La política de devolución del depósito está pendiente.

## Disponibilidad y reserva

Google Calendar de la propietaria es la fuente de disponibilidad. La web solo consulta y muestra fechas libres/ocupadas. No crea, modifica ni bloquea eventos. Las solicitudes se preparan para WhatsApp y deben indicar que la administración verificará y confirmará la reserva.

Los calendarios consultan siempre la Function; ya no hay modo de demostración. Solo en `localhost`, donde la Function no corre, se muestran días de ejemplo. Sin la variable `CABANA_ICS_URL` en Cloudflare Pages, o si Google falla, el calendario publicado queda deshabilitado con un aviso: nunca muestra fechas falsas.

La función devuelve solo `occupiedDates`, sin `SUMMARY`, `DESCRIPTION`, teléfonos o nombres. No soporta todavía RRULE/RDATE/EXDATE; en presencia de recurrencias debe fallar de forma segura y no presentar fechas como libres.

Pasadía bloquea el alojamiento de ese mismo día. La interpretación de eventos existentes debe respetar salida de alojamiento a las 12:00 p. m. y nueva entrada a la 1:30 p. m.; confirmar esta convención con el ICS real antes de producción.

## Tour 360

URL de cabaña: `https://pano.cool/p/01MA8DSNWRHWKFATDT3Z7K3C7C`. Muestra toda la propiedad, según confirmó el cliente el 2026-12-23; el visor abre en la entrada. El iframe usa proporción horizontal en escritorio y vertical en móvil; el menú lateral del proyecto Pano.cool debe limpiarse de datos de muestra antes de publicar.

## Diseño y experiencia

- Editorial, cálido, minimalista y natural; no convertirlo en una plantilla genérica de resort.
- En hotel y cabaña (pedido del cliente, 22 de diciembre de 2026): cada sección lleva solo el titular y su texto. Sin antetítulos pequeños, sin numeración decorativa (01, 02…) y sin rótulos o etiquetas encima de las fotos.
- Base cálida y blanca, tinta/café, bronce puntual, verde botánico `#52644C` y salvia `#EEF1EA` muy moderados.
- Header translúcido cálido y discreto; no glassmorphism azul ni neón.
- Titulares serif display y UI sans; sin Google Fonts/CDN.
- Paneles expansibles de modalidades en escritorio; carruseles táctiles con scroll-snap en móvil.
- Galería en tres columnas de máximo 5 fotos cada una, con formatos mezclados (4:3, 3:4 y cuadrado); para que terminen a la misma altura, cada columna lleva la misma cantidad de cada formato, sin filtros ni nombres a la vista (pedido del cliente, 22 de diciembre de 2026); visor accesible, foco visible, `Escape`, teclado y movimiento reducido. La lista está en `GALERIA`, en `cabana_builder.py`.
- Fondos pedidos por el cliente: hoja de palmera con velo blanco translúcido en la franja del recorrido 360 y video de las tres palmeras en el cierre de la portada.
- Hero y foto mirador pueden usar desplazamiento sutil en escritorio; sin parallax en móvil ni con `prefers-reduced-motion`.
- No gradients decorativos, sombras exageradas, chips excesivos ni iconos por decoración.
- Tamaño cómodo, controles de al menos 44 px y párrafos funcionales legibles.
- El footer conserva Política de privacidad y el crédito “Diseño y desarrollo por Palacio Studio” enlazado a `https://palaciostudio.com.co`.

## SEO y legales

Las páginas de la cabaña están temporalmente en `noindex,follow`; no incorporarlas al sitemap hasta revisar RNT, responsable legal, información pública y contenidos. No usar el RNT 135515 del hotel para la cabaña.
