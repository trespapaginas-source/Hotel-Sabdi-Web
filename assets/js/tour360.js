// Recorrido 360: carga el visor solo cuando la persona lo toca (la página no se pone lenta en celular)
(() => {
	const wrap = document.querySelector('[data-tour-src]');
	const btn = document.querySelector('[data-tour-play]');
	if (!wrap || !btn) return;
	btn.addEventListener('click', () => {
		const frame = document.createElement('iframe');
		frame.src = wrap.getAttribute('data-tour-src');
		frame.title = 'Recorrido 360° del hotel ZABDI Coveñas';
		frame.allow = 'autoplay; xr-spatial-tracking; accelerometer; gyroscope; fullscreen';
		frame.allowFullscreen = true;
		wrap.innerHTML = '';
		wrap.appendChild(frame);
		frame.focus();
	});
})();
