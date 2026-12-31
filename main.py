# -*- coding: utf-8 -*-
"""Artist scraper of Kodi that reads the information and the pictures in the folder of the artist, in the music sources.

Kodi does it by itself only when no other album artist has music in that folder: one album made by two artists is enough
for the information of both to be ignored. An artist.nfo that Kodi finds is used by Kodi and does not pass here."""
import os
import re
import sys
from urllib.parse import parse_qsl

import xbmc
import xbmcgui
import xbmcplugin
import xbmcvfs

_here = os.path.dirname(os.path.abspath(__file__))
if _here not in sys.path:
    sys.path.insert(0, _here)

import library  # noqa: E402
import nfo  # noqa: E402

PICTURES = (('folder.jpg', 'thumb'), ('fanart.jpg', 'fanart'), ('clearlogo.png', 'clearlogo'), ('banner.jpg', 'banner'))


def _log(message, level=xbmc.LOGWARNING):
    xbmc.log('[metadata.mymusicscraper] {0}'.format(message), level)


def _information(folder):
    handle = xbmcvfs.File(library.join(folder, 'artist.nfo'))
    try:
        data = bytes(handle.readBytes())
    finally:
        handle.close()
    if not data:
        return {}, []
    try:
        return nfo.read(data)
    except ValueError as exc:
        _log('{0}: artist.nfo cannot be read, only the pictures are used ({1})'.format(folder, exc))
        return {}, []


def find(handle, artist):
    folder = library.find(artist)
    if folder is None:
        _log('{0}: without a folder in the music sources'.format(artist), xbmc.LOGDEBUG)
        return
    item = xbmcgui.ListItem(artist, offscreen=True)
    item.setProperty('relevance', '1')
    xbmcplugin.addDirectoryItem(handle, folder, item, True)


def details(handle, folder):
    values, albums = _information(folder)
    here = {name.casefold(): name for name in xbmcvfs.listdir(folder)[1]}
    pictures = [(library.join(folder, here[name]), aspect) for name, aspect in PICTURES if name in here]
    item = xbmcgui.ListItem(re.split(r'[/\\]', folder)[-1], offscreen=True)
    for name, value in values.items():
        item.setProperty('artist.' + name, value)
    item.setProperty('artist.albums', str(len(albums)))
    for number, album in enumerate(albums, 1):
        for name, value in album.items():
            item.setProperty('artist.album{0}.{1}'.format(number, name), value)
    item.setProperty('artist.thumbs', str(len(pictures)))
    for number, (path, aspect) in enumerate(pictures, 1):
        for name, value in (('url', path), ('preview', path), ('aspect', aspect)):
            item.setProperty('artist.thumb{0}.{1}'.format(number, name), value)
    xbmcplugin.setResolvedUrl(handle, bool(values or pictures), item)


def run(argv):
    handle, params = int(argv[1]), dict(parse_qsl(argv[2].lstrip('?')))
    action = params.get('action')
    if action == 'find':
        find(handle, params.get('artist', ''))
    elif action == 'getdetails':
        details(handle, params['url'])
        return
    elif action == 'resolveid':  # by MusicBrainz id: not here, Kodi asks next with the name
        xbmcplugin.setResolvedUrl(handle, False, xbmcgui.ListItem(offscreen=True))
        return
    xbmcplugin.endOfDirectory(handle)  # also NfoUrl: the artist.nfo of Kodi has all the information, no address to follow


if __name__ == '__main__':
    run(sys.argv)
