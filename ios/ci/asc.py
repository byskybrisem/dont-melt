#!/usr/bin/env python3
"""App Store Connect API helper. Touches only the bundle id below. Commands: prepare | processed <build>"""
import json, os, sys, time, urllib.request, urllib.error, urllib.parse
import jwt
BUNDLE = 'com.lvstedy.dontmelt'
KID, ISS = os.environ['ASC_KEY_ID'], os.environ['ASC_ISSUER_ID']; KEY = open(os.environ['ASC_KEY_PATH']).read()
def call(method, path, body=None):
    t = jwt.encode({'iss': ISS, 'iat': int(time.time()), 'exp': int(time.time()) + 900, 'aud': 'appstoreconnect-v1'}, KEY, algorithm='ES256', headers={'kid': KID})
    r = urllib.request.Request('https://api.appstoreconnect.apple.com' + path, method=method, data=json.dumps(body).encode() if body else None, headers={'Authorization': 'Bearer ' + t, 'Content-Type': 'application/json'})
    try: return json.load(urllib.request.urlopen(r, timeout=60))
    except urllib.error.HTTPError as e: sys.exit(f'App Store Connect {method} {path.split("?")[0]}: HTTP {e.code} ' + '; '.join(x.get('detail', '') for x in json.loads(e.read() or b'{}').get('errors', [])))
q = urllib.parse.quote
def bundle(): return next((b for b in call('GET', f'/v1/bundleIds?filter[identifier]={q(BUNDLE)}&limit=50')['data'] if b['attributes']['identifier'] == BUNDLE), None)
def app(): return next((a for a in call('GET', f'/v1/apps?filter[bundleId]={q(BUNDLE)}')['data'] if a['attributes']['bundleId'] == BUNDLE), None)
def out(k, v): print(f'::add-mask::{v}' if k == 'team' else f'{k} {v}'); open(os.environ.get('GITHUB_OUTPUT', '/dev/null'), 'a').write(f'{k}={v}\n')
if sys.argv[1] == 'prepare':
    b = bundle()
    if not b: b = call('POST', '/v1/bundleIds', {'data': {'type': 'bundleIds', 'attributes': {'identifier': BUNDLE, 'name': 'Dont Melt', 'platform': 'IOS'}}})['data']; print('registered', BUNDLE)
    out('team', b['attributes']['seedId']); a = app()
    if not a: sys.exit(f'No App Store Connect app record uses {BUNDLE}. Apple only allows creating it on the website: Apps > + > New App.')
    v = [int(x['attributes']['version']) for x in call('GET', f'/v1/builds?filter[app]={a["id"]}&sort=-uploadedDate&limit=50')['data'] if x['attributes']['version'].isdigit()]; out('build', max(v, default=0) + 1)
else:
    a = app(); n = sys.argv[2]
    for _ in range(60):
        d = call('GET', f'/v1/builds?filter[app]={a["id"]}&filter[version]={n}')['data']; s = d[0]['attributes']['processingState'] if d else 'NOT_VISIBLE'; print(time.strftime('%H:%M:%S'), s, flush=True)
        if s == 'VALID': print(f'build {n} processed'); sys.exit(0)
        if s in ('INVALID', 'FAILED'): sys.exit(f'build {n}: {s}')
        time.sleep(30)
    sys.exit('uploaded, but processing had not finished after 30 minutes')
