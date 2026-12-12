// Visor 360 con three.js: foto panorámica real, giro suave en bucle y se puede arrastrar.
// three.js y la foto se descargan solo cuando la página ya cargó, hay tiempo libre y la sección está cerca de la pantalla.
(() => {
	const boxes = document.querySelectorAll('[data-pano-3d]');
	if (!boxes.length) return;
	const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
	const conn = navigator.connection || {};
	const saver = conn.saveData || /(^|-)2g$/.test(conn.effectiveType || '');
	const loaded = new Promise((ok) => { if (document.readyState === 'complete') ok(); else window.addEventListener('load', ok, { once: true }); });
	const idle = () => new Promise((ok) => ('requestIdleCallback' in window) ? requestIdleCallback(ok, { timeout: 3000 }) : setTimeout(ok, 1500));
	let threeReady = null;
	const loadThree = (src) => threeReady || (threeReady = new Promise((ok, fail) => {
		if (window.THREE) return ok();
		const s = document.createElement('script');
		s.src = src; s.onload = ok; s.onerror = fail;
		document.head.appendChild(s);
	}));
	const fallback = (box) => { if (window.zabdiPanLoop) window.zabdiPanLoop(box); };

	const build = (box) => {
		const THREE = window.THREE;
		let renderer;
		try { renderer = new THREE.WebGLRenderer({ antialias: true }); } catch (e) { return fallback(box); }
		const small = window.innerWidth <= 820 || renderer.capabilities.maxTextureSize < 6144;
		const url = small ? box.dataset.srcMovil : box.dataset.src;
		renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
		renderer.outputEncoding = THREE.sRGBEncoding;
		const canvas = renderer.domElement;
		canvas.className = 'pano-canvas';
		canvas.setAttribute('aria-hidden', 'true');
		const scene = new THREE.Scene();
		const camera = new THREE.PerspectiveCamera(75, 1, 1, 1100);
		const geo = new THREE.SphereGeometry(500, 64, 40);
		geo.scale(-1, 1, 1);

		let lon = parseFloat(box.dataset.lon || '0'), lat = -4;
		let dragging = false, paused = false, idleUntil = 0, visible = true, last = 0, sx = 0, sy = 0, slon = 0, slat = 0, mouse = false;
		const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
		const resize = () => {
			const w = box.clientWidth, h = box.clientHeight;
			if (!w || !h) return;
			renderer.setSize(w, h, false);
			camera.aspect = w / h;
			camera.updateProjectionMatrix();
		};
		const render = () => {
			const phi = THREE.MathUtils.degToRad(90 - lat), th = THREE.MathUtils.degToRad(lon);
			camera.lookAt(500 * Math.sin(phi) * Math.cos(th), 500 * Math.cos(phi), 500 * Math.sin(phi) * Math.sin(th));
			renderer.render(scene, camera);
		};
		const degPerPx = () => {
			const hfov = 2 * Math.atan(Math.tan(THREE.MathUtils.degToRad(camera.fov) / 2) * camera.aspect);
			return THREE.MathUtils.radToDeg(hfov) / Math.max(1, box.clientWidth);
		};
		const tick = (now) => {
			const dt = Math.min(0.05, (now - last) / 1000); last = now;
			if (visible && !document.hidden) {
				if (!reduce && !dragging && !paused && now > idleUntil) lon += 6 * dt;
				render();
			}
			requestAnimationFrame(tick);
		};

		new THREE.TextureLoader().load(url, (tex) => {
			tex.encoding = THREE.sRGBEncoding;
			tex.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
			scene.add(new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: tex })));
			box.insertBefore(canvas, box.firstChild);
			box.classList.add('is360');
			resize();
			requestAnimationFrame((t) => { last = t; requestAnimationFrame(tick); });
		}, undefined, () => fallback(box));

		window.addEventListener('resize', resize);
		if ('IntersectionObserver' in window) new IntersectionObserver((e) => { visible = e[0].isIntersecting; }).observe(box);
		const pauseBtn = box.querySelector('.pano-pause');
		if (pauseBtn) {
			pauseBtn.addEventListener('pointerdown', (e) => e.stopPropagation());
			pauseBtn.addEventListener('click', () => {
				paused = !paused;
				pauseBtn.setAttribute('aria-pressed', paused ? 'true' : 'false');
				pauseBtn.textContent = paused ? 'Girar de nuevo' : 'Pausar giro';
			});
		}
		box.addEventListener('pointerdown', (e) => {
			dragging = true; mouse = e.pointerType === 'mouse';
			sx = e.clientX; sy = e.clientY; slon = lon; slat = lat;
			box.classList.add('dragging'); box.setPointerCapture(e.pointerId);
		});
		box.addEventListener('pointermove', (e) => {
			if (!dragging) return;
			const k = degPerPx();
			lon = slon - (e.clientX - sx) * k;
			if (mouse) lat = clamp(slat + (e.clientY - sy) * k, -50, 60);
		});
		const end = () => { if (!dragging) return; dragging = false; box.classList.remove('dragging'); idleUntil = performance.now() + 2500; };
		box.addEventListener('pointerup', end);
		box.addEventListener('pointercancel', end);
		box.addEventListener('keydown', (e) => {
			const step = { ArrowLeft: [-8, 0], ArrowRight: [8, 0], ArrowUp: [0, 6], ArrowDown: [0, -6] }[e.key];
			if (!step) return;
			e.preventDefault();
			lon += step[0]; lat = clamp(lat + step[1], -50, 60);
			idleUntil = performance.now() + 3500;
		});
	};

	boxes.forEach((box) => {
		if (saver) return fallback(box);
		const visibleNow = new Promise((ok) => {
			if (!('IntersectionObserver' in window)) return ok();
			const io = new IntersectionObserver((e) => { if (e[0].isIntersecting) { io.disconnect(); ok(); } }, { rootMargin: '300px' });
			io.observe(box);
		});
		Promise.all([loaded, visibleNow]).then(idle).then(() => loadThree(box.dataset.three)).then(() => build(box)).catch(() => fallback(box));
	});
})();
