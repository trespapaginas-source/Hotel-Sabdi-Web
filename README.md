# Hotel Zabdi · Sitio web multipágina

Proyecto frontend estático para **Hotel Zabdi, Coveñas, Sucre, Colombia**. Dominio de producción previsto: `https://hotelzabdi.com`.

## Qué incluye

- Inicio: portada, franja de confianza, habitaciones, instalaciones, tres excursiones sugeridas, restaurante y Tour 360.
- Habitaciones: cuatro categorías, capacidades, tarifas de referencia y enlaces individuales de Lobby PMS.
- El hotel: instalaciones y galería.
- Restaurante: página estructurada, sin platos inventados: precios «desde» y sin mencionar la carta hasta recibirla.
- Recorrido 360: instrucciones de uso e iframe de Pano.cool.
- Ubicación: mapa, distancias y tres excursiones sugeridas.
- Cómo reservar: flujo de cuatro pasos y preguntas frecuentes.
- Política de privacidad: borrador estructural `noindex`, pendiente de revisión legal.
- 404, sitemap, robots, encabezados de caché y favicon. Estilos, scripts, logos y fotos se enlazan con `?v=` según su contenido: como `/assets` se guarda un año en el navegador, al cambiar un archivo cambia su dirección y todos reciben la versión nueva.
- Enlaces para Instagram (`/enlaces/`, `noindex`): página de una sola pantalla para celular, con video de fondo. La genera `enlaces_builder.py`, donde también se ponen las direcciones de Instagram y TikTok. «Ver disponibilidad» abre ahí mismo tres pasos (fechas, servicio y personas, nombre) y termina en un mensaje de WhatsApp a la cabaña, sin guardar datos. Consulta `/api/cabana/availability`: si el calendario no responde lo dice en pantalla, y solo en `localhost` muestra días de ejemplo.
- Cabaña ZABDI (Santa Verónica, Atlántico): cinco páginas bajo `/cabana/` — alojamiento, pasadía, eventos, recorrido 360 y cómo llegar. Calendario de consulta conectado a Google Calendar y solicitud por WhatsApp. Temporalmente en `noindex,follow`; ver `docs/ARQUITECTURA-CABANA.md` y `docs/CABANA-ANTES-DE-PUBLICAR.md`.

## Cómo previsualizar

No abras el HTML con doble clic, porque las rutas del sitio son absolutas. Desde la carpeta del proyecto ejecuta:

```bash
python3 -m http.server 8080 --directory public
```

Después abre `http://localhost:8080` en Chrome. No requiere Node, npm ni dependencias.

## Cambiar las fotos del inicio desde el navegador (solo en tu computador)

El editor de fotos existe únicamente en tu computador: nunca queda dentro de `public/` ni se publica. Desde la carpeta del proyecto ejecuta:

```bash
python3 herramientas/editor.py
```

Abre `http://localhost:8081`, haz clic en cualquier foto del inicio, elige una de tu computador, arrastra el encuadre, ajusta la proporción y pulsa **Guardar**. La foto se convierte a WebP en `public/assets/images/hotel/` y la elección se anota en `imagenes.json`, que `build.py` lee al generar las páginas. Las páginas interiores (habitaciones, el hotel, restaurante, ubicación, recorrido y cómo reservar) usan las mismas fotos del mismo tema: si cambias una en el inicio, cambia en todas.

- Para que una foto nueva aparezca en la galería, cópiala dentro de `material visual hotel/`.
- Para volver a crear todas las fotos web a partir de `imagenes.json` (por ejemplo, tras cambiar la calidad en `herramientas/editor.py`): `python3 herramientas/editor.py --generar`.

## Publicación en Cloudflare Workers

El sitio se publica solo con cada `git push` a `main` (Workers Builds, Worker `hotel-sabdi-web`). La configuración está en `wrangler.jsonc`: Cloudflare sirve `public/` y ejecuta `worker.js` únicamente para `/api/*`.

La dirección privada del calendario se agrega una sola vez en el panel: Workers & Pages → `hotel-sabdi-web` → Settings → Variables and Secrets → Add → tipo **Secret**, nombre `CABANA_ICS_URL`. No se escribe en el repositorio, que es público.

`build.py` vuelve a generar las páginas estáticas del hotel y, al final, llama a `cabana_builder.py` para generar las cinco páginas de la cabaña. Ejecuta `python3 build.py` desde la carpeta raíz del proyecto si modificas la estructura en cualquiera de los dos archivos.

`functions/api/cabana/availability.js`, que `worker.js` llama, expone la disponibilidad de la cabaña (`/api/cabana/availability`) leyendo un calendario privado mediante la variable de entorno `CABANA_ICS_URL`. La usan los calendarios de `/cabana/`, `/cabana/pasadia/`, `/cabana/eventos/` y `/enlaces/`. Sin esa variable, los de `/cabana/` se ven deshabilitados con un aviso. En `localhost` la Function no corre y se muestran días de ejemplo; en la página publicada, nunca.

## Configuración central

Edita `public/assets/js/site-config.js`:

- Dominio.
- WhatsApp/teléfono/correo del hotel.
- Enlaces generales e individuales de Lobby PMS.
- Tour 360.
- Fechas de vigencia de tarifas de temporada.
- Buscador de llegada y salida (`buscador()` en `build.py`): abre `https://engine.lobbypms.com/hotel-zabdi?lang=es&start-date=AAAA-MM-DD&end-date=AAAA-MM-DD` con las habitaciones libres.

Reemplaza al widget flotante de Lobby, que el 23 de diciembre de 2026 respondía «Access denied, domain not allowed» en hotelzabdi.com.


El WhatsApp del hotel es +57 301 426 7885. Si cambia, actualízalo en `site-config.js` y en el pie y los datos estructurados de `build.py`.

## Importante: imágenes de referencia

Las fotografías actuales son imágenes genéricas de referencia tomadas de URLs de Unsplash. Ayudan a revisar composición y jerarquía, pero **no son fotos del Hotel Zabdi**. Sustituirlas por fotos originales autorizadas antes de publicar. Ver `public/assets/images/README.md`.

El logo oficial de ZABDI está en el encabezado y el pie de las páginas del hotel y de la cabaña (`public/assets/logo/`): versión blanca para fondos oscuros y versión café para fondos claros.

## Tours: criterio de selección

Se muestran Islas de San Bernardo, Ciénaga La Caimanera e Isla Palma porque aparecen repetidamente en las ofertas públicas de operadores turísticos de Coveñas. No existe en las fuentes consultadas un ranking abierto y verificable por ventas. El contenido es orientativo, sin precios, y explica que los tours son operados por terceros. Ver `docs/FUENTES-TOURS.md`.

## No publicar hasta validar

Consulta `docs/VALIDACIONES-ANTES-DE-PUBLICAR.md`. Entre los puntos críticos están el teléfono/WhatsApp, las fotos reales, políticas del hotel, carta, tarifas/impuestos, operadores de tours y el contenido legal.

## Estructura

```text
zabdi-hotel-project/
├── build.py                  páginas del hotel (llama a cabana_builder al final)
├── cabana_builder.py         páginas de la cabaña (salinas del Rey)
├── imagenes.json             fotos del inicio elegidas con el editor
├── herramientas/             editor de fotos local (editor.py, editor.js)
├── functions/api/cabana/     Disponibilidad de la cabaña (la llama worker.js)
├── README.md
├── docs/
│   ├── CONTENIDO-Y-DATOS-HOTEL.md
│   ├── FUENTES-TOURS.md
│   ├── VALIDACIONES-ANTES-DE-PUBLICAR.md
│   ├── ARQUITECTURA-CABANA.md
│   ├── CABANA-ANTES-DE-PUBLICAR.md
│   └── ASSETS-LICENSES.md
└── public/
    ├── index.html
    ├── habitaciones/index.html
    ├── hotel/index.html
    ├── restaurante/index.html
    ├── recorrido-360/index.html
    ├── ubicacion/index.html
    ├── como-reservar/index.html
    ├── politica-de-privacidad/index.html
    ├── cabana/               alojamiento, pasadía, eventos, recorrido-360, como-llegar
    ├── 404.html
    ├── sitemap.xml
    ├── robots.txt
    ├── _headers
    ├── favicon.svg, favicon.ico, apple-touch-icon.png  (palmera del logo)
    └── assets/{css,js,images}/   # site.* (hotel) + cabana.* (cabaña)
```
