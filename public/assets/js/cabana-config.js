/* Configuración pública de Cabaña ZABDI. No colocar aquí secretos ni el enlace privado del calendario. */
window.ZABDI_CABANA_CONFIG = Object.freeze({
  whatsapp: "573123787799",
  displayPhone: "312 378 7799",
  email: "cabanazabdi@gmail.com",
  tour360: "https://pano.cool/p/01MA8DSNWRHWKFATDT3Z7K3C7C",
  availability: {
    /* Cambiar a "api" únicamente después de configurar CABANA_ICS_URL en Cloudflare Pages. */
    mode: "demo",
    endpoint: "/api/cabana/availability",
    demoNotice: "Vista de demostración: las fechas de ejemplo no representan disponibilidad real. Confirma la fecha por WhatsApp antes de realizar un pago."
  },
  rates: {
    /* Los meses se utilizan internamente. Los nombres de temporada no se muestran al público. */
    lowMonths: [2, 3, 5, 6, 8, 9, 11],
    stay: {
      smallGroup: { low: 1000000, high: 1200000, min: 1, max: 10 },
      largeGroup: { low: 1500000, high: 2500000, min: 11, max: 24 }
    },
    daypass: [
      { min: 1, max: 5, low: 250000, high: 300000 },
      { min: 6, max: 15, low: 750000, high: 900000 },
      { min: 16, max: 30, low: 1500000, high: 1800000 },
      { min: 31, max: 50, low: 2500000, high: 3000000 }
    ],
    deposit: 200000,
    advanceRate: 0.5
  }
});
