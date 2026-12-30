from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import sys

ROOT = Path(__file__).parent
PUBLIC = ROOT / 'public'

class Audit(HTMLParser):
    def __init__(self):
        super().__init__(); self.links=[]; self.ids=[]; self.h1=0
    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if tag == 'h1': self.h1 += 1
        if data.get('id'): self.ids.append(data['id'])
        for key in ('href', 'src'):
            value = data.get(key, '')
            if value.startswith('/') and not value.startswith('//') and not value.startswith('/#'):
                parsed = urlsplit(value)
                self.links.append(parsed.path or '/')

errors=[]
html_files=sorted(PUBLIC.rglob('*.html'))
for file in html_files:
    audit=Audit(); audit.feed(file.read_text(encoding='utf-8'))
    rel=file.relative_to(PUBLIC).as_posix()
    if audit.h1 != 1: errors.append(f'{rel}: expected 1 H1, found {audit.h1}')
    if len(audit.ids) != len(set(audit.ids)): errors.append(f'{rel}: duplicate IDs')
    for link in audit.links:
        target=PUBLIC / link.lstrip('/')
        if target.is_dir(): target=target / 'index.html'
        if not target.exists(): errors.append(f'{rel}: broken local path {link}')

homepage=(PUBLIC/'index.html').read_text(encoding='utf-8')
if homepage.count('class="hotel-tour-card"') != 3: errors.append('Homepage must contain exactly 3 tour cards')
if homepage.count('class="fact"') != 6: errors.append('Homepage trust strip should contain 6 facts')
for required in ['https://engine.lobbypms.com/hotel-zabdi/room/53775','https://engine.lobbypms.com/room/53776','https://engine.lobbypms.com/room/53777','https://engine.lobbypms.com/room/53778']:
    if required not in (PUBLIC/'habitaciones/index.html').read_text(encoding='utf-8'):
        errors.append(f'Missing Lobby room URL: {required}')

# Reglas esenciales del módulo de la cabaña.
cabana_pages = [
    'cabana/index.html', 'cabana/pasadia/index.html', 'cabana/eventos/index.html',
    'cabana/recorrido-360/index.html', 'cabana/como-llegar/index.html'
]
for relative in cabana_pages:
    if not (PUBLIC / relative).is_file(): errors.append(f'Missing Cabaña page: {relative}')

cabana_home = (PUBLIC / 'cabana/index.html').read_text(encoding='utf-8')
cabana_eventos = (PUBLIC / 'cabana/eventos/index.html').read_text(encoding='utf-8')
cabana_config = (PUBLIC / 'assets/js/cabana-config.js').read_text(encoding='utf-8')
cabana_js = (PUBLIC / 'assets/js/cabana.js').read_text(encoding='utf-8')
for phrase in ['24', '500 metros', '312 378 7799', 'Anticipo', 'pet friendly']:
    if phrase.lower() not in cabana_home.lower(): errors.append(f'Cabaña homepage missing required content: {phrase}')
for phrase in ['Hasta 80', '80', 'data-event-kind', 'Cotización directa']:
    if phrase.lower() not in cabana_eventos.lower(): errors.append(f'Cabaña event flow missing required content: {phrase}')
for phrase in ['1000000', '1200000', '1500000', '2500000', '250000', '300000', '900000', '1800000']:
    if phrase not in cabana_config: errors.append(f'Missing rate value in central config: {phrase}')
if 'endpoint: "/api/cabana/availability"' not in cabana_config: errors.append('Cabaña calendar must read the availability Function')
if 'if (isLocalPreview) return exampleDates();' not in cabana_js: errors.append('Example dates must be limited to localhost')
if any('calendar.google.com/calendar/ical' in p.read_text(encoding='utf-8') for p in PUBLIC.rglob('*') if p.suffix in {'.html', '.js'}): errors.append('The calendar feed URL must stay in CABANA_ICS_URL, not in public files')
if "{icon('" in cabana_home: errors.append('Unresolved icon template found in generated Cabaña HTML')
from cabana_builder import VISIBLE_EN_GOOGLE
if not VISIBLE_EN_GOOGLE and 'noindex,follow' not in cabana_home: errors.append('Cabaña pages must remain noindex until validations are complete')

if errors:
    print('\n'.join(errors)); sys.exit(1)
print(f'OK · {len(html_files)} HTML pages · local paths valid · one H1 per page · hotel Lobby links intact · 5 cabin routes · core rates and calendar safeguards verified')
