// Carta tabs
(() => {
	const tabs = document.querySelectorAll('.menu-tab');
	const panels = document.querySelectorAll('.menu-panel');
	tabs.forEach((tab) => {
		tab.addEventListener('click', () => {
			tabs.forEach((t) => { t.classList.remove('active-header'); t.setAttribute('aria-selected', 'false'); });
			panels.forEach((p) => { p.hidden = true; });
			tab.classList.add('active-header');
			tab.setAttribute('aria-selected', 'true');
			document.getElementById(tab.getAttribute('aria-controls')).hidden = false;
		});
	});
})();
