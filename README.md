# myMusicScraper

A Kodi artist scraper that uses only your own files: `artist.nfo`, `folder.jpg`, `fanart.jpg`, `clearlogo.png` and `banner.jpg`
in the folder of the artist, in the music sources (`Letter/Artist` or `Artist`).

Kodi reads that folder by itself only when no other album artist has music there: one album made by two artists is enough for the
information of both to be ignored. This scraper finds it by the name of the artist, without copies in an *Artist information folder*.

It has no settings, uses nothing from the internet and changes nothing in the folders. Choose it in
*Settings → Media → Music → Default provider for artist information*. For albums, *Local information only* is enough. Needs Kodi 21 or later.
