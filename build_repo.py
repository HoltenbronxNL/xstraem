"""Bouwt de Kodi-repository in ./kodi (wordt via GitHub Pages gepubliceerd).

Gebruik:  python build_repo.py
"""
import hashlib
import os
import re
import shutil
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'kodi')
ADDONS = ['plugin.video.xstraem', 'repository.xstraem']
SKIP_DIRS = {'__pycache__', '.git'}


def version_of(addon_dir):
    with open(os.path.join(addon_dir, 'addon.xml'), encoding='utf-8-sig') as f:
        txt = f.read()
    return re.search(r'<addon[^>]*\sversion="([^"]+)"', txt).group(1), txt


def zip_addon(addon_id, version):
    src = os.path.join(ROOT, addon_id)
    dst_dir = os.path.join(OUT, addon_id)
    os.makedirs(dst_dir, exist_ok=True)
    zip_path = os.path.join(dst_dir, '%s-%s.zip' % (addon_id, version))
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
        for dp, dns, fns in os.walk(src):
            dns[:] = [d for d in dns if d not in SKIP_DIRS]
            for fn in fns:
                if fn.endswith('.pyc'):
                    continue
                full = os.path.join(dp, fn)
                z.write(full, os.path.relpath(full, ROOT).replace(os.sep, '/'))
    for asset in ('icon.jpg', 'fanart.jpg'):
        if os.path.exists(os.path.join(src, asset)):
            shutil.copy(os.path.join(src, asset), os.path.join(dst_dir, asset))
    return zip_path


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    parts, links = [], []
    for aid in ADDONS:
        ver, txt = version_of(os.path.join(ROOT, aid))
        zp = zip_addon(aid, ver)
        parts.append(re.sub(r'^<\?xml[^>]*\?>\s*', '', txt.strip()))
        rel = os.path.relpath(zp, OUT).replace(os.sep, '/')
        links.append((aid, ver, rel))
        print('gebouwd:', rel)
    addons_xml = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<addons>\n%s\n</addons>\n' % '\n'.join(parts)
    with open(os.path.join(OUT, 'addons.xml'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(addons_xml)
    with open(os.path.join(OUT, 'addons.xml.md5'), 'w', encoding='ascii') as f:
        f.write(hashlib.md5(addons_xml.encode('utf-8')).hexdigest())
    # Kodi bestandsbeheer leest links uit een HTML-index
    repo_zip = [l for l in links if l[0] == 'repository.xstraem'][0][2]
    with open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8') as f:
        f.write('<!DOCTYPE html><html><head><meta charset="utf-8"><title>Xstraem Kodi repository</title></head><body>\n')
        f.write('<h1>Xstraem Kodi repository</h1>\n')
        f.write('<a href="%s">%s</a><br>\n' % (repo_zip.split('/')[-1], repo_zip.split('/')[-1]))
        for aid, ver, rel in links:
            f.write('<a href="%s/">%s/</a><br>\n' % (aid, aid))
        f.write('</body></html>\n')
    # repository-zip ook in de hoofdmap van /kodi, zodat hij direct zichtbaar is in Kodi
    shutil.copy(os.path.join(OUT, repo_zip), os.path.join(OUT, repo_zip.split('/')[-1]))
    for aid, ver, rel in links:
        with open(os.path.join(OUT, aid, 'index.html'), 'w', encoding='utf-8') as f:
            f.write('<html><body><a href="%s">%s</a></body></html>\n' % (rel.split('/')[-1], rel.split('/')[-1]))
    open(os.path.join(ROOT, '.nojekyll'), 'w').close()
    import xml.etree.ElementTree as ET
    ET.parse(os.path.join(OUT, 'addons.xml'))
    for aid in ADDONS:
        ET.parse(os.path.join(ROOT, aid, 'addon.xml'))
    print('klaar en gevalideerd: kodi/addons.xml + md5 + index.html')


if __name__ == '__main__':
    main()
