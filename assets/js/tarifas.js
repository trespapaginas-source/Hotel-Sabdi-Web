// Habitaciones: marca la tarifa de Navidad como "Vigente hoy" solo durante la temporada (1 dic 2026 al 31 ene 2027)
(() => {
	const hoy = new Date();
	const enNavidad = hoy >= new Date(2026, 11, 1) && hoy <= new Date(2027, 0, 31, 23, 59, 59);
	if (!enNavidad) return;
	document.querySelectorAll('[data-tarifa="navidad"]').forEach((el) => {
		const b = document.createElement('span');
		b.className = 'badge-vigente';
		b.textContent = 'Vigente hoy';
		el.insertBefore(b, el.firstChild);
	});
})();
