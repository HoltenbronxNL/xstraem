# -*- coding: utf-8 -*-
"""Xstraem achtergronddienst: volgende aflevering via Up Next, of een eigen aftelling."""

import json
import time
import base64

import xbmc
import xbmcgui
import xbmcaddon

ADDON_ID = 'plugin.video.xstraem'
WIN = xbmcgui.Window(10000)

# ---------------------------------------------------------------------------
# Stream-proxy: live zenders automatisch opnieuw verbinden als ze haperen of wegvallen
# ---------------------------------------------------------------------------
import socket
import threading
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from socketserver import ThreadingMixIn

PROXY_UAS = [
    'VLC/3.0.20 LibVLC/3.0.20',
    'Kodi/21.0 (Windows NT 10.0; Win64; x64) App_Bitness/64 Version/21.0',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36',
    'mpv/0.37.0',
]


class _ProxyServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def handle_error(self, request, client_address):
        pass


class StreamProxy(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    MAX_RETRIES = 15
    STALL = 12  # seconden zonder data = haperen, opnieuw verbinden

    def log_message(self, *a):
        pass

    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        url = (q.get('u') or [''])[0]
        if not url:
            self.send_response(400)
            self.end_headers()
            return
        monitor = xbmc.Monitor()
        sent, attempt, reconnects = False, 0, 0
        while not monitor.abortRequested() and attempt < self.MAX_RETRIES:
            try:
                req = urllib.request.Request(url, headers={
                    'User-Agent': PROXY_UAS[attempt % len(PROXY_UAS)], 'Accept': '*/*', 'Connection': 'close'})
                with urllib.request.urlopen(req, timeout=self.STALL) as r:
                    if not sent:
                        self.send_response(200)
                        self.send_header('Content-Type', r.headers.get('Content-Type') or 'video/mp2t')
                        self.send_header('Cache-Control', 'no-cache')
                        self.send_header('Connection', 'close')
                        self.end_headers()
                        sent = True
                    while not monitor.abortRequested():
                        chunk = r.read(64 * 1024)
                        if not chunk:
                            break  # provider sloot de stream: opnieuw verbinden
                        try:
                            self.wfile.write(chunk)
                        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, OSError):
                            return  # kijker is gestopt
                        attempt = 0
                attempt += 1
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError) as e:
                if not sent:
                    return
                attempt += 1
            except urllib.error.HTTPError as e:
                attempt += 1
                if not sent and e.code in (401, 403, 404):
                    self._fail(e.code)
                    return
                time.sleep(2.0 if e.code in (429, 458, 509) else 0.5)  # 'te veel verbindingen': even wachten
                continue
            except (socket.timeout, urllib.error.URLError, OSError) as e:
                attempt += 1
                if not sent and attempt >= 3:
                    self._fail(502)
                    return
            reconnects += 1
            log('stream hapert, opnieuw verbinden (%d/%d)' % (attempt, self.MAX_RETRIES))
            time.sleep(min(0.5 * attempt, 4.0))
        if not sent:
            self._fail(502)

    def _fail(self, code):
        try:
            self.send_response(code)
            self.send_header('Content-Length', '0')
            self.end_headers()
        except Exception:
            pass


def start_proxy():
    for port in range(52888, 52900):
        try:
            srv = _ProxyServer(('127.0.0.1', port), StreamProxy)
        except OSError:
            continue
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        WIN.setProperty('xstraem.proxy', 'http://127.0.0.1:%d' % port)
        log('stream-proxy actief op poort %d' % port)
        return srv
    log('stream-proxy: geen vrije poort')
    return None


def log(msg):
    xbmc.log('[Xstraem service] %s' % msg, xbmc.LOGINFO)


def upnext_installed():
    return xbmc.getCondVisibility('System.AddonIsEnabled(service.upnext)')


def episode_dict(d, show, fanart=''):
    return {
        'episodeid': -1, 'tvshowid': -1, 'title': d.get('title', ''), 'season': d.get('season', 0),
        'episode': d.get('episode', 0), 'showtitle': show, 'plot': d.get('plot', ''), 'playcount': 0,
        'rating': 0, 'firstaired': '', 'runtime': d.get('runtime', 0),
        'art': {'thumb': d.get('thumb', ''), 'tvshow.poster': d.get('thumb', ''), 'tvshow.fanart': fanart},
    }


def send_upnext(info):
    data = {'current_episode': episode_dict(info['current'], info.get('show', '')),
            'next_episode': episode_dict(info['next'], info.get('show', '')),
            'play_url': info['play_url']}
    payload = base64.b64encode(json.dumps(data).encode('utf-8')).decode('ascii')
    xbmc.executeJSONRPC(json.dumps({'jsonrpc': '2.0', 'method': 'JSONRPC.NotifyAll', 'id': 1,
                                    'params': {'sender': '%s.SIGNAL' % ADDON_ID, 'message': 'upnext_data',
                                               'data': [payload]}}))
    log('Up Next-gegevens verstuurd: %s' % info['next'].get('title'))


class Player(xbmc.Player):
    def __init__(self):
        super().__init__()
        self.info = None

    def onAVStarted(self):
        self.info = None
        raw = WIN.getProperty('xstraem.next')
        if not raw:
            return
        try:
            info = json.loads(raw)
            playing = self.getPlayingFile()
        except Exception:
            return
        if info.get('playing') and info['playing'] not in playing and playing not in info['playing']:
            return
        self.info = info
        if upnext_installed():
            send_upnext(info)

    def onPlayBackEnded(self):
        info, self.info = self.info, None
        if not info or upnext_installed():
            return
        if xbmcaddon.Addon(ADDON_ID).getSetting('autonext') == 'false':
            return
        n = info['next']
        msg = '%s\nS%02dE%02d  %s\n\nStart automatisch over 10 seconden...' % (
            info.get('show') or '', n.get('season', 0), n.get('episode', 0), n.get('title', ''))
        started = time.time()
        choice = xbmcgui.Dialog().yesno('Volgende aflevering', msg, nolabel='Stoppen', yeslabel='Nu afspelen',
                                        autoclose=10000)
        if choice or (time.time() - started) >= 9.5:
            xbmc.executebuiltin('PlayMedia(%s)' % info['play_url'])

    def onPlayBackStopped(self):
        self.info = None


def library_due():
    """Dagelijks de Kodi-bibliotheek bijwerken, maar nooit tijdens het kijken."""
    addon = xbmcaddon.Addon(ADDON_ID)
    if addon.getSetting('library_auto') == 'false' or xbmc.Player().isPlaying():
        return False
    import os
    import xbmcvfs
    prof = xbmcvfs.translatePath(addon.getAddonInfo('profile'))
    if not os.path.exists(os.path.join(prof, 'library.json')):
        return False
    if os.path.exists(os.path.join(prof, 'library_running')):
        return True  # vorige keer onderbroken (Kodi afgesloten): nu afmaken
    try:
        with open(os.path.join(prof, 'library_last')) as f:
            last = int(f.read().strip() or 0)
    except Exception:
        last = 0
    return time.time() - last > 24 * 3600


if __name__ == '__main__':
    log('gestart')
    try:  # Xstraem als speler in TMDb Helper zetten (voor skins zoals Arctic Horizon, Xenon, Eminence)
        if xbmc.getCondVisibility('System.HasAddon(plugin.video.themoviedb.helper)'):
            import os
            import xbmcvfs
            folder = xbmcvfs.translatePath('special://profile/addon_data/plugin.video.themoviedb.helper/players/')
            os.makedirs(folder, exist_ok=True)
            target = os.path.join(folder, 'xstraem.json')
            if not os.path.exists(target):
                xbmc.executebuiltin('RunPlugin(plugin://%s/?action=tmdbh_install&silent=1)' % ADDON_ID)
    except Exception as e:
        log('TMDb Helper-speler: %s' % e)
    proxy = start_proxy()
    monitor = xbmc.Monitor()
    player = Player()
    started = time.time()
    while not monitor.abortRequested():
        if monitor.waitForAbort(60):
            break
        try:
            if time.time() - started > 120 and library_due():
                log('dagelijkse bibliotheek-update')
                xbmc.executebuiltin('RunPlugin(plugin://%s/?action=library_update&auto=1)' % ADDON_ID)
                started = time.time()
        except Exception as e:
            log('bibliotheek-check: %s' % e)
    if proxy:
        WIN.clearProperty('xstraem.proxy')
        try:
            proxy.shutdown()
        except Exception:
            pass
    log('gestopt')
