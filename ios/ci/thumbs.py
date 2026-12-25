#!/usr/bin/env python3
"""Prints small copies of the test screenshots into the log, so a run can be looked at without downloading anything."""
import base64, json, os, subprocess, sys
d = sys.argv[1]; m = os.path.join(d, 'manifest.json')
if os.path.exists(m):
    for t in json.load(open(m)):
        for a in t['attachments']:
            f = os.path.join(d, a['exportedFileName'])
            if f.endswith('.png'):
                full = a['suggestedHumanReadableName'].startswith('shop-tr')  # App Review wants this one in full size
                subprocess.run(['sips', '-Z', '2868' if full else '960', '-s', 'format', 'jpeg', '-s', 'formatOptions', '60', f, '--out', '/tmp/t.jpg'], stdout=subprocess.DEVNULL)
                b = base64.b64encode(open('/tmp/t.jpg', 'rb').read()).decode(); n = a['suggestedHumanReadableName'].split('_')[0]
                for i in range(0, len(b), 4000): print(f'THUMB {n} {b[i:i+4000]}')
