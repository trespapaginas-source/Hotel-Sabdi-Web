/* ZABDI · configuración editable del Hotel Coveñas. Reemplaza PENDIENTE antes de publicar. */
window.ZABDI = {
  domain: 'https://hotelzabdi.com',
  hotelName: 'Hotel Zabdi',
  slogan: 'SIENTE · VIVE · GOZA',
  whatsapp: '573014267885', // Indicativo 57 + número, solo dígitos.
  phone: '+57 301 426 7885',
  email: 'PENDIENTE',
  address: 'Calle 10 #9-227, Coveñas, Santiago de Tolú, Sucre, Colombia',
  licence: '135515',
  generalBooking: 'https://engine.lobbypms.com/hotel-zabdi',
  rooms: {
    doble: { url: 'https://engine.lobbypms.com/hotel-zabdi/room/53775', capacity: 2, standard: 180000, holiday: 250000 },
    triple: { url: 'https://engine.lobbypms.com/room/53776', capacity: 3, standard: 250000, holiday: 300000 },
    cuadruple: { url: 'https://engine.lobbypms.com/room/53777', capacity: 4, standard: 320000, holiday: 450000 },
    quintuple: { url: 'https://engine.lobbypms.com/room/53778', capacity: 5, standard: 350000, holiday: 550000 }
  },
  holidayPeriod: { start: '2026-12-01', end: '2027-01-31' },
  tour360: 'https://pano.cool/p/01M93XXMK9Z2B1G31ZYBEJ8ZP9?embed&fullscreen=true',
  // Widget de fechas de Lobby PMS. Su posición, tema y color se definen desde el panel de Lobby.
  lobbyWidget: {
    css: 'https://app.lobbypms.com/public/css/widget/lobby-date-rage-selector.min.css?v=YexmxiDhNfum2iIvVFVJxvenj',
    js: 'https://app.lobbypms.com/public/js/widget/lobby-date-rage-selector.min.js?v=2yeJNp8KfUiKJfasdfxUTwLKH',
    apiBaseUrl: 'https://api.lobbypms.com/api/ldrs/',
    token: 'QNro8ez3b0JQjQGuyXXtAleKBXEONBU2WzzKLjhMBW0IkKhmNejXk1gy5ewy',
    lang: 'es',
  },
};
