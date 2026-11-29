"""Brengt een nieuwe versie uit: versie ophogen, repository bouwen, committen, pushen en een GitHub-release maken.

Gebruik:  python release.py 3.3.0 "Korte omschrijving" release_notes.md
"""
import io
import json
import os
import re
import subprocess
import sys
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = 'HoltenbronxNL/xstraem'


def run(*cmd):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding='utf-8')


def token():
    out = subprocess.run(['git', 'credential', 'fill'], input='protocol=https\nhost=github.com\n\n',
                         capture_output=True, text=True, cwd=ROOT).stdout
    return re.search(r'^password=(.*)$', out, re.M).group(1).strip()


def gh(method, url, data=None, ctype='application/json'):
    body = data if isinstance(data, (bytes, type(None))) else json.dumps(data).encode('utf-8')
    req = urllib.request.Request(url, data=body, method=method, headers={
        'Authorization': 'token ' + token(), 'Accept': 'application/vnd.github+json', 'Content-Type': ctype})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode('utf-8'))


def main():
    version, summary, notes_file = sys.argv[1], sys.argv[2], sys.argv[3]
    notes = io.open(notes_file, encoding='utf-8').read()
    ax = os.path.join(ROOT, 'plugin.video.xstraem', 'addon.xml')
    t = io.open(ax, encoding='utf-8-sig').read()
    t = re.sub(r'(<addon id="plugin.video.xstraem" version=")[^"]+', r'\g<1>' + version, t, count=1)
    t = re.sub(r'<news>', '<news>v%s: %s ' % (version, summary), t, count=1)
    io.open(ax, 'w', encoding='utf-8', newline='\n').write(t)
    rd = os.path.join(ROOT, 'README.md')
    r = io.open(rd, encoding='utf-8-sig').read()
    r = re.sub(r'versie-[\d.]+-6FA8FF', 'versie-%s-6FA8FF' % version, r)
    r = re.sub(r'plugin\.video\.xstraem-[\d.]+\.zip', 'plugin.video.xstraem-%s.zip' % version, r)
    io.open(rd, 'w', encoding='utf-8', newline='\n').write(r)
    print(run(sys.executable, 'build_repo.py').stdout)
    # Geheime zoekwoorden staan in het lokale bestand .leakcheck (één per regel). Dat bestand gaat nooit naar GitHub.
    secrets_file = os.path.join(ROOT, '.leakcheck')
    if os.path.exists(secrets_file):
        words = [w.strip() for w in io.open(secrets_file, encoding='utf-8') if w.strip()]
        args = ['git', 'grep', '-n', '-I', '-F']
        for w in words:
            args += ['-e', w]
        leak = run(*args) if words else None
        if leak and leak.stdout.strip():
            sys.exit('STOP: inloggegevens gevonden in de repository!\n' + leak.stdout)
    run('git', 'add', '-A')
    run('git', 'commit', '-q', '-m', 'Xstraem %s: %s' % (version, summary))
    print(run('git', 'push', '-q').stderr.strip()[-200:])
    rel = gh('POST', 'https://api.github.com/repos/%s/releases' % REPO,
             {'tag_name': 'v' + version, 'target_commitish': 'main', 'name': 'Xstraem ' + version, 'body': notes})
    upload = rel['upload_url'].split('{')[0]
    for f in ('kodi/plugin.video.xstraem/plugin.video.xstraem-%s.zip' % version, 'kodi/repository.xstraem-1.0.0.zip'):
        data = open(os.path.join(ROOT, f), 'rb').read()
        a = gh('POST', upload + '?name=' + os.path.basename(f), data, 'application/zip')
        print('geupload:', a['browser_download_url'])
    print('release:', rel['html_url'])


if __name__ == '__main__':
    main()
