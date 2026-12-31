# -*- coding: utf-8 -*-
"""artist.nfo, in the format of Kodi."""
import re
import xml.etree.ElementTree as ET

LISTS = {'genre': 'genre', 'style': 'styles', 'mood': 'moods', 'instruments': 'instruments', 'yearsactive': 'years_active'}
TEXTS = ('sortname', 'type', 'gender', 'disambiguation', 'born', 'formed', 'biography', 'died', 'disbanded')


def read(data):
    """({property: value}, [album]) of the bytes of an artist.nfo; ValueError when it is not one."""
    text = data.decode('utf-8-sig', 'replace')
    found = re.search(r'<artist\b.*</artist>', text, re.S | re.I)
    if not found:
        raise ValueError('no <artist>')
    try:
        root = ET.fromstring(re.sub('[\x00-\x08\x0b\x0c\x0e-\x1f]', '', found.group(0)))
    except ET.ParseError as exc:
        raise ValueError(str(exc))
    values = {}
    for name in TEXTS:
        value = (root.findtext(name) or '').strip()
        if value:
            values[name] = value
    for name, prop in LISTS.items():
        items = [(e.text or '').strip() for e in root.findall(name)]
        if any(items):
            values[prop] = ' / '.join(i for i in items if i)
    albums = []
    for album in root.findall('album'):
        title = (album.findtext('title') or '').strip()
        if title:
            albums.append({'title': title, 'year': (album.findtext('year') or '').strip(),
                           'musicbrainzreleasegroupid': (album.findtext('musicbrainzreleasegroupid') or '').strip()})
    return values, albums
