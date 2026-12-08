"""Eigene LinkedIn-Zahlen aus dem Outreach-Cockpit in index.html schreiben (Block „Und bei uns selbst“).

Läuft täglich über GitHub Actions (.github/workflows/zahlen.yml). So fragt nie der Browser eines Besuchers das
Cockpit an – die Zahlen stehen fest in der Seite (Datenschutz: keine Verbindung zu einem weiteren Server).

Das Cockpit macht alle 14 Tage einen Stand und veröffentlicht nur Verbesserungen (GET /api/public/stats). Antwortet es
nicht oder ist das Veröffentlichen aus, bleibt die Seite unverändert.

Aufruf: python3 tools/zahlen.py [index.html]   (Adresse über ZAHLEN_URL änderbar, z. B. zum Testen)
"""

import html
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone

URL = os.environ.get('ZAHLEN_URL', 'https://system.ylvalabs.de/api/public/stats')
MONATE = ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember']


def zahl(n: int) -> str:
    return f'{n:,}'.replace(',', '.')


def tag(ms: int) -> str:
    d = datetime.fromtimestamp(ms / 1000, tz=timezone.utc)
    return f'{d.day}. {MONATE[d.month - 1]} {d.year}'


def monat(iso: str) -> str:
    jahr, mon, _ = iso.split('-')
    return f'{MONATE[int(mon) - 1]} {jahr}'


def setze(seite: str, name: str, text: str, count: int | None = None) -> str:
    """Inhalt des Elements mit data-live="name" ersetzen (und data-count, wenn angegeben)."""
    muster = re.compile(r'(<(\w+)\b[^>]*\bdata-live="' + re.escape(name) + r'"[^>]*>)(.*?)(</\2>)', re.S)
    treffer = muster.search(seite)
    if not treffer:
        raise SystemExit(f'data-live="{name}" fehlt in der Seite')
    start = treffer.group(1)
    if count is not None:
        start = re.sub(r'data-count="[^"]*"', f'data-count="{count}"', start)
    return seite[: treffer.start()] + start + html.escape(text, quote=False) + treffer.group(4) + seite[treffer.end() :]


def main() -> int:
    pfad = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
    try:
        with urllib.request.urlopen(urllib.request.Request(URL, headers={'User-Agent': 'ylvalabs-website'}), timeout=20) as antwort:
            s = json.load(antwort)
    except Exception as fehler:  # aus, nicht erreichbar oder kaputt: Seite bleibt, wie sie ist
        print(f'Keine Zahlen ({fehler}) – nichts geändert.')
        return 0
    if not s.get('updatedAt'):
        print('Noch kein veröffentlichter Stand – nichts geändert.')
        return 0

    with open(pfad, encoding='utf-8') as datei:
        seite = datei.read()
    neu = seite
    if s.get('acceptRate'):
        r = s['acceptRate']
        neu = setze(neu, 'acceptRate', f"{r['percent']} %", r['percent'])
        neu = setze(neu, 'acceptText', f"{zahl(r['count'])} von {zahl(r['of'])} angefragten Entscheidern haben die Anfrage angenommen.")
    if s.get('replyRate'):
        r = s['replyRate']
        neu = setze(neu, 'replyRate', f"{r['percent']} %", r['percent'])
        neu = setze(neu, 'replyText', f"{zahl(r['count'])} Antworten auf {zahl(r['of'])} persönliche Erstnachrichten.")
    if s.get('meetings') and s.get('replies'):
        neu = setze(neu, 'meetings', zahl(s['meetings']['value']), s['meetings']['value'])
        seit = f" seit {monat(s['since'])}" if s.get('since') else ''
        neu = setze(neu, 'meetingsText', f"aus {zahl(s['replies']['value'])} Antworten{seit}.")
    neu = setze(neu, 'stand', f"Stand {tag(s['updatedAt'])}.")

    if neu == seite:
        print('Zahlen unverändert.')
        return 0
    with open(pfad, 'w', encoding='utf-8') as datei:
        datei.write(neu)
    print('Zahlen erneuert.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
