// Menú del celular: se abre y se cierra con el botón, con Escape y al tocar un enlace
(() => {
	const ul = document.querySelector('.header-nav-lists');
	const btn = document.querySelector('.header-hamburger-icon');
	if (!ul || !btn) return;
	const set = (open) => {
		ul.classList.toggle('show', open);
		btn.classList.toggle('show', open);
		btn.setAttribute('aria-expanded', open ? 'true' : 'false');
		btn.setAttribute('aria-label', open ? 'Cerrar el menú' : 'Abrir el menú');
		document.body.style.overflow = open ? 'hidden' : '';
	};
	btn.addEventListener('click', () => set(!ul.classList.contains('show')));
	ul.addEventListener('click', (e) => { if (e.target.closest('a')) set(false); });
	document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && ul.classList.contains('show')) { set(false); btn.focus(); } });
	window.matchMedia('(min-width: 1160px)').addEventListener('change', (e) => { if (e.matches) set(false); });
})();
