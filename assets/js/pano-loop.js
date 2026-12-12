// Foto con movimiento suave de lado a lado; la persona puede arrastrarla (o usar las flechas del teclado)
(() => {
	const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
	// El aviso "Arrastra para mirar" desaparece apenas la persona toca o usa la foto
	document.querySelectorAll('[data-pano]').forEach((box) => {
		['pointerdown', 'keydown'].forEach((ev) => box.addEventListener(ev, () => box.classList.add('touched'), { once: true }));
	});
	const init = (box) => {
		const img = box.querySelector('img');
		let x = 0, range = 0, phase = Math.PI / 2, dragging = false, idleUntil = 0, visible = true, last = 0, startX = 0, startOff = 0;
		const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
		const draw = () => { img.style.transform = 'translate3d(' + (-x) + 'px, -50%, 0)'; };
		const measure = () => { range = Math.max(0, img.offsetWidth - box.clientWidth); x = clamp(x, 0, range); draw(); };
		const resume = (ms) => {
			idleUntil = performance.now() + ms;
			phase = range ? Math.acos(clamp(1 - 2 * x / range, -1, 1)) : Math.PI / 2;
		};
		const tick = (now) => {
			const dt = Math.min(0.05, (now - last) / 1000); last = now;
			if (!reduce && visible && !dragging && now > idleUntil && range) {
				phase += 0.32 * dt;
				x = range * (0.5 - 0.5 * Math.cos(phase));
				draw();
			}
			requestAnimationFrame(tick);
		};
		if (img.complete) measure(); else img.addEventListener('load', measure);
		window.addEventListener('resize', measure);
		if ('IntersectionObserver' in window) new IntersectionObserver((e) => { visible = e[0].isIntersecting; }).observe(box);
		box.addEventListener('pointerdown', (e) => { dragging = true; startX = e.clientX; startOff = x; box.classList.add('dragging'); box.setPointerCapture(e.pointerId); });
		box.addEventListener('pointermove', (e) => { if (!dragging) return; x = clamp(startOff - (e.clientX - startX), 0, range); draw(); });
		const end = () => { if (!dragging) return; dragging = false; box.classList.remove('dragging'); resume(2500); };
		box.addEventListener('pointerup', end);
		box.addEventListener('pointercancel', end);
		box.addEventListener('keydown', (e) => {
			if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
			e.preventDefault();
			x = clamp(x + (e.key === 'ArrowRight' ? 70 : -70), 0, range); draw(); resume(3500);
		});
		requestAnimationFrame((t) => { last = t; measure(); requestAnimationFrame(tick); });
	};
	document.querySelectorAll('[data-pano]:not([data-pano-3d])').forEach(init);
	window.zabdiPanLoop = init;
})();
