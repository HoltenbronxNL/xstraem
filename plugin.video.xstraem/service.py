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


if __name__ == '__main__':
    log('gestart')
    monitor = xbmc.Monitor()
    player = Player()
    while not monitor.abortRequested():
        if monitor.waitForAbort(10):
            break
    log('gestopt')
