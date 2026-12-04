# -*- coding: utf-8 -*-
"""Xstraem 3 - Xtream Codes IPTV add-on voor Kodi 20/21 (Python 3)."""

import io
import os
import re
import sys
import json
import time
import math
import random
import base64
import hashlib
import datetime
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

import xbmc
import xbmcgui
import xbmcplugin
import xbmcaddon
import xbmcvfs

HANDLE = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].lstrip('-').isdigit() else -1
BASE = sys.argv[0]
ADDON = xbmcaddon.Addon()
ADDON_PATH = xbmcvfs.translatePath(ADDON.getAddonInfo('path'))
PROFILE = xbmcvfs.translatePath(ADDON.getAddonInfo('profile'))
CACHE_DIR = os.path.join(PROFILE, 'cache')
FANART = os.path.join(ADDON_PATH, 'fanart.jpg')
if not os.path.exists(FANART):
    FANART = os.path.join(ADDON_PATH, 'icon.jpg')
for _d in (PROFILE, CACHE_DIR):
    if not os.path.exists(_d):
        os.makedirs(_d)


def setting(key, default=''):
    v = ADDON.getSetting(key)
    return v if v != '' else default


def setting_bool(key, default=False):
    v = ADDON.getSetting(key)
    return default if v == '' else v.lower() == 'true'


def setting_int(key, default):
    try:
        return int(ADDON.getSetting(key))
    except Exception:
        return default


XTREAM_LINK_RE = re.compile(r'^(https?://[^/]+)/(?:get|player_api)\.php\?.*?username=([^&]+).*?password=([^&]+)', re.I)


def _load_profiles():
    try:
        with open(os.path.join(PROFILE, 'profiles.json'), 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {'active': -1, 'list': []}


def _resolve_source():
    """Bepaalt de actieve bron: het standaardprofiel uit de instellingen of een extra profiel."""
    profs = _load_profiles()
    act = profs.get('active', -1)
    if 0 <= act < len(profs.get('list', [])):
        p = profs['list'][act]
        src = dict(p)
    else:
        src = {'name': 'Standaard', 'type': 'm3u' if setting('source_type', '0') == '1' else 'xtream',
               'server': setting('server'), 'username': setting('username'), 'password': setting('password'),
               'm3u_url': setting('m3u_url'), 'epg_url': setting('epg_url')}
    src = {k: (v.strip() if isinstance(v, str) else v) for k, v in src.items()}
    if src.get('type') == 'm3u':
        m = XTREAM_LINK_RE.match(src.get('m3u_url') or '')
        if m:  # M3U-link met Xtream-gegevens: gebruik de rijkere Xtream-API
            src.update({'type': 'xtream', 'server': m.group(1), 'username': urllib.parse.unquote(m.group(2)),
                        'password': urllib.parse.unquote(m.group(3))})
    srv = (src.get('server') or '').rstrip('/')
    if srv and not srv.startswith('http'):
        srv = 'http://' + srv
    src['server'] = srv
    return src


SOURCE = _resolve_source()
MODE = SOURCE.get('type', 'xtream')
SERVER = SOURCE.get('server', '')
USER = SOURCE.get('username', '')
PASS = SOURCE.get('password', '')
M3U_URL = SOURCE.get('m3u_url', '')
EPG_URL = SOURCE.get('epg_url', '')
AUTONEXT = setting_bool('autonext', True)
DOWNLOAD_PATH = setting('download_path').strip() or os.path.join(PROFILE, 'downloads')
LIB_ROOT = setting('library_path').strip() or os.path.join(PROFILE, 'library')
LIB_MOVIES = os.path.join(LIB_ROOT, 'Films')
LIB_SHOWS = os.path.join(LIB_ROOT, 'Series')
COUNTRIES = [c.strip().upper() for c in setting('countries', 'NL,BE,DE,UK,EN,US').split(',') if c.strip()]
PAGE_SIZE = max(10, setting_int('page_size', 40))
CACHE_TTL = max(1, setting_int('cache_hours', 12)) * 3600
EPG_IN_LIST = setting_bool('epg_in_list', True)
LIVE_TS = setting_bool('live_ts', False)
TIMESHIFT = setting_bool('timeshift', True)
PROXY = setting_bool('proxy', True)
HIDE_ADULT = setting_bool('hide_adult', True)
ADULT_PIN = setting('adult_pin').strip()
TMDB_KEY = setting('tmdb_key').strip() or 'f090bb54758cabf231fb605d3e3e0468'

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Xstraem/3.0'
ACCENT = 'FF6FA8FF'
DIM = 'FF9AA4B2'

COUNTRY_NAMES = {
    'NL': 'Nederland', 'BE': 'Belgie', 'DE': 'Duitsland', 'UK': 'Verenigd Koninkrijk',
    'GB': 'Verenigd Koninkrijk', 'EN': 'Engelstalig', 'US': 'Verenigde Staten', 'USA': 'Verenigde Staten',
    'FR': 'Frankrijk', 'ES': 'Spanje', 'IT': 'Italie', 'PT': 'Portugal', 'IE': 'Ierland',
    'DK': 'Denemarken', 'SE': 'Zweden', 'NO': 'Noorwegen', 'FI': 'Finland', 'AT': 'Oostenrijk',
    'CH': 'Zwitserland', 'PL': 'Polen', 'CZ': 'Tsjechie', 'HU': 'Hongarije', 'RO': 'Roemenie',
    'BG': 'Bulgarije', 'GR': 'Griekenland', 'TR': 'Turkije', 'RU': 'Rusland', 'UA': 'Oekraine',
    'AL': 'Albanie', 'ALB': 'Albanie', 'RS': 'Servie', 'HR': 'Kroatie', 'BA': 'Bosnie',
    'CA': 'Canada', 'MX': 'Mexico', 'BR': 'Brazilie', 'AR': 'Arabisch', 'IN': 'India',
    'PK': 'Pakistan', 'AU': 'Australie', 'NZ': 'Nieuw-Zeeland', 'MT': 'Malta', 'CY': 'Cyprus',
    'IR': 'Iran', 'AF': 'Afghanistan', 'KU': 'Koerdisch', 'LAT': 'Latijns-Amerika',
}
CAT_RE = re.compile(r'^\s*\|?\s*([A-Za-z]{2,3})\s*\|')
ADULT_RE = re.compile(r'xxx|adult|18\+|porn|\bsex', re.I)
SPORT_CAT_RE = re.compile(r'sport|ppv|dazn|espn|viaplay|event|voetbal|football|soccer|f1|ufc|boxing|nba|nfl', re.I)
EVENT_CAT_RE = re.compile(r'ppv|event', re.I)
NO_EVENT_RE = re.compile(r'no event|geen event|ended|\bend\b|offline|not live|no stream|coming soon|no live|standby', re.I)
EVENT_NAME_RE = re.compile(r'\d{1,2}[:.h]\d{2}|\bvs\.?\b|\sv\s|\s-\s\S', re.I)
PREFIX_RE = re.compile(r'^(\s*\|?\s*[A-Za-z]{2,3}\s*(\||\s-\s|:)\s*)+')
HEADER_RE = re.compile(r'^\s*[#=*\-_~]{2,}.*[#=*\-_~]{2,}\s*$')
KEEP_UPPER = {'II', 'III', 'IV', 'VI', 'VII', 'VIII', 'IX', 'XL', 'UK', 'US', 'USA', 'NL', 'HD', 'UHD', 'FHD',
              'SD', '4K', '8K', 'TV', 'NPO', 'RTL', 'SBS', 'CSI', 'FBI', 'NCIS', 'DC', 'NYPD', 'LA', 'BBC',
              'HBO', 'MTV', 'ESPN', 'CNN', 'NBA', 'NFL', 'UFC', 'WWE', 'F1', 'MCU', 'AI', 'ID', 'CIA', 'NOS',
              'PPV', 'BTN', 'NHL', 'MLB', 'MLS', 'UEFA', 'FIFA', 'KNVB', 'PSV', 'AZ', 'DAZN', 'TNT',
              'BT', 'ATP', 'WTA', 'PGA', 'NCAA', 'VS', 'GP', 'MOTOGP', 'WRC', 'IBU', 'ISU', 'AFC', 'FC', 'SC'}
DAYS = ['maandag', 'dinsdag', 'woensdag', 'donderdag', 'vrijdag', 'zaterdag', 'zondag']
MONTHS = ['januari', 'februari', 'maart', 'april', 'mei', 'juni', 'juli', 'augustus', 'september',
          'oktober', 'november', 'december']


# ---------------------------------------------------------------------------
# Basis
# ---------------------------------------------------------------------------
def log(msg):
    xbmc.log('[Xstraem] %s' % msg, xbmc.LOGINFO)


def notify(msg, ms=3000):
    xbmcgui.Dialog().notification('Xstraem', msg, os.path.join(ADDON_PATH, 'icon.jpg'), ms)


def build_url(**kw):
    return BASE + '?' + urllib.parse.urlencode({k: v for k, v in kw.items() if v is not None})


def http_get(url, timeout=45):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def http_json(url, timeout=45):
    return json.loads(http_get(url, timeout).decode('utf-8', 'replace'))


def cache_peek(key):
    """Geeft bewaarde data terug zonder iets op te halen (None als er nog niets is)."""
    path = os.path.join(CACHE_DIR, hashlib.md5(key.encode('utf-8')).hexdigest() + '.json')
    if os.path.exists(path):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return None
    return None


def cached(key, ttl, fn):
    path = os.path.join(CACHE_DIR, hashlib.md5(key.encode('utf-8')).hexdigest() + '.json')
    fresh = os.path.exists(path) and (time.time() - os.path.getmtime(path) < ttl)
    if fresh:
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            pass
    try:
        data = fn()
    except Exception as e:
        log('fetch mislukt (%s): %s' % (key[:80], e))
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        raise
    try:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f)
    except Exception:
        pass
    return data


def api_url(extra=''):
    u = '%s/player_api.php?username=%s&password=%s' % (
        SERVER, urllib.parse.quote(USER), urllib.parse.quote(PASS))
    return u + ('&' + extra if extra else '')


def api(extra='', ttl=None, timeout=45):
    ttl = CACHE_TTL if ttl is None else ttl
    return cached('api|%s|%s|%s' % (SERVER, USER, extra), ttl, lambda: http_json(api_url(extra), timeout))


def pmap(fn, items, workers=5):
    """Parallel, maar beperkt (providers blokkeren bij te veel verbindingen) en foutbestendig."""
    if not items:
        return []

    def safe(x):
        try:
            return fn(x)
        except Exception as e:
            log('pmap: %s' % e)
            return None
    with ThreadPoolExecutor(max_workers=workers) as ex:
        return list(ex.map(safe, items))


def b64(s):
    if not s:
        return ''
    try:
        return base64.b64decode(s).decode('utf-8', 'replace')
    except Exception:
        return s


def to_float(v):
    try:
        return float(v)
    except Exception:
        return 0.0


def first(v):
    if isinstance(v, list):
        return v[0] if v else ''
    return v or ''


def norm(text):
    """Superscript/speciale letters (zoals 'ᴿᴬᵂ') omzetten naar gewone tekst die elk Kodi-lettertype kan tonen."""
    t = unicodedata.normalize('NFKC', text or '')
    return ''.join(ch for ch in t if unicodedata.category(ch) not in ('So', 'Sk', 'Cc', 'Cf', 'Co', 'Cn')).strip()


def clean_name(name):
    name = norm(name)
    return re.sub(r'\s+', ' ', PREFIX_RE.sub('', name or '')).strip() or (name or '')


def pretty_title(name):
    n = clean_name(name)
    if n.upper() != n:
        return n
    words = []
    for w in n.split(' '):
        core = re.sub(r'[^A-Za-z0-9]', '', w)
        if core.upper() in KEEP_UPPER or any(ch.isdigit() for ch in core):
            words.append(w)
        else:
            words.append(w.capitalize())
    return ' '.join(words)


def nl_day(ts):
    d = datetime.datetime.fromtimestamp(ts)
    today = datetime.date.today()
    if d.date() == today:
        return 'Vandaag'
    if d.date() == today - datetime.timedelta(days=1):
        return 'Gisteren'
    return '%s %d %s' % (DAYS[d.weekday()].capitalize(), d.day, MONTHS[d.month - 1])


def cat_country(name):
    m = CAT_RE.match(name or '')
    return m.group(1).upper() if m else ''


def is_adult(cat_name='', item=None):
    if item is not None and str(item.get('is_adult', '0')) == '1':
        return True
    return bool(ADULT_RE.search(cat_name or ''))


def country_label(code):
    return COUNTRY_NAMES.get(code, code or 'Internationaal')


_TRAILER_PLAYER = []


def trailer_player():
    """Kies welke add-on trailers afspeelt: de officiele YouTube-add-on, of TMDbM Trailers (YouTube zonder extra's)."""
    if not _TRAILER_PLAYER:
        if xbmc.getCondVisibility('System.HasAddon(plugin.video.youtube)'):
            _TRAILER_PLAYER.append('plugin://plugin.video.youtube/play/?video_id=%s')
        elif xbmc.getCondVisibility('System.HasAddon(tmdbm.trailers)'):
            _TRAILER_PLAYER.append('plugin://tmdbm.trailers/play?video_id=%s')
        else:
            _TRAILER_PLAYER.append('plugin://plugin.video.youtube/play/?video_id=%s')
    return _TRAILER_PLAYER[0]


def yt_trailer(t):
    t = (t or '').strip()
    if not t:
        return ''
    m = re.search(r'(?:v=|youtu\.be/|embed/|video_id=)([\w-]{11})', t)
    vid = m.group(1) if m else (t if re.match(r'^[\w-]{11}$', t) else '')
    return trailer_player() % vid if vid else ''


# ---------------------------------------------------------------------------
# ListItems
# ---------------------------------------------------------------------------
def set_info(li, d):
    try:
        t = li.getVideoInfoTag()
    except Exception:
        t = None
    if t is None:
        legacy = {k: d[k] for k in ('title', 'plot', 'year', 'rating', 'duration', 'trailer',
                                     'mediatype', 'season', 'episode', 'tvshowtitle') if d.get(k)}
        if d.get('genres'):
            legacy['genre'] = ' / '.join(d['genres'])
        li.setInfo('video', legacy)
        return
    calls = [
        ('title', t.setTitle, str), ('plot', t.setPlot, str), ('year', t.setYear, int),
        ('rating', t.setRating, float), ('genres', t.setGenres, list),
        ('directors', t.setDirectors, list), ('duration', t.setDuration, int),
        ('trailer', t.setTrailer, str), ('mediatype', t.setMediaType, str),
        ('tvshowtitle', t.setTvShowTitle, str), ('season', t.setSeason, int),
        ('episode', t.setEpisode, int), ('premiered', t.setPremiered, str),
        ('dateadded', t.setDateAdded, str),
    ]
    for key, fn, cast in calls:
        v = d.get(key)
        if v in (None, '', [], 0, 0.0) and key not in ('season', 'episode'):
            continue
        if v is None:
            continue
        try:
            fn(cast(v))
        except Exception:
            pass
    extra = [
        ('votes', t.setVotes, int), ('mpaa', t.setMpaa, str), ('tagline', t.setTagLine, str),
        ('studios', t.setStudios, list), ('countries', t.setCountries, list), ('imdb', t.setIMDBNumber, str),
        ('writers', t.setWriters, list), ('originaltitle', t.setOriginalTitle, str), ('aired', t.setFirstAired, str),
    ]
    for key, fn, cast in extra:
        if d.get(key):
            try:
                fn(cast(d[key]))
            except Exception:
                pass
    if d.get('uniqueids'):
        try:
            t.setUniqueIDs({k: str(v) for k, v in d['uniqueids'].items() if v}, 'tmdb')
        except Exception:
            pass
    if d.get('cast'):
        try:
            actors = []
            for i, c in enumerate(d['cast'][:20]):
                if isinstance(c, dict):
                    actors.append(xbmc.Actor(c.get('name', ''), c.get('role', ''), i, c.get('thumb', '')))
                elif str(c).strip():
                    actors.append(xbmc.Actor(str(c).strip()))
            t.setCast(actors)
        except Exception:
            pass


def make_item(label, art=None, info=None, playable=False, menu=None):
    li = xbmcgui.ListItem(label, offscreen=True)
    a = {'fanart': FANART}
    if art:
        a.update({k: v for k, v in art.items() if v})
    li.setArt(a)
    if info:
        set_info(li, info)
    if playable:
        li.setProperty('IsPlayable', 'true')
    if menu:
        li.addContextMenuItems(menu)
    return li


def add(label, url, folder=True, art=None, info=None, menu=None, icon=None, playable=None):
    if icon and not art:
        art = {'icon': icon, 'thumb': icon}
    if playable is None:
        playable = not folder
    li = make_item(label, art, info, playable=playable, menu=menu)
    xbmcplugin.addDirectoryItem(HANDLE, url, li, isFolder=folder)


def note(text):
    add('[COLOR %s]%s[/COLOR]' % (DIM, text), build_url(action='noop'), folder=False, playable=False)


def end(content='files', sort=None, cache=True):
    xbmcplugin.setContent(HANDLE, content)
    for s in (sort or [xbmcplugin.SORT_METHOD_UNSORTED]):
        xbmcplugin.addSortMethod(HANDLE, s)
    xbmcplugin.endOfDirectory(HANDLE, cacheToDisc=cache)


MOVIE_SORTS = [xbmcplugin.SORT_METHOD_UNSORTED, xbmcplugin.SORT_METHOD_LABEL,
               xbmcplugin.SORT_METHOD_VIDEO_RATING, xbmcplugin.SORT_METHOD_VIDEO_YEAR,
               xbmcplugin.SORT_METHOD_DATEADDED]


# ---------------------------------------------------------------------------
# Opslag: favorieten & geschiedenis
# ---------------------------------------------------------------------------
def _load(name, default):
    try:
        with open(os.path.join(PROFILE, name), 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return default


def _save(name, data):
    try:
        with open(os.path.join(PROFILE, name), 'w', encoding='utf-8') as f:
            json.dump(data, f)
    except Exception:
        pass


def fav_key(kind, iid):
    return '%s:%s' % (kind, iid)


def fav_menu(kind, iid, name, icon, ext=''):
    favs = _load('favorites.json', [])
    if any(f.get('key') == fav_key(kind, iid) for f in favs):
        return [('Verwijder uit favorieten', 'RunPlugin(%s)' % build_url(action='fav_del', kind=kind, id=iid))]
    return [('Toevoegen aan favorieten', 'RunPlugin(%s)' % build_url(
        action='fav_add', kind=kind, id=iid, name=name, icon=icon, ext=ext))]


def fav_add(p):
    favs = _load('favorites.json', [])
    key = fav_key(p['kind'], p['id'])
    if not any(f.get('key') == key for f in favs):
        favs.insert(0, {'key': key, 'kind': p['kind'], 'id': p['id'], 'name': p.get('name', ''),
                        'icon': p.get('icon', ''), 'ext': p.get('ext', '')})
        _save('favorites.json', favs)
    notify('Toegevoegd aan favorieten')
    xbmc.executebuiltin('Container.Refresh')


def fav_del(p):
    key = fav_key(p['kind'], p['id'])
    _save('favorites.json', [f for f in _load('favorites.json', []) if f.get('key') != key])
    notify('Verwijderd uit favorieten')
    xbmc.executebuiltin('Container.Refresh')


def history_add(entry):
    hist = [h for h in _load('history.json', []) if h.get('key') != entry['key']]
    hist.insert(0, entry)
    _save('history.json', hist[:40])


def play_url(kind, iid, ext='', **extra):
    return build_url(action='play', kind=kind, id=iid, ext=ext or None, **extra)


# ---------------------------------------------------------------------------
# Categorieen per land
# ---------------------------------------------------------------------------
M3U_ATTR_RE = re.compile(r'([\w-]+)="([^"]*)"')


def m3u_data():
    def build():
        prog = _Busy('Afspeellijst ophalen en verwerken (eenmalig)...')
        try:
            text = http_get(M3U_URL, timeout=300).decode('utf-8', 'replace')
        finally:
            prog.close()
        data = {'live': {}, 'vod': {}, 'series': {}}
        info = None
        for raw in text.splitlines():
            line = raw.strip()
            if line.startswith('#EXTINF'):
                attrs = dict(M3U_ATTR_RE.findall(line))
                name = line.split(',', 1)[1].strip() if ',' in line else attrs.get('tvg-name', '')
                info = {'name': name or attrs.get('tvg-name') or 'Naamloos', 'stream_icon': attrs.get('tvg-logo', ''),
                        'epg_channel_id': attrs.get('tvg-id', ''), 'group': attrs.get('group-title') or 'Overig',
                        'catchup_days': attrs.get('catchup-days') or attrs.get('timeshift') or ''}
            elif line and not line.startswith('#') and info:
                kind = 'vod' if '/movie/' in line else ('series' if '/series/' in line else 'live')
                info['_url'] = line
                info['stream_id'] = hashlib.md5(line.encode('utf-8')).hexdigest()[:12]
                data[kind].setdefault(info['group'], []).append(info)
                info = None
        return data
    return cached('m3u|%s' % M3U_URL, CACHE_TTL, build)


def m3u_cat_id(group):
    return hashlib.md5(group.encode('utf-8')).hexdigest()[:10]


def categories(kind):
    if MODE == 'm3u':
        out = []
        for group in m3u_data()[kind]:
            adult = is_adult(group)
            if adult and HIDE_ADULT:
                continue
            out.append({'id': m3u_cat_id(group), 'name': group, 'country': cat_country(group), 'adult': adult})
        return out
    act = {'live': 'get_live_categories', 'vod': 'get_vod_categories', 'series': 'get_series_categories'}[kind]
    cats = api('action=' + act) or []
    out = []
    for c in cats:
        name = c.get('category_name') or ''
        adult = is_adult(name)
        if adult and HIDE_ADULT:
            continue
        out.append({'id': str(c.get('category_id')), 'name': name,
                    'country': cat_country(name), 'adult': adult})
    return out


def my_categories(kind):
    return [c for c in categories(kind) if c['country'] in COUNTRIES]


def streams_in(kind, cat_id):
    if MODE == 'm3u':
        for group, items in m3u_data()[kind].items():
            if m3u_cat_id(group) == cat_id:
                return items
        return []
    act = {'live': 'get_live_streams', 'vod': 'get_vod_streams', 'series': 'get_series'}[kind]
    return api('action=%s&category_id=%s' % (act, cat_id)) or []


def in_widget():
    """True als Xstraem op de achtergrond laadt (widget op het startscherm, TMDb Helper), niet in het add-onvenster."""
    return not xbmc.getCondVisibility('Window.IsActive(videos)')


class _Busy(object):
    """Voortgang: een venster in de add-on, of een kleine balk als widget/achtergrond."""
    def __init__(self, msg):
        self.bg = in_widget()
        self.d = xbmcgui.DialogProgressBG() if self.bg else xbmcgui.DialogProgress()
        if self.bg:
            self.d.create('Xstraem', msg)
        else:
            self.d.create('Xstraem', msg)

    def close(self):
        try:
            self.d.close()
        except Exception:
            pass


def streams_in_many(kind, cats):
    """Een groot verzoek per soort, gefilterd op de gekozen categorieen en apart gecachet."""
    names = {c['id']: c['name'] for c in cats}
    if MODE == 'm3u':
        out = []
        for group, items in m3u_data()[kind].items():
            if m3u_cat_id(group) in names:
                for it in items:
                    it = dict(it)
                    it['_cat'] = group
                    out.append(it)
        return [s for s in out if not HEADER_RE.match(s.get('name') or '')]
    key = 'many|%s|%s|%s|%s' % (SERVER, USER, kind, hashlib.md5(','.join(sorted(names)).encode()).hexdigest())

    def build():
        act = {'live': 'get_live_streams', 'vod': 'get_vod_streams', 'series': 'get_series'}[kind]
        prog = _Busy('Catalogus ophalen (eenmalig, daarna razendsnel)...')
        try:
            full = http_json(api_url('action=' + act), timeout=300) or []
        finally:
            prog.close()
        out = []
        for it in full:
            ids = [str(x) for x in (it.get('category_ids') or [])] + [str(it.get('category_id'))]
            hit = next((i for i in ids if i in names), None)
            if hit is None or (HIDE_ADULT and is_adult('', it)):
                continue
            it['_cat'] = names[hit]
            out.append(it)
        return out
    return [s for s in cached(key, CACHE_TTL, build) if not HEADER_RE.match(s.get('name') or '')]


def menu_countries(kind):
    cats = categories(kind)
    present = {}
    for c in cats:
        present[c['country']] = present.get(c['country'], 0) + 1
    for code in COUNTRIES:
        if code in present:
            add('[B]%s[/B]  [COLOR %s](%d)[/COLOR]' % (country_label(code), DIM, present[code]),
                build_url(action='cats', kind=kind, country=code), icon='DefaultCountry.png')
    add('[COLOR %s]Alle landen...[/COLOR]' % DIM, build_url(action='all_countries', kind=kind),
        icon='DefaultCountry.png')
    end()


def menu_all_countries(kind):
    counts = {}
    for c in categories(kind):
        counts[c['country']] = counts.get(c['country'], 0) + 1
    for code in sorted(counts, key=lambda k: (k == '', country_label(k))):
        add('%s  [COLOR %s](%d)[/COLOR]' % (country_label(code) if code else 'Internationaal', DIM, counts[code]),
            build_url(action='cats', kind=kind, country=code or '-'), icon='DefaultCountry.png')
    end()


def menu_categories(kind, country):
    code = '' if country == '-' else country
    label_all = {'live': 'Alle zenders', 'vod': 'Alle films (nieuwste eerst)', 'series': 'Alle series'}[kind]
    add('[B]%s[/B]' % label_all, build_url(action='all_in_country', kind=kind, country=country), icon='DefaultFolder.png')
    for c in categories(kind):
        if c['country'] != code:
            continue
        label = clean_name(c['name'])
        target = build_url(action='list', kind=kind, cat=c['id'], adult='1' if c['adult'] else None)
        add(label, target, icon='DefaultGenre.png')
    end()


def adult_gate(p):
    if p.get('adult') == '1' and ADULT_PIN:
        pin = xbmcgui.Dialog().numeric(0, 'PIN voor volwassen content')
        if pin != ADULT_PIN:
            notify('Onjuiste PIN')
            return False
    return True


# ---------------------------------------------------------------------------
# Live TV + EPG
# ---------------------------------------------------------------------------
def live_stream_url(sid, force_ts=False):
    return '%s/live/%s/%s/%s.%s' % (SERVER, USER, PASS, sid, 'ts' if (LIVE_TS or force_ts) else 'm3u8')


def short_epg(sid, limit=2):
    if MODE == 'm3u':
        return []
    try:
        data = api('action=get_short_epg&stream_id=%s&limit=%d' % (sid, limit), ttl=600, timeout=12)
        return data.get('epg_listings') or []
    except Exception:
        return []


def epg_text(listings):
    now = time.time()
    cur, nxt = None, None
    for p in listings:
        st, en = to_float(p.get('start_timestamp')), to_float(p.get('stop_timestamp'))
        if st <= now < en:
            cur = p
        elif st >= now and nxt is None:
            nxt = p
    return cur, nxt


def hm(ts):
    try:
        return datetime.datetime.fromtimestamp(float(ts)).strftime('%H:%M')
    except Exception:
        return ''


def channel_item(s, cat_name=''):
    sid = s.get('stream_id')
    name = clean_name(s.get('name')) or 'Zender'
    icon = s.get('stream_icon') or ''
    label, plot = name, ''
    if EPG_IN_LIST and s.get('_epg') is not None:
        cur, nxt = epg_text(s['_epg'])
        if cur:
            st, en = to_float(cur.get('start_timestamp')), to_float(cur.get('stop_timestamp'))
            pct = int(100 * (time.time() - st) / max(1, en - st))
            label = '%s  [COLOR %s]%s[/COLOR] [COLOR %s](%d%%)[/COLOR]' % (name, ACCENT, b64(cur.get('title')), DIM, pct)
            plot = '[B]Nu[/B] %s-%s  %s\n%s' % (hm(st), hm(en), b64(cur.get('title')), b64(cur.get('description')))
        if nxt:
            plot += '\n\n[B]Straks[/B] %s  %s' % (hm(nxt.get('start_timestamp')), b64(nxt.get('title')))
    menu = [('Programmagids (EPG)', 'RunPlugin(%s)' % build_url(action='epg', id=sid, name=name))]
    if str(s.get('tv_archive')) == '1':
        menu.append(('Terugkijken (catch-up)', 'Container.Update(%s)' % build_url(action='catchup_ch', id=sid, name=name)))
        label += '  [COLOR FFE0B050][R][/COLOR]'
    menu += fav_menu('live', sid, name, icon)
    info = {'title': name, 'plot': plot or cat_name, 'mediatype': 'video'}
    li = make_item(label, {'icon': icon, 'thumb': icon}, info, playable=True, menu=menu)
    return play_url('live', sid, u=s.get('_url')), li


def list_live(cat):
    render_live([s for s in streams_in('live', cat) if not (HIDE_ADULT and is_adult('', s))])


def render_live(items, with_epg=True):
    real = [s for s in items if not HEADER_RE.match(s.get('name') or '')]
    if EPG_IN_LIST and with_epg and real:
        epgs = pmap(lambda s: short_epg(s.get('stream_id')), real[:150], workers=6)
        for s, e in zip(real, epgs):
            s['_epg'] = e or []
    for s in items:
        if HEADER_RE.match(s.get('name') or ''):
            title = re.sub(r'[#=*\-_~]+', ' ', s.get('name')).strip()
            add('[B][COLOR %s]%s[/COLOR][/B]' % (ACCENT, clean_name(title)), build_url(action='noop'),
                folder=False, playable=False)
            continue
        url, li = channel_item(s)
        xbmcplugin.addDirectoryItem(HANDLE, url, li, isFolder=False)
    end('videos', cache=False)


def show_epg(sid, name):
    if MODE == 'm3u':
        xbmcgui.Dialog().ok('Programmagids', 'Bij een M3U-afspeellijst is de programmagids beschikbaar via '
                            'Extra\'s > Kodi TV-gids koppelen (vul dan een EPG-URL in).')
        return
    listings = short_epg(sid, 12)
    if not listings:
        xbmcgui.Dialog().ok('Programmagids', 'Geen programmagegevens voor %s.' % name)
        return
    rows = ['%s - %s   %s' % (hm(p.get('start_timestamp')), hm(p.get('stop_timestamp')), b64(p.get('title')))
            for p in listings]
    sel = xbmcgui.Dialog().select('Programmagids: %s' % name, rows)
    if sel >= 0:
        p = listings[sel]
        xbmcgui.Dialog().textviewer(b64(p.get('title')), '%s - %s\n\n%s' % (
            hm(p.get('start_timestamp')), hm(p.get('stop_timestamp')),
            b64(p.get('description')) or 'Geen beschrijving.'))


# ---------------------------------------------------------------------------
# Catch-up
# ---------------------------------------------------------------------------
def menu_catchup():
    if MODE == 'm3u':
        note('Terugkijken werkt alleen met een Xtream Codes-account.')
        return end()
    cats = [c for c in my_categories('live')]
    chans = [s for s in streams_in_many('live', cats) if str(s.get('tv_archive')) == '1']
    if not chans:
        note('Geen zenders met terugkijken gevonden in jouw landen')
    seen = set()
    for s in chans:
        if s.get('stream_id') in seen:
            continue
        seen.add(s.get('stream_id'))
        add('%s  [COLOR %s]%s dagen[/COLOR]' % (clean_name(s.get('name')), DIM, s.get('tv_archive_duration') or '?'),
            build_url(action='catchup_ch', id=s.get('stream_id'), name=s.get('name')),
            icon=s.get('stream_icon'))
    end()


def list_catchup_channel(sid, name):
    try:
        data = api('action=get_simple_data_table&stream_id=%s' % sid, ttl=900)
    except Exception:
        data = {}
    now = time.time()
    progs = [p for p in (data.get('epg_listings') or [])
             if str(p.get('has_archive')) == '1' or to_float(p.get('stop_timestamp')) < now]
    progs = [p for p in progs if to_float(p.get('stop_timestamp')) < now]
    progs.sort(key=lambda p: to_float(p.get('start_timestamp')), reverse=True)
    last_day = None
    for p in progs[:300]:
        st = to_float(p.get('start_timestamp'))
        day = nl_day(st)
        if day != last_day:
            add('[B][COLOR %s]%s[/COLOR][/B]' % (ACCENT, day), build_url(action='noop'), folder=False, playable=False)
            last_day = day
        title = b64(p.get('title'))
        dur = int(math.ceil((to_float(p.get('stop_timestamp')) - st) / 60.0))
        start = re.sub(r'^(\d{4}-\d{2}-\d{2})-(\d{2}):(\d{2}).*$', r'\1:\2-\3', (p.get('start') or '').replace(' ', '-')[:16])
        url = build_url(action='play_catchup', id=sid, start=start, dur=dur, name='%s - %s' % (name, title))
        add('%s  %s' % (hm(st), title), url, folder=False,
            info={'title': title, 'plot': b64(p.get('description')), 'duration': dur * 60})
    end('videos', cache=False)


# ---------------------------------------------------------------------------
# TMDb-verrijking: betrouwbare posters en Nederlandse info voor films, series en afleveringen
# ---------------------------------------------------------------------------
TMDB_IMG = 'https://image.tmdb.org/t/p/'


def tmdb_lang():
    try:
        return 'nl-NL' if (xbmc.getLanguage(xbmc.ISO_639_1) or '').lower().startswith('nl') else 'en-US'
    except Exception:
        return 'nl-NL'


def tmdb_get(path, extra='', lang=None):
    return http_json('https://api.themoviedb.org/3/%s?api_key=%s&language=%s%s' % (
        path, TMDB_KEY, lang or tmdb_lang(), extra), timeout=15)


def _img(size, p):
    return TMDB_IMG + size + p if p else ''


def _slim_tmdb(d, ttype):
    credits = d.get('credits') or {}
    vids = (d.get('videos') or {}).get('results') or []
    trailer = next((v['key'] for v in vids if v.get('site') == 'YouTube' and v.get('type') == 'Trailer'), None) or \
        next((v['key'] for v in vids if v.get('site') == 'YouTube'), None)
    if ttype == 'movie':
        certs = [r for r in (d.get('release_dates') or {}).get('results') or [] if r.get('iso_3166_1') == 'NL']
        cert = next((x.get('certification') for c in certs for x in c.get('release_dates') or [] if x.get('certification')), '')
        directors = [c['name'] for c in credits.get('crew') or [] if c.get('job') == 'Director']
        writers = [c['name'] for c in credits.get('crew') or [] if c.get('job') in ('Screenplay', 'Writer', 'Novel', 'Story')]
        studios = [c['name'] for c in d.get('production_companies') or []][:3]
        runtime = d.get('runtime') or 0
        date = d.get('release_date') or ''
    else:
        cert = next((r.get('rating') for r in (d.get('content_ratings') or {}).get('results') or []
                     if r.get('iso_3166_1') == 'NL'), '')
        directors = [c['name'] for c in d.get('created_by') or []]
        writers = []
        studios = [c['name'] for c in d.get('networks') or []][:3]
        runtime = (d.get('episode_run_time') or [0])[0] if d.get('episode_run_time') else 0
        date = d.get('first_air_date') or ''
    images = d.get('images') or {}

    def pick(lst, langs):
        for lang in langs:
            for im in lst or []:
                if im.get('iso_639_1') == lang and im.get('file_path'):
                    return im['file_path']
        return ''
    logo = pick(images.get('logos'), ('nl', 'en', None))
    if logo.endswith('.svg'):
        logo = ''
    landscape = pick(images.get('backdrops'), ('nl', 'en'))
    return {
        'clearlogo': _img('w500', logo), 'landscape': _img('w1280', landscape) or _img('w1280', d.get('backdrop_path')),
        'tmdb': d.get('id'), 'title': d.get('title') or d.get('name') or '',
        'originaltitle': d.get('original_title') or d.get('original_name') or '',
        'plot': d.get('overview') or '', 'tagline': d.get('tagline') or '',
        'poster': _img('w500', d.get('poster_path')), 'fanart': _img('w1280', d.get('backdrop_path')),
        'year': date[:4], 'premiered': date, 'rating': d.get('vote_average') or 0, 'votes': d.get('vote_count') or 0,
        'genres': [g['name'] for g in d.get('genres') or []], 'mpaa': ('Kijkwijzer %s' % cert) if cert else '',
        'cast': [{'name': c.get('name', ''), 'role': c.get('character', ''), 'thumb': _img('w185', c.get('profile_path'))}
                 for c in (credits.get('cast') or [])[:20]],
        'directors': directors, 'writers': writers, 'studios': studios,
        'countries': [c['name'] for c in d.get('production_countries') or []][:3],
        'imdb': (d.get('external_ids') or {}).get('imdb_id') or d.get('imdb_id') or '',
        'runtime': runtime, 'trailer': 'plugin://plugin.video.youtube/play/?video_id=%s' % trailer if trailer else '',
        'seasons': {str(s.get('season_number')): _img('w500', s.get('poster_path')) for s in d.get('seasons') or []},
    }


def tmdb_meta(kind, tid, cache_only=False):
    tid = str(tid or '').strip()
    if MODE == 'm3u' or not tid.isdigit() or tid == '0':
        return None
    ttype = 'movie' if kind == 'movie' else 'tv'
    if cache_only:
        return cache_peek('tmdb2|%s|%s|%s' % (ttype, tid, tmdb_lang())) or None

    def build():
        app = 'credits,videos,external_ids,images,' + ('release_dates' if ttype == 'movie' else 'content_ratings')
        try:
            d = tmdb_get('%s/%s' % (ttype, tid), '&append_to_response=%s&include_video_language=nl,en,null'
                         '&include_image_language=nl,en,null' % app)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return {}  # onthouden dat dit nummer niet bestaat
            raise
        if not d.get('overview') and tmdb_lang() != 'en-US':
            try:
                d['overview'] = tmdb_get('%s/%s' % (ttype, tid), lang='en-US').get('overview') or ''
            except Exception:
                pass
        return _slim_tmdb(d, ttype)
    try:
        return cached('tmdb2|%s|%s|%s' % (ttype, tid, tmdb_lang()), 30 * 86400, build) or None
    except Exception as e:
        log('TMDb %s %s: %s' % (ttype, tid, e))
        return None


def tmdb_season(tid, season):
    tid = str(tid or '').strip()
    if MODE == 'm3u' or not tid.isdigit():
        return {}

    def build():
        try:
            d = tmdb_get('tv/%s/season/%s' % (tid, season))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return {}
            raise
        return {str(e.get('episode_number')): {
            'title': e.get('name') or '', 'plot': e.get('overview') or '', 'thumb': _img('w500', e.get('still_path')),
            'aired': e.get('air_date') or '', 'rating': e.get('vote_average') or 0, 'runtime': e.get('runtime') or 0,
            'directors': [c['name'] for c in e.get('crew') or [] if c.get('job') == 'Director'],
            'writers': [c['name'] for c in e.get('crew') or [] if c.get('job') in ('Writer', 'Screenplay')],
            'cast': [{'name': c.get('name', ''), 'role': c.get('character', ''), 'thumb': _img('w185', c.get('profile_path'))}
                     for c in (e.get('guest_stars') or [])[:10]]}
            for e in d.get('episodes') or []}
    try:
        return cached('tmdbseason|%s|%s|%s' % (tid, season, tmdb_lang()), 30 * 86400, build)
    except Exception as e:
        log('TMDb seizoen %s/%s: %s' % (tid, season, e))
        return {}


def prefetch_later(kind, ids):
    """Ontbrekende TMDb-info in een apart proces ophalen, zodat de lijst niet hoeft te wachten."""
    ids = [i for i in dict.fromkeys(ids) if i]
    if not ids or HANDLE < 0:
        return
    xbmc.executebuiltin('RunPlugin(%s)' % build_url(action='prefetch', kind=kind, ids=','.join(ids[:60]),
                                                    back=sys.argv[0] + sys.argv[2] if len(sys.argv) > 2 else ''))


def prefetch(kind, ids, back):
    ids = [i for i in (ids or '').split(',') if i.isdigit()]
    pmap(lambda i: tmdb_meta(kind, i), ids, workers=8)
    # lijst verversen als de kijker er nog naar kijkt
    if back and xbmc.getInfoLabel('Container.FolderPath').rstrip('/') == back.rstrip('/'):
        xbmc.executebuiltin('Container.Refresh')


def apply_meta(d, art, m):
    """TMDb-info over de providerinfo leggen (TMDb-plaatjes zijn betrouwbaarder, info is Nederlands)."""
    if not m:
        return
    if m.get('poster'):
        art.update({'poster': m['poster'], 'thumb': m['poster'], 'icon': m['poster']})
    if m.get('fanart'):
        art['fanart'] = m['fanart']
    for k in ('clearlogo', 'landscape'):
        if m.get(k):
            art[k] = m[k]
    for key in ('plot', 'genres', 'cast', 'directors', 'writers', 'mpaa', 'votes', 'tagline', 'studios',
                'countries', 'imdb', 'premiered', 'originaltitle'):
        if m.get(key):
            d[key] = m[key]
    if not d.get('year') and str(m.get('year') or '').isdigit():
        d['year'] = m['year']
    if not d.get('rating') and m.get('rating'):
        d['rating'] = m['rating']
    if not d.get('duration') and m.get('runtime'):
        d['duration'] = int(m['runtime']) * 60
    if not d.get('trailer') and m.get('trailer'):
        d['trailer'] = yt_trailer(m['trailer'])
    d['uniqueids'] = {'tmdb': m.get('tmdb'), 'imdb': m.get('imdb')}


# ---------------------------------------------------------------------------
# Films
# ---------------------------------------------------------------------------
def vod_info(sid):
    if MODE == 'm3u':
        return {}
    try:
        return api('action=get_vod_info&vod_id=%s' % sid, ttl=7 * 86400, timeout=15) or {}
    except Exception:
        return {}


def movie_item(s, info=None, meta=None):
    sid = s.get('stream_id')
    i = (info or {}).get('info') or {}
    name = pretty_title(s.get('name'))
    poster = i.get('movie_image') or i.get('cover_big') or s.get('stream_icon') or ''
    fanart = first(i.get('backdrop_path')) or FANART
    year = (i.get('releasedate') or i.get('release_date') or '')[:4]
    m = re.search(r'\((19|20)\d{2}\)', s.get('name') or '')
    if not year and m:
        year = m.group(0)[1:5]
    rating = to_float(i.get('rating') or s.get('rating'))
    added = s.get('added')
    d = {
        'title': name, 'plot': i.get('plot') or i.get('description') or '', 'year': year if year.isdigit() else None,
        'rating': rating, 'genres': [g.strip() for g in (i.get('genre') or '').split(',') if g.strip()],
        'directors': [x.strip() for x in (i.get('director') or '').split(',') if x.strip()],
        'cast': [x.strip() for x in (i.get('cast') or i.get('actors') or '').split(',') if x.strip()],
        'duration': int(i.get('duration_secs') or 0) or None,
        'trailer': yt_trailer(i.get('youtube_trailer') or s.get('trailer')), 'mediatype': 'movie',
        'dateadded': datetime.datetime.fromtimestamp(int(added)).strftime('%Y-%m-%d %H:%M:%S') if str(added).isdigit() else None,
    }
    art = {'poster': poster, 'thumb': poster, 'icon': poster, 'fanart': fanart}
    apply_meta(d, art, meta)
    poster, rating = art.get('poster'), to_float(d.get('rating'))
    label = name
    if rating:
        label += '  [COLOR %s]%.1f[/COLOR]' % (DIM, rating)
    if d.get('mpaa'):
        label += '  [COLOR %s]%s[/COLOR]' % (DIM, d['mpaa'].replace('Kijkwijzer ', ''))
    ext = s.get('container_extension') or 'mp4'
    menu = [('Volledige info', 'Action(Info)')]
    if d['trailer']:
        menu.append(('Trailer bekijken', 'RunPlugin(%s)' % build_url(action='trailer', url=d['trailer'])))
    tmdb = i.get('tmdb_id') or s.get('tmdb')
    if tmdb:
        menu.append(('Vergelijkbare films', 'Container.Update(%s)' % build_url(action='similar', tmdb=tmdb)))
    menu.append(('Downloaden', 'RunPlugin(%s)' % build_url(action='download', kind='vod', id=sid, ext=ext,
                                                         name=name, u=s.get('_url'))))
    menu += fav_menu('vod', sid, name, poster, ext)
    li = make_item(label, art, d, playable=True, menu=menu)
    return play_url('vod', sid, ext, u=s.get('_url')), li


def render_movies(items, page, action, **extra):
    total = len(items)
    chunk = items[page * PAGE_SIZE:(page + 1) * PAGE_SIZE]
    # 1. wat al bewaard is, meteen gebruiken
    metas = [tmdb_meta('movie', s.get('tmdb'), cache_only=True) for s in chunk]
    # 2. providerinfo alleen voor films zonder TMDb-nummer (andere films krijgen alles van TMDb)
    need_vod = [i for i, s in enumerate(chunk) if not str(s.get('tmdb') or '').strip().isdigit()]
    infos = [{} for _ in chunk]
    for i, inf in zip(need_vod, pmap(lambda i: vod_info(chunk[i].get('stream_id')), need_vod, workers=6)):
        infos[i] = inf or {}
    # 3. ontbrekende TMDb-info op de achtergrond ophalen; de lijst ververst zichzelf daarna
    missing = [str(s.get('tmdb')) for s, m in zip(chunk, metas) if m is None and str(s.get('tmdb') or '').isdigit()]
    prefetch_later('movie', missing)
    for s, inf, meta in zip(chunk, infos, metas):
        url, li = movie_item(s, inf or {}, meta)
        xbmcplugin.addDirectoryItem(HANDLE, url, li, isFolder=False)
    if (page + 1) * PAGE_SIZE < total:
        add('[COLOR %s]Volgende pagina (%d / %d) >>[/COLOR]' % (ACCENT, page + 2, int(math.ceil(total / float(PAGE_SIZE)))),
            build_url(action=action, page=page + 1, **extra), icon='DefaultFolder.png')
    end('movies', MOVIE_SORTS)


def list_vod(cat, page):
    items = [s for s in streams_in('vod', cat) if not (HIDE_ADULT and is_adult('', s))]
    render_movies(items, page, 'list', kind='vod', cat=cat)


def list_recent_movies(page):
    items = streams_in_many('vod', my_categories('vod'))
    seen, uniq = set(), []
    for s in sorted(items, key=lambda x: int(x.get('added') or 0), reverse=True):
        if s.get('stream_id') not in seen:
            seen.add(s.get('stream_id'))
            uniq.append(s)
    render_movies(uniq[:400], page, 'recent_movies')


def list_top_movies(page):
    items = streams_in_many('vod', my_categories('vod'))
    seen, uniq = set(), []
    for s in sorted(items, key=lambda x: to_float(x.get('rating')), reverse=True):
        if s.get('stream_id') not in seen and to_float(s.get('rating')) > 0:
            seen.add(s.get('stream_id'))
            uniq.append(s)
    render_movies(uniq[:400], page, 'top_movies')


def surprise():
    items = [s for s in streams_in_many('vod', my_categories('vod')) if to_float(s.get('rating')) >= 7]
    if not items:
        notify('Geen films gevonden om te verrassen')
        return
    for _ in range(5):
        s = random.choice(items)
        i = vod_info(s.get('stream_id')).get('info') or {}
        txt = '%s\n\nScore: %s   Genre: %s\n\n%s' % (clean_name(s.get('name')), s.get('rating'), i.get('genre') or '-',
                                                     i.get('plot') or 'Geen beschrijving.')
        choice = xbmcgui.Dialog().yesnocustom('Verras me!', txt, 'Andere film', 'Stoppen', 'Afspelen')
        if choice == 1:
            url = s.get('_url') or '%s/movie/%s/%s/%s.%s' % (SERVER, USER, PASS, s.get('stream_id'),
                                                             s.get('container_extension') or 'mp4')
            li = xbmcgui.ListItem(clean_name(s.get('name')), path=url)
            poster = i.get('movie_image') or s.get('stream_icon')
            li.setArt({'poster': poster, 'thumb': poster})
            xbmc.Player().play(url, li)
            return
        if choice in (0, -1):
            return


def similar(tmdb):
    try:
        data = http_json('https://api.themoviedb.org/3/movie/%s/recommendations?api_key=%s&language=nl-NL' % (tmdb, TMDB_KEY))
        titles = [(r.get('title') or '').lower() for r in data.get('results') or []]
        ids = {str(r.get('id')) for r in data.get('results') or []}
    except Exception:
        titles, ids = [], set()
    pool = streams_in_many('vod', my_categories('vod'))
    hits, seen = [], set()
    for s in pool:
        n = clean_name(s.get('name')).lower()
        n = re.sub(r'\s*\(\d{4}\)\s*$', '', n)
        if (str(s.get('tmdb')) in ids or n in titles) and s.get('stream_id') not in seen:
            seen.add(s.get('stream_id'))
            hits.append(s)
    if not hits:
        note('Geen vergelijkbare films bij jouw provider gevonden')
        end()
        return
    render_movies(hits, 0, 'similar', tmdb=tmdb)


# ---------------------------------------------------------------------------
# Series
# ---------------------------------------------------------------------------
def series_item(s, meta=None):
    name = pretty_title(s.get('name'))
    poster = s.get('cover') or ''
    rating = to_float(s.get('rating'))
    d = {'title': name, 'tvshowtitle': name, 'plot': s.get('plot') or '', 'rating': rating,
         'year': (s.get('releaseDate') or s.get('release_date') or '')[:4] or None,
         'genres': [g.strip() for g in (s.get('genre') or '').split(',') if g.strip()],
         'cast': [c.strip() for c in (s.get('cast') or '').split(',') if c.strip()],
         'directors': [c.strip() for c in (s.get('director') or '').split(',') if c.strip()],
         'trailer': yt_trailer(s.get('youtube_trailer')), 'mediatype': 'tvshow'}
    if d['year'] and not d['year'].isdigit():
        d['year'] = None
    art = {'poster': poster, 'thumb': poster, 'icon': poster, 'fanart': first(s.get('backdrop_path')) or FANART}
    apply_meta(d, art, meta)
    poster, rating = art.get('poster'), to_float(d.get('rating'))
    label = name + ('  [COLOR %s]%.1f[/COLOR]' % (DIM, rating) if rating else '')
    menu = [('Volledige info', 'Action(Info)')]
    if d.get('trailer'):
        menu.append(('Trailer bekijken', 'RunPlugin(%s)' % build_url(action='trailer', url=d['trailer'])))
    menu += fav_menu('series', s.get('series_id'), name, poster)
    li = make_item(label, art, d, menu=menu)
    return build_url(action='seasons', id=s.get('series_id')), li


def list_series(cat, page):
    if MODE == 'm3u':
        return render_movies(streams_in('series', cat), page, 'list', kind='series', cat=cat)
    render_series(streams_in('series', cat), page, 'list', kind='series', cat=cat)


def render_series(items, page, action, **extra):
    chunk = items[page * PAGE_SIZE:(page + 1) * PAGE_SIZE]
    metas = [tmdb_meta('tv', s.get('tmdb'), cache_only=True) for s in chunk]
    prefetch_later('tv', [str(s.get('tmdb')) for s, m in zip(chunk, metas)
                          if m is None and str(s.get('tmdb') or '').isdigit()])
    for s, meta in zip(chunk, metas):
        url, li = series_item(s, meta)
        xbmcplugin.addDirectoryItem(HANDLE, url, li, isFolder=True)
    if (page + 1) * PAGE_SIZE < len(items):
        add('[COLOR %s]Volgende pagina (%d / %d) >>[/COLOR]' % (ACCENT, page + 2, int(math.ceil(len(items) / float(PAGE_SIZE)))),
            build_url(action=action, page=page + 1, **extra))
    end('tvshows', MOVIE_SORTS)


def all_in_country(kind, country, page):
    code = '' if country == '-' else country
    cats = [c for c in categories(kind) if c['country'] == code]
    items = streams_in_many(kind, cats)
    seen, uniq = set(), []
    for s in items:
        iid = s.get('stream_id') or s.get('series_id')
        if iid not in seen:
            seen.add(iid)
            uniq.append(s)
    if kind == 'live':
        render_live(uniq)
    elif kind == 'vod':
        uniq.sort(key=lambda x: int(x.get('added') or 0), reverse=True)
        render_movies(uniq, page, 'all_in_country', kind=kind, country=country)
    else:
        uniq.sort(key=lambda x: str(x.get('last_modified') or ''), reverse=True)
        if MODE == 'm3u':
            render_movies(uniq, page, 'all_in_country', kind=kind, country=country)
        else:
            render_series(uniq, page, 'all_in_country', kind=kind, country=country)


EV_DATE_RE = re.compile(r'(?:mon|tue|wed|thu|fri|sat|sun)\w*\s+(\d{1,2})\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w*'
                        r'\s+(\d{1,2})[:.](\d{2})\s*([A-Z]{2,4})?', re.I)
EV_TIME_RE = re.compile(r'(?<!\d)(\d{1,2})[:.h](\d{2})(?!\d)')
TZ_OFFSET = {'CET': 1, 'CEST': 2, 'GMT': 0, 'UTC': 0, 'WET': 0, 'BST': 1, 'WEST': 1, 'EET': 2, 'EEST': 3,
             'ET': -5, 'EST': -5, 'EDT': -4, 'CT': -6, 'CST': -6, 'CDT': -5, 'PT': -8, 'PST': -8, 'PDT': -7}
MONTHS_EN = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec']


def event_info(name):
    """Haalt starttijd (timestamp), titel en kanaal uit PPV-namen zoals
    'LIVE | PREMIER LEAGUE ARSENAL - MAN CITY | Sun 29 Nov 16:25 CET (NL) | 8K | NL: VIAPLAY PPV 15'."""
    parts = [x.strip() for x in (name or '').split('|') if x.strip()]
    m = EV_DATE_RE.search(name or '')
    ts = None
    now = datetime.datetime.now()
    if m:
        day, mon, hh, mm, tz = int(m.group(1)), MONTHS_EN.index(m.group(2).lower()[:3]) + 1, int(m.group(3)), int(m.group(4)), (m.group(5) or '').upper()
        year = now.year + (1 if mon == 1 and now.month == 12 else 0) - (1 if mon == 12 and now.month == 1 else 0)
        try:
            dt = datetime.datetime(year, mon, day, hh, mm)
        except ValueError:
            return None
        if tz in TZ_OFFSET:
            utc = dt - datetime.timedelta(hours=TZ_OFFSET[tz])
            ts = (utc - datetime.datetime(1970, 1, 1)).total_seconds()
        else:
            ts = time.mktime(dt.timetuple())
    else:
        t = EV_TIME_RE.search(clean_name(name))
        if t and int(t.group(1)) < 24:
            ts = time.mktime(now.replace(hour=int(t.group(1)), minute=int(t.group(2)), second=0).timetuple())
    if ts is None:
        return None
    rest = []
    for part in parts:
        if part.upper() in ('LIVE', 'LIVE NOW') or re.search(r'^\d+K\b|exclusive|^(F|U)?HD$', part, re.I):
            continue
        part = EV_DATE_RE.sub('', part)
        part = re.sub(r'\s*\(\d{4}-\d{2}-\d{2}[^)]*\)?\s*$', '', part)
        part = re.sub(r'\s*\((NL|UK|US|DE|BE|EN)\)\s*$', '', part, flags=re.I).replace(' _ ', ' - ').strip(' -')
        if part:
            rest.append(part)
    chan_like = [x for x in rest if re.search(r'ppv|\(\w+\+?\s*\d+\)|^[a-z]{2,3}\s*[:(]|\b\d{1,3}$', x, re.I)]
    chan = chan_like[-1] if chan_like else (rest[-1] if len(rest) > 1 else '')
    titles = [x for x in rest if x != chan]
    title = max(titles, key=len) if titles else clean_name(name)
    return ts, pretty_title(title), pretty_title(chan)


def sport_now():
    cats = [c for c in my_categories('live') if SPORT_CAT_RE.search(c['name'])]
    chans = [s for s in streams_in_many('live', cats) if not NO_EVENT_RE.search(s.get('name') or '')]
    events, regular, seen = [], [], set()
    for s in chans:
        if s.get('stream_id') in seen:
            continue
        seen.add(s.get('stream_id'))
        if EVENT_CAT_RE.search(s.get('_cat', '')) or EV_DATE_RE.search(s.get('name') or ''):
            ev = event_info(s.get('name'))
            if ev and time.time() - 3 * 3600 <= ev[0] <= time.time() + 18 * 3600:
                s['_ev'] = ev
                events.append(s)
        else:
            regular.append(s)
    events.sort(key=lambda s: s['_ev'][0])
    uniq, keys = [], set()
    for s in events:
        k = (s['_ev'][1].lower(), s['_ev'][2].lower())
        if k not in keys:
            keys.add(k)
            uniq.append(s)
    events = uniq
    if events:
        add('[B][COLOR %s]Evenementen nu en straks (%d)[/COLOR][/B]' % (ACCENT, len(events)), build_url(action='noop'),
            folder=False, playable=False)
        for s in events:
            ts, title, chan = s['_ev']
            live = ts <= time.time()
            label = '%s  %s%s  [COLOR %s]%s[/COLOR]' % (
                hm(ts), '[COLOR FFFF5A5A]LIVE[/COLOR] ' if live else '', title, DIM, chan)
            url, li = channel_item(s)
            li.setLabel(label)
            set_info(li, {'title': title, 'plot': '%s\n%s %s' % (title, nl_day(ts), hm(ts)) + ('\n' + chan if chan else '')})
            xbmcplugin.addDirectoryItem(HANDLE, url, li, isFolder=False)
    if regular:
        add('[B][COLOR %s]Sportzenders[/COLOR][/B]' % ACCENT, build_url(action='noop'), folder=False, playable=False)
        regular = regular[:80]
        if EPG_IN_LIST:
            for s, e in zip(regular, pmap(lambda s: short_epg(s.get('stream_id')), regular, workers=6)):
                s['_epg'] = e or []
        for s in regular:
            url, li = channel_item(s)
            xbmcplugin.addDirectoryItem(HANDLE, url, li, isFolder=False)
    if not events and not regular:
        note('Geen sportzenders gevonden in jouw landen')
    end('videos', cache=False)


def series_info(sid, version=None):
    """Afleveringen van een serie. Met 'version' (laatste wijziging volgens de provider) wordt het antwoord
    bewaard tot de serie verandert, zodat dagelijkse updates nauwelijks verzoeken kosten."""
    if version:
        data = cached('series_info|%s|%s|%s|%s' % (SERVER, USER, sid, version), 60 * 86400,
                      lambda: http_json(api_url('action=get_series_info&series_id=%s' % sid), 45))
    else:
        data = api('action=get_series_info&series_id=%s' % sid, ttl=6 * 3600)
    return data if isinstance(data, dict) else {}


def list_seasons(sid):
    data = series_info(sid)
    info = data.get('info') if isinstance(data.get('info'), dict) else {}
    eps = episodes_by_season(data)
    if not eps:
        note('Je provider geeft (nog) geen afleveringen voor deze serie.')
        return end()
    covers = {str(s.get('season_number')): s.get('cover_big') or s.get('cover')
              for s in data.get('seasons') or [] if isinstance(s, dict)}
    show = info.get('name') or ''
    fanart = first(info.get('backdrop_path')) or FANART
    meta = tmdb_meta('tv', info.get('tmdb')) or {}
    fanart = meta.get('fanart') or fanart
    keys = sorted(eps.keys(), key=lambda k: int(k) if str(k).isdigit() else 0)
    if len(keys) == 1:
        return list_episodes(sid, keys[0])
    for k in keys:
        poster = (meta.get('seasons') or {}).get(str(k)) or meta.get('poster') or covers.get(str(k)) or info.get('cover') or ''
        li = make_item('Seizoen %s  [COLOR %s](%d afl.)[/COLOR]' % (k, DIM, len(eps[k])),
                       {'poster': poster, 'thumb': poster, 'fanart': fanart, 'clearlogo': meta.get('clearlogo'),
                        'tvshow.clearlogo': meta.get('clearlogo'), 'landscape': meta.get('landscape')},
                       {'title': 'Seizoen %s' % k, 'tvshowtitle': meta.get('title') or show,
                        'season': int(k) if str(k).isdigit() else 0, 'genres': meta.get('genres'),
                        'plot': meta.get('plot') or info.get('plot') or '', 'mediatype': 'season'})
        xbmcplugin.addDirectoryItem(HANDLE, build_url(action='episodes', id=sid, season=k), li, isFolder=True)
    end('seasons')


def list_episodes(sid, season):
    data = series_info(sid)
    info = data.get('info') if isinstance(data.get('info'), dict) else {}
    lst = episodes_by_season(data).get(str(season)) or []
    show = info.get('name') or ''
    fanart = first(info.get('backdrop_path')) or FANART
    meta = tmdb_meta('tv', info.get('tmdb')) or {}
    tseason = tmdb_season(info.get('tmdb'), season) if meta else {}
    fanart = meta.get('fanart') or fanart
    show = meta.get('title') or show
    for e in lst:
        ei = e.get('info') if isinstance(e.get('info'), dict) else {}
        num = e.get('episode_num') or 0
        te = tseason.get(str(int(num)) if str(num).isdigit() else str(num)) or {}
        title = e.get('title') or 'Aflevering %s' % num
        title = re.sub(r'^.*?S\d+\s*E\d+\s*-?\s*', '', title) or title
        if te.get('title') and (not title or re.match(r'^(aflevering|episode)\s*\d+$', title, re.I)):
            title = te['title']
        thumb = te.get('thumb') or ei.get('movie_image') or meta.get('poster') or info.get('cover') or ''
        d = {'title': title, 'tvshowtitle': show, 'season': int(season) if str(season).isdigit() else 0,
             'episode': int(num) if str(num).isdigit() else 0, 'plot': te.get('plot') or ei.get('plot') or '',
             'rating': to_float(ei.get('rating')) or to_float(te.get('rating')),
             'duration': int(ei.get('duration_secs') or 0) or (int(te.get('runtime') or 0) * 60) or None,
             'aired': te.get('aired'), 'premiered': te.get('aired'), 'directors': te.get('directors'),
             'writers': te.get('writers'), 'cast': te.get('cast') or meta.get('cast'), 'genres': meta.get('genres'),
             'mpaa': meta.get('mpaa'), 'mediatype': 'episode'}
        ext = e.get('container_extension') or 'mkv'
        li = make_item('%sx%02d  %s' % (season, int(num) if str(num).isdigit() else 0, title),
                       {'thumb': thumb, 'icon': thumb, 'fanart': fanart, 'landscape': thumb,
                        'tvshow.clearlogo': meta.get('clearlogo'), 'clearlogo': meta.get('clearlogo'),
                        'tvshow.poster': meta.get('poster')}, d, playable=True,
                       menu=[('Volledige info', 'Action(Info)'),
                             ('Downloaden', 'RunPlugin(%s)' % build_url(
                                 action='download', kind='series', id=e.get('id'), ext=ext,
                                 name='%s S%02dE%02d %s' % (show, int(season) if str(season).isdigit() else 0,
                                                            int(num) if str(num).isdigit() else 0, title)))])
        xbmcplugin.addDirectoryItem(HANDLE, play_url('series', e.get('id'), ext, series=sid, s=season, e=num),
                                    li, isFolder=False)
    end('episodes', [xbmcplugin.SORT_METHOD_EPISODE, xbmcplugin.SORT_METHOD_LABEL])


# ---------------------------------------------------------------------------
# Afspelen
# ---------------------------------------------------------------------------
def episodes_by_season(data):
    """Afleveringen per seizoen; bestand tegen de verschillende manieren waarop providers dit aanleveren."""
    if not isinstance(data, dict):
        return {}
    eps = data.get('episodes') or {}
    flat = []
    if isinstance(eps, dict):
        for k, v in eps.items():
            items = v.values() if isinstance(v, dict) else (v if isinstance(v, list) else [])
            for e in items:
                if isinstance(e, dict):
                    e.setdefault('season', k)
                    flat.append(e)
    elif isinstance(eps, list):
        for e in eps:
            if isinstance(e, dict):
                flat.append(e)
            elif isinstance(e, list):
                flat.extend(x for x in e if isinstance(x, dict))
    out = {}
    for e in flat:
        out.setdefault(str(e.get('season') or 1), []).append(e)
    for k in out:
        out[k].sort(key=lambda e: int(e.get('episode_num') or 0) if str(e.get('episode_num') or 0).isdigit() else 0)
    return out


def next_episode(series_id, season, epnum):
    try:
        seasons = episodes_by_season(series_info(series_id))
    except Exception:
        return None
    keys = sorted(seasons.keys(), key=lambda k: int(k) if k.isdigit() else 0)
    if str(season) not in seasons:
        return None
    lst = seasons[str(season)]
    for i, e in enumerate(lst):
        if str(e.get('episode_num')) == str(epnum):
            if i + 1 < len(lst):
                return str(season), lst[i + 1]
            idx = keys.index(str(season))
            if idx + 1 < len(keys) and seasons[keys[idx + 1]]:
                return keys[idx + 1], seasons[keys[idx + 1]][0]
            return None
    return None


def ffmpegdirect_ok():
    return xbmc.getCondVisibility('System.AddonIsEnabled(inputstream.ffmpegdirect)')


def do_play(p):
    kind, iid, ext = p.get('kind'), p.get('id'), p.get('ext') or ''
    use_ts_shift = kind == 'live' and TIMESHIFT and ffmpegdirect_ok()
    proxy_base = xbmcgui.Window(10000).getProperty('xstraem.proxy') if (kind == 'live' and PROXY) else ''
    if p.get('u'):
        url = p['u']
        use_ts_shift = use_ts_shift and url.endswith('.ts')
        if not url.split('?')[0].endswith('.ts'):
            proxy_base = ''
    elif kind == 'live':
        url = live_stream_url(iid, force_ts=use_ts_shift or bool(proxy_base))
    elif kind == 'vod':
        url = '%s/movie/%s/%s/%s.%s' % (SERVER, USER, PASS, iid, ext or 'mp4')
    else:
        url = '%s/series/%s/%s/%s.%s' % (SERVER, USER, PASS, iid, ext or 'mkv')
    name = xbmc.getInfoLabel('ListItem.Title') or xbmc.getInfoLabel('ListItem.Label')
    name = re.sub(r'\[/?(COLOR|B|I)[^\]]*\]', '', name).strip()
    icon = (xbmc.getInfoLabel('ListItem.Art(poster)') or xbmc.getInfoLabel('ListItem.Art(thumb)')
            or xbmc.getInfoLabel('ListItem.Icon'))
    if name and kind == 'series' and p.get('series'):
        show = xbmc.getInfoLabel('ListItem.TVShowTitle')
        history_add({'key': fav_key('episode', iid), 'kind': 'episode', 'id': iid, 'ext': ext,
                     'name': '%s %sx%02d' % (show, p.get('s'), int(p.get('e') or 0)) if show else name,
                     'icon': icon, 'series': p.get('series'), 's': p.get('s'), 'e': p.get('e'), 'show': show,
                     'ts': int(time.time())})
    elif name:
        history_add({'key': fav_key(kind, iid), 'kind': kind, 'id': iid, 'ext': ext, 'name': name,
                     'icon': icon, 'u': p.get('u'), 'ts': int(time.time())})
    win = xbmcgui.Window(10000)
    win.clearProperty('xstraem.next')
    if kind == 'series' and p.get('series') and AUTONEXT:
        nxt = next_episode(p.get('series'), p.get('s'), p.get('e'))
        if nxt:
            season, ep = nxt
            num = ep.get('episode_num') or 0
            ei = ep.get('info') or {}
            show = xbmc.getInfoLabel('ListItem.TVShowTitle')
            win.setProperty('xstraem.next', json.dumps({
                'playing': url, 'show': show,
                'play_url': play_url('series', ep.get('id'), ep.get('container_extension') or 'mkv',
                                     series=p.get('series'), s=season, e=num),
                'current': {'title': name, 'season': int(p.get('s') or 0), 'episode': int(p.get('e') or 0),
                            'thumb': icon},
                'next': {'title': re.sub(r'^.*?S\d+\s*E\d+\s*-?\s*', '', ep.get('title') or '') or 'Aflevering %s' % num,
                         'season': int(season) if str(season).isdigit() else 0,
                         'episode': int(num) if str(num).isdigit() else 0,
                         'plot': ei.get('plot') or '', 'thumb': ei.get('movie_image') or icon,
                         'runtime': int(ei.get('duration_secs') or 0)}}))
    if proxy_base:
        url = '%s/stream?u=%s' % (proxy_base, urllib.parse.quote(url, safe=''))
    li = xbmcgui.ListItem(name, path=url, offscreen=True)
    li.setContentLookup(False)
    if proxy_base:
        li.setMimeType('video/mp2t')
    if use_ts_shift:
        li.setProperty('inputstream', 'inputstream.ffmpegdirect')
        li.setProperty('inputstream.ffmpegdirect.is_realtime_stream', 'true')
        li.setProperty('inputstream.ffmpegdirect.stream_mode', 'timeshift')
        li.setProperty('inputstream.ffmpegdirect.open_mode', 'ffmpeg')
    if not proxy_base and url.endswith('.m3u8'):
        li.setMimeType('application/vnd.apple.mpegurl')
    elif not proxy_base and url.endswith('.ts'):
        li.setMimeType('video/mp2t')
    xbmcplugin.setResolvedUrl(HANDLE, True, li)


def play_catchup(p):
    url = '%s/timeshift/%s/%s/%s/%s/%s.ts' % (SERVER, USER, PASS, p.get('dur'), p.get('start'), p.get('id'))
    li = xbmcgui.ListItem(p.get('name', 'Catch-up'), path=url)
    li.setContentLookup(False)
    li.setMimeType('video/mp2t')
    xbmcplugin.setResolvedUrl(HANDLE, True, li)


def play_trailer(url):
    if 'tmdbm.trailers' in url and xbmc.getCondVisibility('System.HasAddon(tmdbm.trailers)'):
        xbmc.executebuiltin('PlayMedia(%s)' % url)
        return
    if not xbmc.getCondVisibility('System.HasAddon(plugin.video.youtube)'):
        if xbmcgui.Dialog().yesno('Trailer', 'Voor trailers is de YouTube-add-on nodig.\nNu installeren?'):
            xbmc.executebuiltin('InstallAddon(plugin.video.youtube)', True)
        return
    xbmc.executebuiltin('PlayMedia(%s)' % url)


# ---------------------------------------------------------------------------
# Favorieten / geschiedenis / zoeken
# ---------------------------------------------------------------------------
def saved_item(f, menu_extra=None):
    kind, iid, name, icon = f.get('kind'), f.get('id'), f.get('name') or '?', f.get('icon') or ''
    tag = {'live': 'Live', 'vod': 'Film', 'series': 'Serie', 'episode': 'Afl.'}.get(kind, '')
    label = '[COLOR %s]%s[/COLOR]  %s' % (DIM, tag, name)
    if kind == 'episode':
        menu = (menu_extra or []) + [('Naar de serie', 'Container.Update(%s)' % build_url(action='seasons', id=f.get('series')))]
        add(label, play_url('series', iid, f.get('ext', ''), series=f.get('series'), s=f.get('s'), e=f.get('e')),
            folder=False, art={'thumb': icon, 'icon': icon}, info={'title': name, 'tvshowtitle': f.get('show') or ''},
            menu=menu)
        return
    menu = (menu_extra or []) + fav_menu(kind, iid, name, icon, f.get('ext', ''))
    if kind == 'series':
        add(label, build_url(action='seasons', id=iid), art={'thumb': icon, 'poster': icon, 'icon': icon}, menu=menu)
    else:
        add(label, play_url(kind, iid, f.get('ext', ''), u=f.get('u')), folder=False,
            art={'thumb': icon, 'poster': icon, 'icon': icon}, info={'title': name}, menu=menu)


def list_favorites():
    favs = _load('favorites.json', [])
    if not favs:
        note('Nog geen favorieten. Gebruik het contextmenu (rechtermuisklik / C) bij een item.')
    for kind in ('live', 'vod', 'series'):
        for f in favs:
            if f.get('kind') == kind:
                saved_item(f)
    end('videos', cache=False)


def list_history():
    hist = _load('history.json', [])
    if not hist:
        note('Nog niets bekeken.')
    for h in hist:
        saved_item(h)
    if hist:
        add('[COLOR %s]Geschiedenis wissen[/COLOR]' % DIM, build_url(action='history_clear'), folder=False, playable=False)
    end('videos', cache=False)


def search_menu():
    add('[B]Nieuwe zoekopdracht...[/B]', build_url(action='search', scope='mine'), icon='DefaultAddonsSearch.png')
    add('Zoeken in ALLE landen (langzamer)...', build_url(action='search', scope='all'), icon='DefaultAddonsSearch.png')
    hist = _load('searches.json', [])
    for q in hist:
        add('[COLOR %s]Opnieuw:[/COLOR] %s' % (DIM, q), build_url(action='search', scope='mine', q=q),
            icon='DefaultAddonsSearch.png',
            menu=[('Verwijder zoekopdracht', 'RunPlugin(%s)' % build_url(action='search_del', q=q))])
    if hist:
        add('[COLOR %s]Zoekgeschiedenis wissen[/COLOR]' % DIM, build_url(action='search_del', q='*'), folder=False,
            playable=False)
    end(cache=False)


def search_del(q):
    hist = [] if q == '*' else [x for x in _load('searches.json', []) if x != q]
    _save('searches.json', hist)
    xbmc.executebuiltin('Container.Refresh')


def do_search(scope, q=None):
    q = q or xbmcgui.Dialog().input('Zoeken naar zender, film of serie')
    if not q:
        return end()
    _save('searches.json', ([q] + [x for x in _load('searches.json', []) if x.lower() != q.lower()])[:15])
    ql = q.lower()
    progress = xbmcgui.DialogProgress()
    progress.create('Xstraem', 'Zoeken naar "%s"...' % q)
    found = 0
    for idx, kind in enumerate(('live', 'vod', 'series')):
        progress.update(int(idx * 33), 'Zoeken in %s...' % {'live': 'Live TV', 'vod': 'Films', 'series': 'Series'}[kind])
        if scope == 'all':
            act = {'live': 'get_live_streams', 'vod': 'get_vod_streams', 'series': 'get_series'}[kind]
            pool = api('action=' + act) or []
        else:
            pool = streams_in_many(kind, my_categories(kind))
        seen = set()
        for s in pool:
            if ql not in (s.get('name') or '').lower() or (HIDE_ADULT and is_adult('', s)):
                continue
            iid = s.get('stream_id') or s.get('series_id')
            if iid in seen:
                continue
            seen.add(iid)
            found += 1
            if kind == 'live':
                url, li = channel_item(s)
                xbmcplugin.addDirectoryItem(HANDLE, url, li, isFolder=False)
            elif kind == 'vod':
                url, li = movie_item(s)
                xbmcplugin.addDirectoryItem(HANDLE, url, li, isFolder=False)
            elif MODE == 'm3u':
                url, li = movie_item(s)
                xbmcplugin.addDirectoryItem(HANDLE, url, li, isFolder=False)
            else:
                url, li = series_item(s)
                xbmcplugin.addDirectoryItem(HANDLE, url, li, isFolder=True)
            if found >= 600:
                break
    progress.close()
    if not found:
        note('Niets gevonden voor "%s"' % q)
    end('videos', cache=False)


# ---------------------------------------------------------------------------
# Account
# ---------------------------------------------------------------------------
def account_data(ttl=3600):
    return api('', ttl=ttl) or {}


def show_account():
    if MODE == 'm3u':
        xbmcgui.Dialog().textviewer('Account', '[B]Profiel:[/B] %s\n[B]Bron:[/B] M3U-afspeellijst\n[B]URL:[/B] %s\n'
                                    '[B]EPG:[/B] %s' % (SOURCE.get('name'), M3U_URL, EPG_URL or '-'))
        return
    try:
        d = account_data(ttl=60)
    except Exception as e:
        xbmcgui.Dialog().ok('Account', 'Kan account niet ophalen:\n%s' % e)
        return
    u, s = d.get('user_info') or {}, d.get('server_info') or {}
    exp = u.get('exp_date')
    exp_txt = datetime.datetime.fromtimestamp(int(exp)).strftime('%d-%m-%Y') if str(exp).isdigit() else 'Onbeperkt'
    days = (int(exp) - time.time()) / 86400 if str(exp).isdigit() else None
    lines = [
        '[B]Gebruiker:[/B] %s' % u.get('username', '?'),
        '[B]Status:[/B] %s' % u.get('status', '?'),
        '[B]Verloopt:[/B] %s%s' % (exp_txt, ' (nog %d dagen)' % days if days is not None else ''),
        '[B]Verbindingen:[/B] %s actief van %s' % (u.get('active_cons', '?'), u.get('max_connections', '?')),
        '[B]Proefaccount:[/B] %s' % ('ja' if str(u.get('is_trial')) == '1' else 'nee'),
        '[B]Formaten:[/B] %s' % ', '.join(u.get('allowed_output_formats') or []),
        '[B]Server:[/B] %s (%s)' % (s.get('url', '?'), s.get('server_protocol', '?')),
        '[B]Tijdzone:[/B] %s' % s.get('timezone', '?'),
        '',
        '[B]Mijn landen:[/B] %s' % ', '.join(country_label(c) for c in COUNTRIES),
    ]
    xbmcgui.Dialog().textviewer('Account', '\n'.join(lines))


def expiry_warning():
    if MODE == 'm3u':
        return
    stamp = os.path.join(PROFILE, 'expiry_check')
    if os.path.exists(stamp) and time.time() - os.path.getmtime(stamp) < 86400:
        return
    open(stamp, 'w').close()
    try:
        exp = (account_data().get('user_info') or {}).get('exp_date')
        if str(exp).isdigit():
            days = (int(exp) - time.time()) / 86400
            if days < 7:
                xbmcgui.Dialog().ok('Xstraem', 'Let op: je abonnement verloopt over %d dag(en).' % max(0, int(days)))
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Kodi TV-gids (PVR IPTV Simple) automatisch koppelen
# ---------------------------------------------------------------------------
def _xml_set(text, sid, value):
    value = value.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    pat = re.compile(r'<setting id="%s"[^>]*?(?:/>|>.*?</setting>)' % re.escape(sid), re.S)
    new = '<setting id="%s">%s</setting>' % (sid, value)
    if pat.search(text):
        return pat.sub(lambda m: new, text, count=1)
    return text.replace('</settings>', '    %s\n</settings>' % new)


def pvr_setup():
    if not xbmc.getCondVisibility('System.HasAddon(pvr.iptvsimple)'):
        if xbmcgui.Dialog().yesno('TV-gids', 'Hiervoor is "PVR IPTV Simple Client" nodig. Nu installeren?'):
            xbmc.executebuiltin('InstallAddon(pvr.iptvsimple)', True)
        return
    if not xbmcgui.Dialog().yesno('TV-gids koppelen',
                                  'Xstraem zet de zenders van jouw landen (%s) in de Kodi TV-gids, met programmagids '
                                  'en terugkijken.\n\nDit duurt 1 tot 3 minuten. Doorgaan?' % ', '.join(COUNTRIES)):
        return
    cats = [c for c in my_categories('live') if not c['adult']]
    skip = re.compile(r'ppv|event|radio|replay|vod|24/7|4k|8k|uhd|raw|backup|test|series|vip|movies|cinema|music|'
                      r'religio|biblical|adult|pluto|samsung|plex|local|regional', re.I)
    main = re.compile(r'algemeen|allgemein|general|entertainment|news|nieuws|nachrichten|doc|kids|kinder|sport', re.I)
    labels = ['%s - %s' % (country_label(c['country']), clean_name(c['name'])) for c in cats]
    first = COUNTRIES[0] if COUNTRIES else ''
    pre = [i for i, c in enumerate(cats) if not skip.search(norm(c['name']))
           and (c['country'] == first or main.search(norm(c['name'])))]
    chosen = xbmcgui.Dialog().multiselect('Welke categorieen in de TV-gids? (minder = sneller)', labels, preselect=pre)
    if not chosen:
        return
    cats = [cats[i] for i in chosen]
    prog = xbmcgui.DialogProgress()
    prog.create('TV-gids koppelen', 'Zenders ophalen...')
    chans = [s for s in streams_in_many('live', cats) if not NO_EVENT_RE.search(s.get('name') or '')]
    seen, lines, epg_ids = set(), ['#EXTM3U'], set()
    for s in chans:
        sid = s.get('stream_id')
        if sid in seen or HEADER_RE.match(s.get('name') or ''):
            continue
        seen.add(sid)
        name = (s.get('name') or '').replace('"', "'").replace(',', ' ')
        epg = (s.get('epg_channel_id') or '').replace('"', '')
        if epg:
            epg_ids.add(epg)
        attrs = 'tvg-id="%s" tvg-name="%s" tvg-logo="%s" group-title="%s"' % (
            epg, name, s.get('stream_icon') or '', clean_name(s.get('_cat', '')).replace('"', "'"))
        if str(s.get('tv_archive')) == '1':
            attrs += ' catchup="xc" catchup-days="%s"' % (s.get('tv_archive_duration') or 7)
        lines.append('#EXTINF:-1 %s,%s' % (attrs, name))
        lines.append(s.get('_url') or '%s/live/%s/%s/%s.ts' % (SERVER, USER, PASS, sid))
    m3u_path = os.path.join(PROFILE, 'xstraem_tv.m3u')
    with open(m3u_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')

    prog.update(30, '%d zenders klaar. Programmagids downloaden en filteren...' % len(seen))
    epg_path = os.path.join(PROFILE, 'xstraem_epg.xml')
    kept = 0
    try:
        if MODE == 'm3u' and not EPG_URL:
            raise ValueError('geen EPG-URL ingesteld')
        epg_src = EPG_URL if MODE == 'm3u' else '%s/xmltv.php?username=%s&password=%s' % (
            SERVER, urllib.parse.quote(USER), urllib.parse.quote(PASS))
        resp = urllib.request.urlopen(urllib.request.Request(epg_src, headers={'User-Agent': UA}), timeout=600)
        with open(epg_path, 'w', encoding='utf-8') as out:
            out.write('<?xml version="1.0" encoding="UTF-8"?>\n<tv>\n')
            root = None
            count = 0
            for ev, el in ET.iterparse(resp, events=('start', 'end')):
                if ev == 'start':
                    if root is None:
                        root = el
                    continue
                if el.tag == 'channel' and el.get('id') in epg_ids:
                    out.write(ET.tostring(el, encoding='unicode'))
                elif el.tag == 'programme' and el.get('channel') in epg_ids:
                    out.write(ET.tostring(el, encoding='unicode'))
                    kept += 1
                if el.tag in ('channel', 'programme'):
                    count += 1
                    if root is not None:
                        root.clear()
                    if count % 20000 == 0:
                        if prog.iscanceled():
                            break
                        prog.update(min(90, 30 + count // 20000), 'Programmagids filteren... %d programma\'s bewaard' % kept)
            out.write('</tv>\n')
    except Exception as e:
        log('EPG filteren mislukt: %s' % e)
    prog.update(95, 'Kodi TV-gids instellen...')

    inst = xbmcvfs.translatePath('special://profile/addon_data/pvr.iptvsimple/instance-settings-1.xml')
    if not os.path.exists(os.path.dirname(inst)):
        os.makedirs(os.path.dirname(inst))
    text = '<settings version="2">\n</settings>\n'
    if os.path.exists(inst):
        with open(inst, 'r', encoding='utf-8') as f:
            text = f.read()
    for k, v in (('kodi_addon_instance_name', 'Xstraem'), ('kodi_addon_instance_enabled', 'true'),
                 ('m3uPathType', '0'), ('m3uPath', m3u_path), ('m3uCache', 'true'),
                 ('epgPathType', '0' if kept else '1'),
                 ('epgPath', epg_path),
                 ('epgUrl', EPG_URL if MODE == 'm3u' else '%s/xmltv.php?username=%s&password=%s' % (SERVER, USER, PASS)),
                 ('epgCache', 'true'), ('catchupEnabled', 'true'), ('logoPathType', '1')):
        text = _xml_set(text, k, v)
    with open(inst, 'w', encoding='utf-8') as f:
        f.write(text)
    xbmc.executebuiltin('EnableAddon(pvr.iptvsimple)')
    if xbmc.getCondVisibility('System.HasAddon(plugin.video.playlistbrowser)'):
        try:  # ook de Diggz TV Guide (rasterweergave) vullen, als bron 1 nog vrij is of al van Xstraem is
            guide = xbmcaddon.Addon('plugin.video.playlistbrowser')
            if guide.getSetting('SRC1_M3U_URL') in ('', m3u_path):
                guide.setSetting('SRC1_NAME', 'Xstraem')
                guide.setSetting('SRC1_M3U_URL', m3u_path)
                if kept:
                    guide.setSetting('SRC1_EPG_XML_URL', epg_path)
                log('Diggz TV Guide gekoppeld')
        except Exception as e:
            log('Diggz TV Guide: %s' % e)
    prog.close()
    if xbmcgui.Dialog().yesno('TV-gids klaar',
                              '%d zenders en %d programma\'s staan klaar.\n\nKodi moet herstarten om de TV-gids te laden. '
                              'Nu herstarten?\n(Daarna: Kodi hoofdmenu > TV)' % (len(seen), kept)):
        xbmc.executebuiltin('RestartApp')


# ---------------------------------------------------------------------------
# Menu's
# ---------------------------------------------------------------------------
def main_menu():
    expiry_warning()
    hist = _load('history.json', [])
    if hist:
        h = hist[0]
        if h.get('kind') == 'episode':
            nxt = next_episode(h.get('series'), h.get('s'), h.get('e'))
            if nxt:
                season, ep = nxt
                num = ep.get('episode_num') or 0
                title = re.sub(r'^.*?S\d+\s*E\d+\s*-?\s*', '', ep.get('title') or '') or 'Aflevering %s' % num
                thumb = (ep.get('info') or {}).get('movie_image') or h.get('icon')
                add('[COLOR %s]Volgende aflevering:[/COLOR] %s %sx%02d  %s' % (
                    ACCENT, h.get('show') or '', season, int(num) if str(num).isdigit() else 0, title),
                    play_url('series', ep.get('id'), ep.get('container_extension') or 'mkv', series=h.get('series'),
                             s=season, e=num),
                    folder=False, art={'thumb': thumb, 'icon': thumb},
                    info={'title': title, 'tvshowtitle': h.get('show') or '', 'plot': (ep.get('info') or {}).get('plot') or ''})
        if h.get('kind') == 'episode':
            url = play_url('series', h['id'], h.get('ext', ''), series=h.get('series'), s=h.get('s'), e=h.get('e'))
            folder = False
        elif h.get('kind') == 'series':
            url, folder = build_url(action='seasons', id=h['id']), True
        else:
            url, folder = play_url(h['kind'], h['id'], h.get('ext', ''), u=h.get('u')), False
        add('[COLOR %s]Verder kijken:[/COLOR] %s' % (ACCENT, h.get('name')), url, folder=folder,
            art={'thumb': h.get('icon'), 'icon': h.get('icon')}, info={'title': h.get('name')})
    items = [
        ('[B]Live TV[/B]', build_url(action='countries', kind='live'), 'DefaultAddonPVRClient.png'),
        ('[B]Films[/B]', build_url(action='movies_home'), 'DefaultMovies.png'),
        ('[B]Series[/B]', build_url(action='countries', kind='series'), 'DefaultTVShows.png'),
        ('Live sport nu', build_url(action='sport_now'), 'DefaultAddonPVRClient.png'),
        ('Terugkijken (catch-up)', build_url(action='catchup'), 'DefaultYear.png'),
        ('Favorieten', build_url(action='favorites'), 'DefaultFavourites.png'),
        ('Laatst bekeken', build_url(action='history'), 'DefaultRecentlyAddedEpisodes.png'),
        ('Zoeken', build_url(action='search_menu'), 'DefaultAddonsSearch.png'),
        ('Verras me!', build_url(action='surprise'), 'DefaultAddonGame.png'),
        ('Extra\'s', build_url(action='tools'), 'DefaultAddonProgram.png'),
    ]
    for label, url, icon in items:
        is_action = url.endswith('surprise')
        add(label, url, icon=icon, folder=not is_action, playable=False if is_action else None)
    end()


def movies_home():
    add('Nieuw toegevoegd', build_url(action='recent_movies'), icon='DefaultRecentlyAddedMovies.png')
    add('Best beoordeeld', build_url(action='top_movies'), icon='DefaultMovieTitle.png')
    add('Per land en categorie', build_url(action='countries', kind='vod'), icon='DefaultCountry.png')
    end()


def tools_menu():
    add('Kodi TV-gids koppelen (PVR + EPG + terugkijken)', build_url(action='pvr_setup'), folder=False,
        playable=False, icon='DefaultAddonPVRClient.png')
    add('Profielen  [COLOR %s](actief: %s)[/COLOR]' % (DIM, SOURCE.get('name')), build_url(action='profiles'),
        icon='DefaultUser.png')
    add('Kodi-bibliotheek (Films & Series)', build_url(action='library'), icon='DefaultVideoPlaylists.png')
    if xbmc.getCondVisibility('System.HasAddon(plugin.video.themoviedb.helper)'):
        add('TMDb Helper: afspelen via Xstraem (voor skin-startschermen)', build_url(action='tmdbh_install'),
            folder=False, playable=False, icon='DefaultAddonVideo.png')
    add('Widgets voor je startscherm', build_url(action='widgets'), icon='DefaultAddonSkin.png')
    add('Downloads', build_url(action='downloads'), icon='DefaultFolder.png')
    if not xbmc.getCondVisibility('System.HasAddon(service.upnext)'):
        add('Up Next installeren (volgende aflevering met aftelling)', build_url(action='install_upnext'),
            folder=False, playable=False, icon='DefaultAddonService.png')
    add('Account en abonnement', build_url(action='account'), folder=False, playable=False, icon='DefaultUser.png')
    add('Cache vernieuwen', build_url(action='clear_cache'), folder=False, playable=False, icon='DefaultAddonService.png')
    add('Instellingen', build_url(action='settings'), folder=False, playable=False, icon='DefaultAddonProgram.png')
    end()


# ---------------------------------------------------------------------------
# TMDb Helper-speler: films en series van je skin-startscherm afspelen via je eigen provider
# ---------------------------------------------------------------------------
TMDBH_PLAYER = {
    'name': 'Xstraem (eigen IPTV)',
    'plugin': 'plugin.video.xstraem',
    'priority': 100,
    'is_resolvable': 'true',
    'play_movie': 'plugin://plugin.video.xstraem/?action=tmdb_play&type=movie&tmdb={tmdb}&title={title_url}&year={year}',
    'play_episode': 'plugin://plugin.video.xstraem/?action=tmdb_play&type=episode&tmdb={tmdb}&season={season}'
                    '&episode={episode}&title={showname_url}&year={year}',
}


def install_tmdbh_player(silent=False):
    if not xbmc.getCondVisibility('System.HasAddon(plugin.video.themoviedb.helper)'):
        if not silent:
            xbmcgui.Dialog().ok('TMDb Helper', 'TMDb Helper is niet geinstalleerd.')
        return False
    folder = xbmcvfs.translatePath('special://profile/addon_data/plugin.video.themoviedb.helper/players/')
    os.makedirs(folder, exist_ok=True)
    changed = _write_if_changed(os.path.join(folder, 'xstraem.json'), json.dumps(TMDBH_PLAYER, indent=2))
    if not silent:
        notify('Xstraem staat nu in TMDb Helper als speler')
    return changed


def _norm_title(t):
    return re.sub(r'[^a-z0-9]+', '', (t or '').lower())


def _pick_version(hits, label):
    if not hits:
        return None
    if len(hits) == 1:
        return hits[0]
    rank = lambda h: COUNTRIES.index(cat_country(h.get('_cat', ''))) if cat_country(h.get('_cat', '')) in COUNTRIES else 99
    hits = sorted(hits, key=rank)
    rows = ['%s  [COLOR %s]%s - %s[/COLOR]' % (pretty_title(h.get('name')), DIM, country_label(cat_country(h.get('_cat', ''))),
                                               clean_name(h.get('_cat', ''))) for h in hits]
    sel = xbmcgui.Dialog().select('%s: kies een versie' % label, rows)
    return hits[sel] if sel >= 0 else None


def _find(kind, tmdb, title, year):
    pool = streams_in_many(kind, my_categories(kind))
    hits, seen = [], set()
    for s in pool:
        if str(s.get('tmdb') or '') == str(tmdb):
            key = s.get('stream_id') or s.get('series_id')
            if key not in seen:
                seen.add(key)
                hits.append(s)
    if not hits and title:
        want = _norm_title(title)
        for s in pool:
            t, y = lib_title(s.get('name'))
            if _norm_title(t) == want and (not year or not y or str(y) == str(year)):
                key = s.get('stream_id') or s.get('series_id')
                if key not in seen:
                    seen.add(key)
                    hits.append(s)
    return hits


def tmdb_play(p):
    typ, tmdb = p.get('type'), p.get('tmdb')
    title, year = p.get('title', ''), p.get('year', '')
    fail = lambda msg: (notify(msg, 5000), xbmcplugin.setResolvedUrl(HANDLE, False, xbmcgui.ListItem()))
    if typ == 'movie':
        s = _pick_version(_find('vod', tmdb, title, year), title or 'Film')
        if not s:
            return fail('"%s" staat niet bij je provider' % (title or tmdb))
        return do_play({'kind': 'vod', 'id': s.get('stream_id'), 'ext': s.get('container_extension') or 'mp4',
                        'u': s.get('_url')})
    season, episode = str(int(p.get('season') or 0)), int(p.get('episode') or 0)
    show = _pick_version(_find('series', tmdb, title, year), title or 'Serie')
    if not show:
        return fail('"%s" staat niet bij je provider' % (title or tmdb))
    eps = episodes_by_season(series_info(show.get('series_id'))).get(season) or []
    ep = next((e for e in eps if str(e.get('episode_num')) == str(episode)), None)
    if not ep:
        return fail('Aflevering S%02dE%02d staat (nog) niet bij je provider' % (int(season), episode))
    return do_play({'kind': 'series', 'id': ep.get('id'), 'ext': ep.get('container_extension') or 'mkv',
                    'series': show.get('series_id'), 's': season, 'e': episode})


def widgets_menu():
    note('Kies in je skin: Widget toevoegen > Add-on > Xstraem > een van deze mappen')
    for label, url, icon in (
            ('Verder kijken / Laatst bekeken', build_url(action='history'), 'DefaultRecentlyAddedEpisodes.png'),
            ('Nieuwe films', build_url(action='recent_movies'), 'DefaultRecentlyAddedMovies.png'),
            ('Best beoordeelde films', build_url(action='top_movies'), 'DefaultMovieTitle.png'),
            ('Live sport nu', build_url(action='sport_now'), 'DefaultAddonPVRClient.png'),
            ('Favorieten', build_url(action='favorites'), 'DefaultFavourites.png')):
        add(label, url, icon=icon)
    end(cache=False)


# ---------------------------------------------------------------------------
# Downloads
# ---------------------------------------------------------------------------
def safe_filename(name):
    n = re.sub(r'\[/?(COLOR|B|I)[^\]]*\]', '', name or 'video')
    n = re.sub(r'[\\/:*?"<>|]+', ' ', n)
    return re.sub(r'\s+', ' ', n).strip()[:120] or 'video'


def _join(folder, name):
    return folder.rstrip('/\\') + ('/' if '://' in folder else os.sep) + name


def download(p):
    kind, iid, ext = p.get('kind'), p.get('id'), p.get('ext') or 'mp4'
    if p.get('u'):
        url = p['u']
        ext = url.rsplit('.', 1)[-1] if '.' in url.rsplit('/', 1)[-1] else ext
    elif kind == 'vod':
        url = '%s/movie/%s/%s/%s.%s' % (SERVER, USER, PASS, iid, ext)
    else:
        url = '%s/series/%s/%s/%s.%s' % (SERVER, USER, PASS, iid, ext)
    win = xbmcgui.Window(10000)
    if win.getProperty('xstraem.dl.active'):
        xbmcgui.Dialog().ok('Downloaden', 'Er loopt al een download:\n%s\n\nWacht tot die klaar is.' %
                            win.getProperty('xstraem.dl.active'))
        return
    if not xbmcvfs.exists(DOWNLOAD_PATH.rstrip('/\\') + '/'):
        xbmcvfs.mkdirs(DOWNLOAD_PATH)
    name = safe_filename(p.get('name'))
    dest = _join(DOWNLOAD_PATH, '%s.%s' % (name, ext))
    if not xbmcgui.Dialog().yesno('Downloaden', '%s\n\nOpslaan in: %s\n\nLet op: tijdens het downloaden gebruik je '
                                  'een verbinding van je abonnement.' % (name, DOWNLOAD_PATH)):
        return
    win.setProperty('xstraem.dl.active', name)
    win.clearProperty('xstraem.dl.cancel')
    bar = xbmcgui.DialogProgressBG()
    bar.create('Xstraem download', name)
    monitor = xbmc.Monitor()
    ok = False
    try:
        req = urllib.request.Request(url, headers={'User-Agent': UA})
        with urllib.request.urlopen(req, timeout=60) as r:
            total = int(r.headers.get('Content-Length') or 0)
            f = xbmcvfs.File(dest, 'w')
            done, last = 0, 0
            try:
                while True:
                    if monitor.abortRequested() or win.getProperty('xstraem.dl.cancel'):
                        raise RuntimeError('geannuleerd')
                    chunk = r.read(1024 * 512)
                    if not chunk:
                        break
                    f.write(bytearray(chunk))
                    done += len(chunk)
                    if time.time() - last > 1:
                        last = time.time()
                        pct = int(done * 100 / total) if total else 0
                        bar.update(pct, 'Xstraem download', '%s  %.0f / %s MB' % (
                            name, done / 1048576.0, '%.0f' % (total / 1048576.0) if total else '?'))
            finally:
                f.close()
        ok = True
    except Exception as e:
        log('download mislukt: %s' % e)
        xbmcvfs.delete(dest)
        notify('Download gestopt: %s' % e, 5000)
    finally:
        bar.close()
        win.clearProperty('xstraem.dl.active')
    if ok:
        notify('Download klaar: %s' % name, 5000)


def list_downloads():
    win = xbmcgui.Window(10000)
    if win.getProperty('xstraem.dl.active'):
        add('[COLOR %s]Bezig:[/COLOR] %s  [COLOR %s](klik om te stoppen)[/COLOR]' % (
            ACCENT, win.getProperty('xstraem.dl.active'), DIM), build_url(action='download_cancel'),
            folder=False, playable=False)
    folder = DOWNLOAD_PATH.rstrip('/\\') + ('/' if '://' in DOWNLOAD_PATH else os.sep)
    files = []
    if xbmcvfs.exists(folder):
        files = sorted(xbmcvfs.listdir(folder)[1])
    if not files and not win.getProperty('xstraem.dl.active'):
        note('Nog geen downloads. Kies "Downloaden" in het contextmenu van een film of aflevering.')
    for fn in files:
        full = folder + fn
        size = xbmcvfs.Stat(full).st_size() / 1048576.0
        li = make_item('%s  [COLOR %s]%.0f MB[/COLOR]' % (fn, DIM, size), {'icon': 'DefaultVideo.png'},
                       {'title': os.path.splitext(fn)[0]},
                       menu=[('Verwijderen', 'RunPlugin(%s)' % build_url(action='download_delete', f=full))])
        xbmcplugin.addDirectoryItem(HANDLE, full, li, isFolder=False)
    end('videos', cache=False)


def download_delete(f):
    if xbmcgui.Dialog().yesno('Verwijderen', 'Dit bestand verwijderen?\n%s' % f):
        xbmcvfs.delete(f)
        xbmc.executebuiltin('Container.Refresh')


# ---------------------------------------------------------------------------
# Kodi-bibliotheek (Films & Series)
# ---------------------------------------------------------------------------
QUALITY_RE = re.compile(r'\b(4K|8K|UHD|FHD|HD|SD|HEVC|H265|X265|HDR|DV|NL|EN|DUBBED|SUBBED|MULTI|NLSUBS|NL SUBS|'
                        r'VOSTFR|3D|REMUX|IMAX)\b', re.I)


def lib_title(name):
    """Schone titel + jaar voor een bibliotheekmap, zodat Kodi de juiste film/serie vindt."""
    t = clean_name(name)
    year = ''
    m = re.search(r'[\(\[]\s*((?:19|20)\d{2})\s*[\)\]]', t) or re.search(r'\b((?:19|20)\d{2})\s*$', t)
    if m:
        year = m.group(1)
        t = t[:m.start()] + t[m.end():]
    t = QUALITY_RE.sub(' ', t)
    t = re.sub(r'[\(\[]\s*[\)\]]', ' ', t)
    t = re.sub(r'\s+', ' ', t).strip(' -_.:')
    t = pretty_title(t) if t.upper() == t else t
    t = safe_filename(t) or 'Onbekend'
    if len(t) > 70:  # Windows-paden mogen niet te lang worden
        t = t[:70].rsplit(' ', 1)[0].rstrip(' -,.:')
    return t, year


def _write_if_changed(fpath, text):
    try:
        with io.open(fpath, 'r', encoding='utf-8') as f:
            if f.read() == text:
                return False
    except Exception:
        pass
    with io.open(fpath, 'w', encoding='utf-8') as f:
        f.write(text)
    return True


def _lib_choice(kind):
    data = _load('library.json', {})
    return data.get('%s|%s' % (SOURCE.get('name'), kind))


def _lib_save_choice(kind, ids):
    data = _load('library.json', {})
    data['%s|%s' % (SOURCE.get('name'), kind)] = ids
    _save('library.json', data)


def _video_db():
    folder = xbmcvfs.translatePath('special://database/')
    try:
        dbs = [f for f in os.listdir(folder) if re.match(r'MyVideos\d+\.db$', f)]
    except OSError:
        return None
    if not dbs:
        return None
    return os.path.join(folder, sorted(dbs, key=lambda f: int(re.findall(r'\d+', f)[0]))[-1])


def lib_register(folder, content):
    """Meldt een map aan in Kodi als Films/Series. Xstraem schrijft zelf volledige .nfo-bestanden, dus Kodi gebruikt
    'Alleen lokale informatie' en hoeft niets meer op te zoeken: duizenden keren sneller."""
    import sqlite3
    p = folder.rstrip('/\\') + os.sep
    scraper = 'metadata.local'
    rec, folders = (2147483647, 1) if content == 'movies' else (0, 0)
    db = _video_db()
    if db:
        con = sqlite3.connect(db, timeout=15)
        try:
            row = con.execute('SELECT idPath FROM path WHERE strPath=?', (p,)).fetchone()
            if row:
                con.execute('UPDATE path SET strContent=?, strScraper=?, scanRecursive=?, useFolderNames=?, '
                            'strSettings=?, noUpdate=0, exclude=0 WHERE idPath=?',
                            (content, scraper, rec, folders, '', row[0]))
            else:
                con.execute('INSERT INTO path (strPath, strContent, strScraper, scanRecursive, useFolderNames, '
                            'strSettings, noUpdate, exclude, allAudio, dateAdded) VALUES (?,?,?,?,?,?,0,0,0,?)',
                            (p, content, scraper, rec, folders, '',
                             datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
            con.commit()
        finally:
            con.close()
    # ook als bron zichtbaar maken (Video's > Bestanden)
    src_xml = xbmcvfs.translatePath('special://profile/sources.xml')
    name = 'Xstraem %s' % ('Films' if content == 'movies' else 'Series')
    try:
        tree = ET.parse(src_xml) if os.path.exists(src_xml) else ET.ElementTree(ET.Element('sources'))
        root = tree.getroot()
        video = root.find('video')
        if video is None:
            video = ET.SubElement(root, 'video')
            ET.SubElement(video, 'default', {'pathversion': '1'})
        if not any((s.findtext('path') or '') == p for s in video.findall('source')):
            s = ET.SubElement(video, 'source')
            ET.SubElement(s, 'name').text = name
            ET.SubElement(s, 'path', {'pathversion': '1'}).text = p
            ET.SubElement(s, 'allowsharing').text = 'true'
            tree.write(src_xml, encoding='utf-8', xml_declaration=False)
    except Exception as e:
        log('sources.xml: %s' % e)


def _rpc(method, params=None):
    try:
        return json.loads(xbmc.executeJSONRPC(json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': method,
                                                          'params': params or {}}))).get('result') or {}
    except Exception as e:
        log('JSON-RPC %s: %s' % (method, e))
        return {}


def _norm_path(p):
    return (p or '').replace('\\', '/').rstrip('/').lower()


def lib_remove_under(prefixes):
    """Verwijdert films/series uit de Kodi-bibliotheek waarvan het bestand onder een van de mappen valt."""
    pre = [_norm_path(p) + '/' for p in prefixes if p]
    if not pre:
        return 0
    hit = lambda f: any(_norm_path(f).startswith(x) or _norm_path(f) + '/' == x for x in pre)
    n = 0
    for m in _rpc('VideoLibrary.GetMovies', {'properties': ['file']}).get('movies', []):
        if hit(m.get('file')):
            _rpc('VideoLibrary.RemoveMovie', {'movieid': m['movieid']})
            n += 1
    for s in _rpc('VideoLibrary.GetTVShows', {'properties': ['file']}).get('tvshows', []):
        if hit(s.get('file')):
            _rpc('VideoLibrary.RemoveTVShow', {'tvshowid': s['tvshowid']})
            n += 1
    log('bibliotheek: %d items verwijderd' % n)
    return n


# ----------------------------------------------------------------- volledige .nfo-bestanden schrijven
from xml.sax.saxutils import escape as _x


def _tag(name, value, attrs=''):
    if value in (None, '', [], 0, 0.0):
        return ''
    return '  <%s%s>%s</%s>\n' % (name, attrs, _x(str(value)), name)


def _nfo_common(m, d):
    """Gedeelde velden voor film en serie uit TMDb (m) en providerinfo (d)."""
    out = ''
    rating, votes = m.get('rating') or d.get('rating') or 0, m.get('votes') or 0
    if rating:
        out += ('  <ratings>\n    <rating name="themoviedb" max="10" default="true">\n      <value>%.1f</value>\n'
                '      <votes>%d</votes>\n    </rating>\n  </ratings>\n' % (float(rating), int(votes or 0)))
    out += _tag('plot', m.get('plot') or d.get('plot'))
    out += _tag('tagline', m.get('tagline'))
    out += _tag('mpaa', m.get('mpaa'))
    for g in m.get('genres') or d.get('genres') or []:
        out += _tag('genre', g)
    for c in m.get('countries') or []:
        out += _tag('country', c)
    for s in m.get('studios') or []:
        out += _tag('studio', s)
    for x in m.get('directors') or d.get('directors') or []:
        out += _tag('director', x)
    for x in m.get('writers') or []:
        out += _tag('credits', x)
    out += _tag('premiered', m.get('premiered'))
    out += _tag('year', m.get('year') or d.get('year'))
    if m.get('tmdb'):
        out += '  <uniqueid type="tmdb" default="true">%s</uniqueid>\n' % _x(str(m['tmdb']))
    if m.get('imdb'):
        out += '  <uniqueid type="imdb">%s</uniqueid>\n' % _x(m['imdb'])
    for aspect, key in (('poster', 'poster'), ('clearlogo', 'clearlogo'), ('landscape', 'landscape')):
        url = m.get(key) or (d.get('poster') if key == 'poster' else '')
        if url:
            out += '  <thumb aspect="%s">%s</thumb>\n' % (aspect, _x(url))
    if m.get('fanart'):
        out += '  <fanart>\n    <thumb>%s</thumb>\n  </fanart>\n' % _x(m['fanart'])
    for i, a in enumerate((m.get('cast') or [])[:20]):
        out += '  <actor>\n    <name>%s</name>\n    <role>%s</role>\n    <order>%d</order>\n%s  </actor>\n' % (
            _x(a.get('name', '')), _x(a.get('role', '')), i,
            ('    <thumb>%s</thumb>\n' % _x(a['thumb'])) if a.get('thumb') else '')
    return out


def _movie_nfo(title, year, m, s):
    m = m or {}
    d = {'poster': s.get('stream_icon'), 'rating': to_float(s.get('rating')), 'year': year}
    out = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<movie>\n'
    out += _tag('title', m.get('title') or title) + _tag('originaltitle', m.get('originaltitle'))
    out += _tag('runtime', m.get('runtime'))
    out += _nfo_common(m, d)
    if m.get('trailer'):
        out += _tag('trailer', yt_trailer(m['trailer']))
    return out + '</movie>\n'


def _show_nfo(title, year, m, s):
    m = m or {}
    d = {'poster': s.get('cover'), 'rating': to_float(s.get('rating')), 'year': year, 'plot': s.get('plot'),
         'genres': [g.strip() for g in (s.get('genre') or '').split(',') if g.strip()]}
    out = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<tvshow>\n'
    out += _tag('title', m.get('title') or title) + _tag('originaltitle', m.get('originaltitle'))
    out += _nfo_common(m, d)
    for sn, url in sorted((m.get('seasons') or {}).items()):
        if url:
            out += '  <thumb aspect="poster" type="season" season="%s">%s</thumb>\n' % (_x(str(sn)), _x(url))
    return out + '</tvshow>\n'


def _episode_nfo(show, sn, en, e, te):
    ei = e.get('info') or {}
    if not isinstance(ei, dict):
        ei = {}
    title = re.sub(r'^.*?S\d+\s*E\d+\s*-?\s*', '', e.get('title') or '') or ''
    if te.get('title') and (not title or re.match(r'^(aflevering|episode)\s*\d+$', title, re.I)):
        title = te['title']
    out = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<episodedetails>\n'
    out += _tag('title', title or 'Aflevering %d' % en) + _tag('showtitle', show)
    out += '  <season>%d</season>\n  <episode>%d</episode>\n' % (sn, en)
    out += _tag('plot', te.get('plot') or ei.get('plot'))
    out += _tag('aired', te.get('aired'))
    runtime = int(te.get('runtime') or 0) or int(int(ei.get('duration_secs') or 0) / 60)
    out += _tag('runtime', runtime)
    rating = to_float(te.get('rating')) or to_float(ei.get('rating'))
    if rating:
        out += ('  <ratings>\n    <rating name="themoviedb" max="10" default="true">\n      <value>%.1f</value>\n'
                '    </rating>\n  </ratings>\n' % rating)
    for x in te.get('directors') or []:
        out += _tag('director', x)
    for x in te.get('writers') or []:
        out += _tag('credits', x)
    thumb = te.get('thumb') or ei.get('movie_image')
    if thumb:
        out += '  <thumb>%s</thumb>\n' % _x(thumb)
    for i, a in enumerate((te.get('cast') or [])[:10]):
        out += '  <actor>\n    <name>%s</name>\n    <role>%s</role>\n    <order>%d</order>\n%s  </actor>\n' % (
            _x(a.get('name', '')), _x(a.get('role', '')), i,
            ('    <thumb>%s</thumb>\n' % _x(a['thumb'])) if a.get('thumb') else '')
    return out + '</episodedetails>\n'


# ----------------------------------------------------------------- menu en synchronisatie
LIB_LOCK = 'xstraem.library.busy'


def library_menu():
    last = _load('library_status.json', {})
    busy = xbmcgui.Window(10000).getProperty(LIB_LOCK)
    if busy:
        note('Bezig: %s (zie het balkje rechtsboven)' % busy)
    add('[B]Alles automatisch: films en series in de Kodi-bibliotheek[/B]', build_url(action='library_auto'),
        folder=False, playable=False, icon='DefaultVideoPlaylists.png')
    for kind, label in (('vod', 'Films'), ('series', 'Series')):
        st = last.get(kind) or {}
        info = ('  [COLOR %s](%s titels, bijgewerkt %s)[/COLOR]' % (DIM, st.get('count'), st.get('when'))) if st else ''
        add('%s: categorieen kiezen%s' % (label, info), build_url(action='library_sync', kind=kind),
            folder=False, playable=False, icon='DefaultMovies.png' if kind == 'vod' else 'DefaultTVShows.png')
    add('Bibliotheek nu bijwerken (nieuwe titels erbij, verdwenen eruit)', build_url(action='library_update'),
        folder=False, playable=False, icon='DefaultAddonService.png')
    add('Bibliotheek weghalen uit Kodi', build_url(action='library_clear'), folder=False, playable=False,
        icon='DefaultIconError.png')
    note('Alles gebeurt op de achtergrond: je kunt gewoon verder kijken. Daarna dagelijks automatisch bijgewerkt.')
    end(cache=False)


def _default_lib_cats(kind):
    first = COUNTRIES[0] if COUNTRIES else ''
    return [c for c in my_categories(kind) if not c['adult'] and c['country'] == first]


def library_auto():
    """Eén klik: standaardcategorieen van je hoofdland (of je eerdere keuze) voor films en series, op de achtergrond."""
    for kind in ('vod', 'series'):
        if _lib_choice(kind) is None:
            _lib_save_choice(kind, [c['id'] for c in _default_lib_cats(kind)])
    notify('Bibliotheek wordt op de achtergrond gevuld. Je kunt gewoon verder kijken.', 6000)
    library_update(auto=True)


def library_sync(kind, auto=False):
    cats = [c for c in my_categories(kind) if not c['adult']]
    if not cats:
        if not auto:
            xbmcgui.Dialog().ok('Bibliotheek', 'Geen categorieen gevonden voor jouw landen.')
        return
    saved = _lib_choice(kind)
    if auto:
        if saved is None:
            return
        cats = [c for c in cats if c['id'] in saved]
    else:
        labels = ['%s - %s' % (country_label(c['country']), clean_name(c['name'])) for c in cats]
        first = COUNTRIES[0] if COUNTRIES else ''
        if saved is not None:
            pre = [i for i, c in enumerate(cats) if c['id'] in saved]
        else:
            pre = [i for i, c in enumerate(cats) if c['country'] == first]
        chosen = xbmcgui.Dialog().multiselect('%s voor de Kodi-bibliotheek' % ('Films' if kind == 'vod' else 'Series'),
                                              labels, preselect=pre)
        if chosen is None:
            return
        cats = [cats[i] for i in chosen]
        _lib_save_choice(kind, [c['id'] for c in cats])
        notify('Wordt op de achtergrond klaargezet. Je kunt gewoon verder kijken.', 5000)
    win = xbmcgui.Window(10000)
    if win.getProperty(LIB_LOCK):
        if not auto:
            notify('De bibliotheek wordt al bijgewerkt (%s)' % win.getProperty(LIB_LOCK))
        return
    win.setProperty(LIB_LOCK, 'films' if kind == 'vod' else 'series')
    try:
        if kind == 'vod':
            n, removed = _sync_movies(cats)
        else:
            n, removed = _sync_series(cats)
        status = _load('library_status.json', {})
        status[kind] = {'count': n, 'when': datetime.datetime.now().strftime('%d-%m %H:%M')}
        _save('library_status.json', status)
        folder = LIB_MOVIES if kind == 'vod' else LIB_SHOWS
        lib_register(folder, 'movies' if kind == 'vod' else 'tvshows')
        if removed:
            lib_remove_under(removed)
        _wait_for_scan()
        xbmc.executebuiltin('UpdateLibrary(video,%s,false)' % (folder.rstrip('/\\') + os.sep))
        log('bibliotheek %s: Kodi leest %d titels in' % (kind, n))
    finally:
        win.clearProperty(LIB_LOCK)
    if not auto:
        notify('%d %s klaar. Kodi zet ze nu in de bibliotheek...' % (n, 'films' if kind == 'vod' else 'series'), 6000)


def _wait_for_scan(max_wait=600):
    """Niet een nieuwe scan starten terwijl Kodi nog bezig is (anders wordt de vorige afgebroken)."""
    mon, t = xbmc.Monitor(), time.time()
    while xbmc.getCondVisibility('Library.IsScanningVideo') and time.time() - t < max_wait:
        if mon.waitForAbort(2):
            return


class _BG(object):
    def __init__(self, title):
        self.bar = xbmcgui.DialogProgressBG()
        self.bar.create('Xstraem bibliotheek', title)
        self.last = 0

    def update(self, done, total, msg):
        if time.time() - self.last > 1 or done == total:
            self.last = time.time()
            self.bar.update(int(done * 100 / max(1, total)), 'Xstraem bibliotheek', msg)

    def close(self):
        self.bar.close()


def _strm_url(**kw):
    return BASE.rstrip('?') + '?' + urllib.parse.urlencode({k: v for k, v in kw.items() if v not in (None, '')})


def _sync_movies(cats):
    os.makedirs(LIB_MOVIES, exist_ok=True)
    items = streams_in_many('vod', cats) if cats else []
    uniq, seen = [], set()
    for s in items:
        title, year = lib_title(s.get('name'))
        folder_name = '%s (%s)' % (title, year) if year else title
        if folder_name.lower() not in seen:
            seen.add(folder_name.lower())
            uniq.append((folder_name, title, year, s))
    bar = _BG('Films: info ophalen...')
    keep, written, done = set(), [0], [0]

    def one(entry):
        folder_name, title, year, s = entry
        m = tmdb_meta('movie', s.get('tmdb'))  # 30 dagen bewaard: alleen nieuwe films kosten tijd
        d = os.path.join(LIB_MOVIES, folder_name)
        os.makedirs(d, exist_ok=True)
        written[0] += _write_if_changed(os.path.join(d, folder_name + '.strm'), _strm_url(
            action='play', kind='vod', id=s.get('stream_id'), ext=s.get('container_extension') or 'mp4',
            u=s.get('_url')))
        written[0] += _write_if_changed(os.path.join(d, folder_name + '.nfo'), _movie_nfo(title, year, m, s))
        keep.add(folder_name.lower())

    def safe(entry):
        try:
            one(entry)
        except Exception as e:
            log('bibliotheek: film overgeslagen (%s): %s' % (entry[0], e))
        done[0] += 1
        bar.update(done[0], len(uniq), 'Films: %d van %d' % (done[0], len(uniq)))

    try:
        pmap(safe, uniq, workers=10)  # TMDb, niet je provider: veilig om meer tegelijk te doen
    finally:
        bar.close()
    removed = []
    for name in os.listdir(LIB_MOVIES):
        if name.lower() not in keep:
            _rmtree(os.path.join(LIB_MOVIES, name))
            removed.append(os.path.join(LIB_MOVIES, name))
    log('bibliotheek films: %d (nieuw/gewijzigd %d bestanden, verwijderd %d)' % (len(keep), written[0], len(removed)))
    return len(keep), removed


def _rmtree(p):
    import shutil
    shutil.rmtree(p, ignore_errors=True)


def _sync_series(cats):
    os.makedirs(LIB_SHOWS, exist_ok=True)
    shows = streams_in_many('series', cats) if cats else []
    uniq, seen = [], set()
    for s in shows:
        title, year = lib_title(s.get('name'))
        key = '%s (%s)' % (title, year) if year else title
        if key.lower() not in seen:
            seen.add(key.lower())
            uniq.append((key, title, year, s))
    bar = _BG('Series: afleveringen en info ophalen...')
    keep, done, failed = set(), [0], [0]
    old = set(x.lower() for x in os.listdir(LIB_SHOWS))

    def one(entry):
        key, title, year, s = entry
        # alleen opnieuw vragen als de provider meldt dat de serie veranderd is
        info = series_info(s.get('series_id'), version=s.get('last_modified') or s.get('last_modified_at') or '')
        seasons = episodes_by_season(info)
        if not seasons:
            if key.lower() in old:
                keep.add(key.lower())  # tijdelijke fout: bestaande serie niet weggooien
            return
        m = tmdb_meta('tv', s.get('tmdb')) or {}
        d = os.path.join(LIB_SHOWS, key)
        os.makedirs(d, exist_ok=True)
        _write_if_changed(os.path.join(d, 'tvshow.nfo'), _show_nfo(title, year, m, s))
        wanted = {'tvshow.nfo'}
        show_name = m.get('title') or title
        for season, eps in seasons.items():
            sn = int(season) if str(season).isdigit() else 1
            tseason = tmdb_season(m.get('tmdb'), sn) if m.get('tmdb') else {}
            sd = 'Season %02d' % sn
            os.makedirs(os.path.join(d, sd), exist_ok=True)
            wanted.add(sd)
            for e in eps:
                en = int(e.get('episode_num') or 0) if str(e.get('episode_num') or 0).isdigit() else 0
                base_fn = '%s S%02dE%02d' % (key, sn, en)
                _write_if_changed(os.path.join(d, sd, base_fn + '.strm'), _strm_url(
                    action='play', kind='series', id=e.get('id'), ext=e.get('container_extension') or 'mkv',
                    series=s.get('series_id'), s=sn, e=en))
                _write_if_changed(os.path.join(d, sd, base_fn + '.nfo'),
                                  _episode_nfo(show_name, sn, en, e, tseason.get(str(en)) or {}))
                wanted.add(os.path.join(sd, base_fn + '.strm'))
                wanted.add(os.path.join(sd, base_fn + '.nfo'))
        for sd in [x for x in os.listdir(d) if x.startswith('Season ')]:
            for fn in os.listdir(os.path.join(d, sd)):
                if os.path.join(sd, fn) not in wanted:
                    os.remove(os.path.join(d, sd, fn))
        keep.add(key.lower())

    def safe(entry):
        try:
            one(entry)
        except Exception as e:
            failed[0] += 1
            if entry[0].lower() in old:
                keep.add(entry[0].lower())
            log('bibliotheek: serie overgeslagen (%s): %s' % (entry[0], e))
        done[0] += 1
        bar.update(done[0], len(uniq), 'Series: %d van %d' % (done[0], len(uniq)))

    try:
        pmap(safe, uniq, workers=5)  # je provider: rustig aan, zodat je niet geblokkeerd wordt
    finally:
        bar.close()
    removed = []
    for name in os.listdir(LIB_SHOWS):
        if name.lower() not in keep:
            _rmtree(os.path.join(LIB_SHOWS, name))
            removed.append(os.path.join(LIB_SHOWS, name))
    log('bibliotheek series: %d (overgeslagen %d, verwijderd %d)' % (len(keep), failed[0], len(removed)))
    return len(keep), removed


def library_update(auto=False):
    _write_if_changed(os.path.join(PROFILE, 'library_last'), str(int(time.time())))
    flag = os.path.join(PROFILE, 'library_running')
    _write_if_changed(flag, str(int(time.time())))  # blijft staan als Kodi tussentijds wordt afgesloten
    for kind in ('vod', 'series'):
        if _lib_choice(kind) is not None:
            library_sync(kind, auto=True)
    try:
        os.remove(flag)
    except OSError:
        pass
    if not auto:
        notify('Bibliotheek bijgewerkt')


def library_clear():
    if not xbmcgui.Dialog().yesno('Bibliotheek', 'Alle Xstraem-films en -series uit de Kodi-bibliotheek halen?'):
        return
    _rmtree(LIB_MOVIES)
    _rmtree(LIB_SHOWS)
    os.makedirs(LIB_MOVIES, exist_ok=True)
    os.makedirs(LIB_SHOWS, exist_ok=True)
    n = lib_remove_under([LIB_MOVIES, LIB_SHOWS])
    data = _load('library.json', {})
    for kind in ('vod', 'series'):
        data.pop('%s|%s' % (SOURCE.get('name'), kind), None)
    _save('library.json', data)
    _save('library_status.json', {})
    notify('Bibliotheek leeggemaakt (%d titels uit Kodi gehaald)' % n)


# ---------------------------------------------------------------------------
# Profielen
# ---------------------------------------------------------------------------
def _save_profiles(data):
    _save('profiles.json', data)
    clear_cache(silent=True)


def list_profiles():
    profs = _load_profiles()
    act = profs.get('active', -1)
    mark = lambda on: '[COLOR %s]> [/COLOR]' % ACCENT if on else '   '
    add('%sStandaard (uit instellingen)' % mark(act == -1), build_url(action='profile_use', i=-1), folder=False,
        playable=False, icon='DefaultUser.png')
    for i, p in enumerate(profs.get('list', [])):
        typ = 'M3U' if p.get('type') == 'm3u' else 'Xtream'
        add('%s%s  [COLOR %s]%s[/COLOR]' % (mark(act == i), p.get('name'), DIM, typ),
            build_url(action='profile_use', i=i), folder=False, playable=False, icon='DefaultUser.png',
            menu=[('Profiel verwijderen', 'RunPlugin(%s)' % build_url(action='profile_del', i=i))])
    add('[B]Profiel toevoegen...[/B]', build_url(action='profile_add'), folder=False, playable=False,
        icon='DefaultAddSource.png')
    end(cache=False)


def profile_add():
    d = xbmcgui.Dialog()
    typ = d.select('Soort account', ['Xtream Codes (server, gebruikersnaam, wachtwoord)',
                                     'M3U-afspeellijst (link)'])
    if typ < 0:
        return
    name = d.input('Naam van dit profiel (bijv. "Thuis" of "Provider 2")')
    if not name:
        return
    if typ == 0:
        server = d.input('Server-URL (bijv. http://provider.nl:8080)')
        user = d.input('Gebruikersnaam')
        pw = d.input('Wachtwoord', option=xbmcgui.ALPHANUM_HIDE_INPUT)
        if not (server and user and pw):
            return
        prof = {'name': name, 'type': 'xtream', 'server': server, 'username': user, 'password': pw}
        try:
            srv = server.rstrip('/') if server.startswith('http') else 'http://' + server.rstrip('/')
            info = http_json('%s/player_api.php?username=%s&password=%s' % (
                srv, urllib.parse.quote(user), urllib.parse.quote(pw)), timeout=20)
            if not (info.get('user_info') or {}).get('auth'):
                if not d.yesno('Profiel', 'Inloggen lukte niet met deze gegevens. Toch opslaan?'):
                    return
        except Exception as e:
            if not d.yesno('Profiel', 'Kon de server niet bereiken (%s). Toch opslaan?' % e):
                return
    else:
        url = d.input('M3U-link')
        if not url:
            return
        epg = d.input('EPG-link (XMLTV, optioneel)')
        prof = {'name': name, 'type': 'm3u', 'm3u_url': url, 'epg_url': epg}
        if XTREAM_LINK_RE.match(url):
            d.ok('Profiel', 'Dit is een Xtream-link. Xstraem gebruikt automatisch de Xtream-gegevens, zodat je ook '
                            'programmagids, terugkijken en film-info krijgt.')
    profs = _load_profiles()
    profs.setdefault('list', []).append(prof)
    profs['active'] = len(profs['list']) - 1
    _save_profiles(profs)
    notify('Profiel "%s" toegevoegd en actief' % name)
    xbmc.executebuiltin('Container.Refresh')


def profile_use(i):
    profs = _load_profiles()
    profs['active'] = int(i)
    _save_profiles(profs)
    name = 'Standaard' if int(i) < 0 else profs['list'][int(i)].get('name')
    notify('Actief profiel: %s' % name)
    xbmc.executebuiltin('Container.Refresh')


def profile_del(i):
    profs = _load_profiles()
    i = int(i)
    if 0 <= i < len(profs.get('list', [])) and xbmcgui.Dialog().yesno('Profiel', 'Profiel "%s" verwijderen?' %
                                                                      profs['list'][i].get('name')):
        profs['list'].pop(i)
        if profs.get('active') == i:
            profs['active'] = -1
        elif profs.get('active', -1) > i:
            profs['active'] -= 1
        _save_profiles(profs)
        xbmc.executebuiltin('Container.Refresh')


def clear_cache(silent=False):
    n = 0
    for fn in os.listdir(CACHE_DIR):
        try:
            os.remove(os.path.join(CACHE_DIR, fn))
            n += 1
        except Exception:
            pass
    if not silent:
        notify('Cache gewist (%d bestanden)' % n)


def router():
    p = dict(urllib.parse.parse_qsl(sys.argv[2][1:] if len(sys.argv) > 2 else ''))
    a = p.get('action')
    if a == 'settings':
        ADDON.openSettings()
        return
    if a in ('profiles', 'profile_add', 'profile_use', 'profile_del'):
        {'profiles': list_profiles, 'profile_add': profile_add}.get(a, lambda: None)()
        if a == 'profile_use':
            profile_use(p.get('i', -1))
        elif a == 'profile_del':
            profile_del(p.get('i', -1))
        return
    if not ((MODE == 'm3u' and M3U_URL) or (MODE != 'm3u' and SERVER and USER and PASS)):
        xbmcgui.Dialog().ok('Xstraem', 'Welkom! Vul eerst je gegevens in: Xtream Codes (server, gebruikersnaam, '
                                       'wachtwoord) of een M3U-link.')
        ADDON.openSettings()
        return
    page = int(p.get('page', 0) or 0)
    kind = p.get('kind')
    try:
        if a is None:
            main_menu()
        elif a == 'countries':
            menu_countries(kind)
        elif a == 'all_countries':
            menu_all_countries(kind)
        elif a == 'cats':
            menu_categories(kind, p.get('country', ''))
        elif a == 'list':
            if not adult_gate(p):
                return end()
            if kind == 'live':
                list_live(p['cat'])
            elif kind == 'vod':
                list_vod(p['cat'], page)
            else:
                list_series(p['cat'], page)
        elif a == 'movies_home':
            movies_home()
        elif a == 'recent_movies':
            list_recent_movies(page)
        elif a == 'top_movies':
            list_top_movies(page)
        elif a == 'similar':
            similar(p.get('tmdb'))
        elif a == 'seasons':
            list_seasons(p['id'])
        elif a == 'episodes':
            list_episodes(p['id'], p['season'])
        elif a == 'play':
            do_play(p)
        elif a == 'play_catchup':
            play_catchup(p)
        elif a == 'trailer':
            play_trailer(p.get('url'))
        elif a == 'epg':
            show_epg(p['id'], p.get('name', ''))
        elif a == 'catchup':
            menu_catchup()
        elif a == 'catchup_ch':
            list_catchup_channel(p['id'], p.get('name', ''))
        elif a == 'favorites':
            list_favorites()
        elif a == 'fav_add':
            fav_add(p)
        elif a == 'fav_del':
            fav_del(p)
        elif a == 'history':
            list_history()
        elif a == 'history_clear':
            _save('history.json', [])
            xbmc.executebuiltin('Container.Refresh')
        elif a == 'search':
            do_search(p.get('scope', 'mine'), p.get('q'))
        elif a == 'search_menu':
            search_menu()
        elif a == 'search_del':
            search_del(p.get('q', ''))
        elif a == 'all_in_country':
            all_in_country(kind, p.get('country', ''), page)
        elif a == 'sport_now':
            sport_now()
        elif a == 'download':
            download(p)
        elif a == 'downloads':
            list_downloads()
        elif a == 'download_cancel':
            xbmcgui.Window(10000).setProperty('xstraem.dl.cancel', '1')
            notify('Download wordt gestopt...')
        elif a == 'download_delete':
            download_delete(p.get('f'))
        elif a == 'prefetch':
            prefetch(p.get('kind'), p.get('ids'), p.get('back'))
        elif a == 'tmdb_play':
            tmdb_play(p)
        elif a == 'tmdbh_install':
            install_tmdbh_player(silent=p.get('silent') == '1')
        elif a == 'widgets':
            widgets_menu()
        elif a == 'library':
            library_menu()
        elif a == 'library_auto':
            library_auto()
        elif a == 'library_sync':
            library_sync(kind, auto=p.get('auto') == '1')
        elif a == 'library_update':
            library_update(auto=p.get('auto') == '1')
        elif a == 'library_clear':
            library_clear()
        elif a == 'library_remove':
            notify('%d titels uit de bibliotheek gehaald' % lib_remove_under([p.get('prefix', '')]))
        elif a == 'install_upnext':
            xbmc.executebuiltin('InstallAddon(service.upnext)', True)
        elif a == 'surprise':
            surprise()
        elif a == 'tools':
            tools_menu()
        elif a == 'account':
            show_account()
        elif a == 'pvr_setup':
            pvr_setup()
        elif a == 'clear_cache':
            clear_cache()
        elif a == 'noop':
            pass
    except Exception as e:
        import traceback
        log(traceback.format_exc())
        txt = str(e)
        if 'timed out' in txt or '10060' in txt or 'URLError' in type(e).__name__ or 'urlopen' in txt:
            xbmcgui.Dialog().ok('Xstraem', 'Je provider reageert niet.\n\nMeestal is dit een tijdelijke blokkade of storing '
                                'bij de provider. Probeer het later opnieuw, of zet een VPN aan.')
        else:
            xbmcgui.Dialog().ok('Xstraem', 'Er ging iets mis:\n%s\n\nProbeer Extra\'s > "Cache vernieuwen".' % e)


if __name__ == '__main__':
    router()
