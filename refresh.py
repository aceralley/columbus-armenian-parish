"""Refresh the public issue link and rebuild the calendar. No subscriber data."""
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.request import urlopen
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
ISSUE = ROOT / 'content/newsletter.json'
FEED = 'https://us19.campaign-archive.com/feed?u=584114499d67d4315e4707024&id=4d2fadf097'
MAX_BYTES = 8_000_000

def latest(xml):
    if len(xml)>MAX_BYTES or b'<!ENTITY' in xml.upper():
        raise ValueError('Unexpected RSS document')
    channel = ET.fromstring(xml).find('channel')
    if channel is None or channel.findtext('link') != FEED:
        raise ValueError('Wrong audience')
    found = []
    for item in channel.findall('item'):
        url = (item.findtext('link') or '').strip()
        if not re.fullmatch(r'https://mailchi[.]mp/[a-zA-Z0-9_-]+/[a-zA-Z0-9_-]+', url):
            continue
        stamp = parsedate_to_datetime(item.findtext('pubDate'))
        if stamp.tzinfo and stamp <= datetime.now(timezone.utc):
            found.append((stamp.astimezone(timezone.utc), url))
    if not found:
        raise ValueError('No eligible public newsletter')
    return max(found)

def update(xml, destination=ISSUE):
    stamp, url = latest(xml)
    old = json.loads(destination.read_text())
    if stamp <= datetime.fromisoformat(old['published']):
        return False
    destination.write_text(json.dumps({'published':stamp.isoformat(),'url':url},indent=2)+'\n')
    return True

if __name__ == '__main__':
    failed = False
    try:
        with urlopen(FEED, timeout=20) as response:
            if response.geturl() != FEED:
                raise ValueError('Unexpected feed redirect')
            changed = update(response.read(MAX_BYTES+1))
        print('Updated the public issue.' if changed else 'Public issue already current.')
    except Exception as exc:
        # A newsletter outage must never prevent a calendar rollover.
        print('Keeping last good issue. Feed check failed:', type(exc).__name__,file=sys.stderr)
        failed = True
    subprocess.run([sys.executable, str(ROOT/'build.py')], cwd=ROOT, check=True)
    if failed:
        sys.exit(2)
