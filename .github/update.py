"""Cache only the public profile chart. No API credentials are sent."""
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree as ET
import re

base = 'https://github-profile-summary-cards.vercel.app/api/cards/profile-details'
cards = {}
for mode, theme in [('light', 'github'), ('dark', 'github_dark')]:
    with urlopen(f'{base}?username=rkdora&name=rkdora&theme={theme}', timeout=35) as response:
        data = response.read(250001)
    root = ET.fromstring(data)
    tags = {'svg', 'g', 'text', 'style', 'rect', 'path', 'line', 'clipPath', 'defs', 'tspan', 'title', 'desc'}
    labels = [x.text or '' for x in root.iter('{http://www.w3.org/2000/svg}text')]
    if (len(data) > 250000 or labels[:1] != ['rkdora']
            or not any('Contributions on GitHub' in s for s in labels)
            or not any('contributions in the last year' in s for s in labels)
            or root.get('viewBox') != '0 0 700 200'):
        raise ValueError('Unexpected profile chart')
    if re.search(rb'<!|<\?|@import|url\(\s*[^#]', data, re.I):
        raise ValueError('Unexpected markup')
    for item in root.iter():
        if item.tag.split('}')[-1] not in tags or any(
            k.lower().startswith('on') or k.endswith('href') for k in item.attrib
        ):
            raise ValueError('Unexpected SVG content')
    cards[Path(f'assets/activity-{mode}.svg')] = data

for path, data in cards.items():
    path.write_bytes(data)
