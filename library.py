# -*- coding: utf-8 -*-
"""The folder of each artist in the music sources of Kodi."""
import json
import os
import re
import time
import unicodedata
from urllib.parse import unquote

import xbmc
import xbmcaddon
import xbmcvfs

KEPT = 15 * 60  # seconds: a scan asks for hundreds of artists, the folders are listed only once


def key(name):
    """What is left of a name to compare it with a folder: "The Beta Band" = "Beta Band", "AC/DC" = "AC DC"."""
    text = unicodedata.normalize('NFKD', re.sub('[&+]', ' and ', name)).casefold()
    text = re.sub(r',\s*the\s*$', '', re.sub(r'^\s*the\s+', '', text))
    return ''.join(c for c in text if c.isalnum()) or name.strip().casefold()


def join(folder, name):
    separator = '\\' if '\\' in folder and '://' not in folder else '/'
    return folder.rstrip('/\\') + separator + name


def _sources():
    answer = json.loads(xbmc.executeJSONRPC(json.dumps(
        {'jsonrpc': '2.0', 'id': 1, 'method': 'Files.GetSources', 'params': {'media': 'music'}})))
    found = []
    for source in (answer.get('result') or {}).get('sources') or []:
        path = source.get('file') or ''
        if path.startswith('multipath://'):
            found += [unquote(part) for part in path[len('multipath://'):].split('/') if part]
        elif path and not path.startswith(('plugin://', 'upnp://', 'addons://')):
            found.append(path)
    return found


def _folders(sources):
    """[path] of the artists: the folders inside the ones of one character (A, B, #), and the others of the source."""
    found = []
    for source in sources:
        for name in xbmcvfs.listdir(source)[0]:
            folder = join(source, name)
            if len(name) == 1:
                found += [join(folder, artist) for artist in xbmcvfs.listdir(folder)[0]]
            else:
                found.append(folder)
    return found


def _listing():
    profile = xbmcvfs.translatePath(xbmcaddon.Addon().getAddonInfo('profile'))
    kept = os.path.join(profile, 'folders.json')
    sources = _sources()
    try:
        with open(kept, encoding='utf-8') as handle:
            data = json.load(handle)
        if data['sources'] == sources and 0 <= time.time() - data['time'] < KEPT:
            return data['folders']
    except (OSError, ValueError, KeyError, TypeError):
        pass
    folders = _folders(sources)
    if folders:  # nothing: the server does not answer, ask again next time
        try:
            xbmcvfs.mkdirs(profile)
            with open(kept, 'w', encoding='utf-8') as handle:
                json.dump({'time': time.time(), 'sources': sources, 'folders': folders}, handle)
        except OSError as exc:
            xbmc.log('[metadata.mymusicscraper] {0}'.format(exc), xbmc.LOGWARNING)
    return folders


def find(artist):
    """The folder of an artist, None without one. The same name comes first, then the ones that differ in punctuation."""
    def name(folder):
        return re.split(r'[/\\]', folder)[-1]

    wanted = key(artist)
    found = [folder for folder in _listing() if key(name(folder)) == wanted]
    found.sort(key=lambda folder: name(folder).casefold() != artist.casefold())
    # two folders for the same artist: the one with information
    with_nfo = [folder for folder in found if xbmcvfs.exists(join(folder, 'artist.nfo'))] if len(found) > 1 else []
    return (with_nfo or found or [None])[0]
