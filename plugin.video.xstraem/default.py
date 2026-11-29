# -*- coding: utf-8 -*-
"""Xstraem 3 - Xtream Codes IPTV add-on voor Kodi 20/21 (Python 3)."""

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


SERVER = setting('server').strip().rstrip('/')
if SERVER and not SERVER.startswith('http'):
    SERVER = 'http://' + SERVER
USER = setting('username').strip()
PASS = setting('password').strip()
COUNTRIES = [c.strip().upper() for c in setting('countries', 'NL,BE,DE,UK,EN,US').split(',') if c.strip()]
PAGE_SIZE = max(10, setting_int('page_size', 40))
CACHE_TTL = max(1, setting_int('cache_hours', 12)) * 3600
EPG_IN_LIST = setting_bool('epg_in_list', True)
LIVE_TS = setting_bool('live_ts', False)
TIMESHIFT = setting_bool('timeshift', True)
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
              'HBO', 'MTV', 'ESPN', 'CNN', 'NBA', 'NFL', 'UFC', 'WWE', 'F1', 'MCU', 'AI', 'ID', 'CIA', 'NOS'}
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


def clean_name(name):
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


def yt_trailer(t):
    t = (t or '').strip()
    if not t:
        return ''
    m = re.search(r'(?:v=|youtu\.be/|embed/)([\w-]{11})', t)
    vid = m.group(1) if m else (t if re.match(r'^[\w-]{11}$', t) else '')
    return 'plugin://plugin.video.youtube/play/?video_id=%s' % vid if vid else ''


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
    if d.get('cast'):
        try:
            t.setCast([xbmc.Actor(n.strip()) for n in d['cast'][:15] if n.strip()])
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
def categories(kind):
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
    act = {'live': 'get_live_streams', 'vod': 'get_vod_streams', 'series': 'get_series'}[kind]
    return api('action=%s&category_id=%s' % (act, cat_id)) or []


def streams_in_many(kind, cats):
    """Een groot verzoek per soort, gefilterd op de gekozen categorieen en apart gecachet."""
    names = {c['id']: c['name'] for c in cats}
    key = 'many|%s|%s|%s|%s' % (SERVER, USER, kind, hashlib.md5(','.join(sorted(names)).encode()).hexdigest())

    def build():
        act = {'live': 'get_live_streams', 'vod': 'get_vod_streams', 'series': 'get_series'}[kind]
        prog = xbmcgui.DialogProgress()
        prog.create('Xstraem', 'Catalogus ophalen (eenmalig, daarna razendsnel)...')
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
    return play_url('live', sid), li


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
# Films
# ---------------------------------------------------------------------------
def vod_info(sid):
    try:
        return api('action=get_vod_info&vod_id=%s' % sid, ttl=7 * 86400, timeout=15) or {}
    except Exception:
        return {}


def movie_item(s, info=None):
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
    label = name
    if rating:
        label += '  [COLOR %s]%.1f[/COLOR]' % (DIM, rating)
    ext = s.get('container_extension') or 'mp4'
    menu = [('Volledige info', 'Action(Info)')]
    if d['trailer']:
        menu.append(('Trailer bekijken', 'RunPlugin(%s)' % build_url(action='trailer', url=d['trailer'])))
    tmdb = i.get('tmdb_id') or s.get('tmdb')
    if tmdb:
        menu.append(('Vergelijkbare films', 'Container.Update(%s)' % build_url(action='similar', tmdb=tmdb)))
    menu += fav_menu('vod', sid, name, poster, ext)
    li = make_item(label, {'poster': poster, 'thumb': poster, 'icon': poster, 'fanart': fanart}, d,
                   playable=True, menu=menu)
    return play_url('vod', sid, ext), li


def render_movies(items, page, action, **extra):
    total = len(items)
    chunk = items[page * PAGE_SIZE:(page + 1) * PAGE_SIZE]
    infos = pmap(lambda s: vod_info(s.get('stream_id')), chunk, workers=6)
    for s, inf in zip(chunk, infos):
        url, li = movie_item(s, inf or {})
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
            url = '%s/movie/%s/%s/%s.%s' % (SERVER, USER, PASS, s.get('stream_id'), s.get('container_extension') or 'mp4')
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
def series_item(s):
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
    label = name + ('  [COLOR %s]%.1f[/COLOR]' % (DIM, rating) if rating else '')
    menu = [('Volledige info', 'Action(Info)')]
    if d['trailer']:
        menu.append(('Trailer bekijken', 'RunPlugin(%s)' % build_url(action='trailer', url=d['trailer'])))
    menu += fav_menu('series', s.get('series_id'), name, poster)
    li = make_item(label, {'poster': poster, 'thumb': poster, 'icon': poster,
                           'fanart': first(s.get('backdrop_path')) or FANART}, d, menu=menu)
    return build_url(action='seasons', id=s.get('series_id')), li


def list_series(cat, page):
    render_series(streams_in('series', cat), page, 'list', kind='series', cat=cat)


def render_series(items, page, action, **extra):
    chunk = items[page * PAGE_SIZE:(page + 1) * PAGE_SIZE]
    for s in chunk:
        url, li = series_item(s)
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
        render_series(uniq, page, 'all_in_country', kind=kind, country=country)


def sport_now():
    cats = [c for c in my_categories('live') if SPORT_CAT_RE.search(c['name'])]
    chans = [s for s in streams_in_many('live', cats) if not NO_EVENT_RE.search(s.get('name') or '')]
    events, regular, seen = [], [], set()
    for s in chans:
        if s.get('stream_id') in seen:
            continue
        seen.add(s.get('stream_id'))
        body = clean_name(s.get('name'))
        if EVENT_CAT_RE.search(s.get('_cat', '')):
            if EVENT_NAME_RE.search(body):
                events.append(s)
        else:
            regular.append(s)
    if events:
        add('[B][COLOR %s]Evenementen nu en vandaag (%d)[/COLOR][/B]' % (ACCENT, len(events)), build_url(action='noop'),
            folder=False, playable=False)
        for s in events:
            url, li = channel_item(s)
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


def series_info(sid):
    return api('action=get_series_info&series_id=%s' % sid, ttl=6 * 3600) or {}


def list_seasons(sid):
    data = series_info(sid)
    info = data.get('info') or {}
    eps = data.get('episodes') or {}
    if isinstance(eps, list):
        grouped = {}
        for e in eps:
            grouped.setdefault(str(e.get('season') or 1), []).append(e)
        eps = grouped
    covers = {str(s.get('season_number')): s.get('cover_big') or s.get('cover') for s in data.get('seasons') or []}
    show = info.get('name') or ''
    fanart = first(info.get('backdrop_path')) or FANART
    keys = sorted(eps.keys(), key=lambda k: int(k) if str(k).isdigit() else 0)
    if len(keys) == 1:
        return list_episodes(sid, keys[0])
    for k in keys:
        poster = covers.get(str(k)) or info.get('cover') or ''
        li = make_item('Seizoen %s  [COLOR %s](%d afl.)[/COLOR]' % (k, DIM, len(eps[k])),
                       {'poster': poster, 'thumb': poster, 'fanart': fanart},
                       {'title': 'Seizoen %s' % k, 'tvshowtitle': show, 'season': int(k) if str(k).isdigit() else 0,
                        'plot': info.get('plot') or '', 'mediatype': 'season'})
        xbmcplugin.addDirectoryItem(HANDLE, build_url(action='episodes', id=sid, season=k), li, isFolder=True)
    end('seasons')


def list_episodes(sid, season):
    data = series_info(sid)
    info = data.get('info') or {}
    eps = data.get('episodes') or {}
    if isinstance(eps, list):
        lst = [e for e in eps if str(e.get('season') or 1) == str(season)]
    else:
        lst = eps.get(str(season)) or []
    show = info.get('name') or ''
    fanart = first(info.get('backdrop_path')) or FANART
    for e in lst:
        ei = e.get('info') or {}
        num = e.get('episode_num') or 0
        title = e.get('title') or 'Aflevering %s' % num
        title = re.sub(r'^.*?S\d+\s*E\d+\s*-?\s*', '', title) or title
        thumb = ei.get('movie_image') or info.get('cover') or ''
        d = {'title': title, 'tvshowtitle': show, 'season': int(season) if str(season).isdigit() else 0,
             'episode': int(num) if str(num).isdigit() else 0, 'plot': ei.get('plot') or '',
             'rating': to_float(ei.get('rating')), 'duration': int(ei.get('duration_secs') or 0) or None,
             'mediatype': 'episode'}
        ext = e.get('container_extension') or 'mkv'
        li = make_item('%sx%02d  %s' % (season, int(num) if str(num).isdigit() else 0, title),
                       {'thumb': thumb, 'icon': thumb, 'fanart': fanart}, d, playable=True,
                       menu=[('Volledige info', 'Action(Info)')])
        xbmcplugin.addDirectoryItem(HANDLE, play_url('series', e.get('id'), ext, series=sid, s=season, e=num),
                                    li, isFolder=False)
    end('episodes', [xbmcplugin.SORT_METHOD_EPISODE, xbmcplugin.SORT_METHOD_LABEL])


# ---------------------------------------------------------------------------
# Afspelen
# ---------------------------------------------------------------------------
def episodes_by_season(data):
    eps = data.get('episodes') or {}
    if isinstance(eps, list):
        grouped = {}
        for e in eps:
            grouped.setdefault(str(e.get('season') or 1), []).append(e)
        eps = grouped
    out = {}
    for k, lst in eps.items():
        out[str(k)] = sorted(lst, key=lambda e: int(e.get('episode_num') or 0) if str(e.get('episode_num') or 0).isdigit() else 0)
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
    if kind == 'live':
        url = live_stream_url(iid, force_ts=use_ts_shift)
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
                     'icon': icon, 'ts': int(time.time())})
    li = xbmcgui.ListItem(name, path=url, offscreen=True)
    li.setContentLookup(False)
    if use_ts_shift:
        li.setProperty('inputstream', 'inputstream.ffmpegdirect')
        li.setProperty('inputstream.ffmpegdirect.is_realtime_stream', 'true')
        li.setProperty('inputstream.ffmpegdirect.stream_mode', 'timeshift')
        li.setProperty('inputstream.ffmpegdirect.open_mode', 'ffmpeg')
    if url.endswith('.m3u8'):
        li.setMimeType('application/vnd.apple.mpegurl')
    elif url.endswith('.ts'):
        li.setMimeType('video/mp2t')
    xbmcplugin.setResolvedUrl(HANDLE, True, li)


def play_catchup(p):
    url = '%s/timeshift/%s/%s/%s/%s/%s.ts' % (SERVER, USER, PASS, p.get('dur'), p.get('start'), p.get('id'))
    li = xbmcgui.ListItem(p.get('name', 'Catch-up'), path=url)
    li.setContentLookup(False)
    li.setMimeType('video/mp2t')
    xbmcplugin.setResolvedUrl(HANDLE, True, li)


def play_trailer(url):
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
        add(label, play_url(kind, iid, f.get('ext', '')), folder=False,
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
    prog = xbmcgui.DialogProgress()
    prog.create('TV-gids koppelen', 'Zenders ophalen...')
    cats = [c for c in my_categories('live') if not c['adult']]
    chans = streams_in_many('live', cats)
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
        lines.append('%s/live/%s/%s/%s.ts' % (SERVER, USER, PASS, sid))
    m3u_path = os.path.join(PROFILE, 'xstraem_tv.m3u')
    with open(m3u_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')

    prog.update(30, '%d zenders klaar. Programmagids downloaden en filteren...' % len(seen))
    epg_path = os.path.join(PROFILE, 'xstraem_epg.xml')
    kept = 0
    try:
        resp = urllib.request.urlopen(urllib.request.Request(
            '%s/xmltv.php?username=%s&password=%s' % (SERVER, urllib.parse.quote(USER), urllib.parse.quote(PASS)),
            headers={'User-Agent': UA}), timeout=600)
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
                 ('epgUrl', '%s/xmltv.php?username=%s&password=%s' % (SERVER, USER, PASS)),
                 ('epgCache', 'true'), ('catchupEnabled', 'true'), ('logoPathType', '1')):
        text = _xml_set(text, k, v)
    with open(inst, 'w', encoding='utf-8') as f:
        f.write(text)
    xbmc.executebuiltin('EnableAddon(pvr.iptvsimple)')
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
            url, folder = play_url(h['kind'], h['id'], h.get('ext', '')), False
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
    add('Account en abonnement', build_url(action='account'), folder=False, playable=False, icon='DefaultUser.png')
    add('Cache vernieuwen', build_url(action='clear_cache'), folder=False, playable=False, icon='DefaultAddonService.png')
    add('Instellingen', build_url(action='settings'), folder=False, playable=False, icon='DefaultAddonProgram.png')
    end()


def clear_cache():
    n = 0
    for fn in os.listdir(CACHE_DIR):
        try:
            os.remove(os.path.join(CACHE_DIR, fn))
            n += 1
        except Exception:
            pass
    notify('Cache gewist (%d bestanden)' % n)


def router():
    p = dict(urllib.parse.parse_qsl(sys.argv[2][1:] if len(sys.argv) > 2 else ''))
    a = p.get('action')
    if a == 'settings':
        ADDON.openSettings()
        return
    if not (SERVER and USER and PASS):
        xbmcgui.Dialog().ok('Xstraem', 'Welkom! Vul eerst je server, gebruikersnaam en wachtwoord in.')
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
