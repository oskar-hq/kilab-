# Ylva Labs

Website von Ylva Labs, ylvalabs.de: „Neue Kunden für Dienstleister.“ LinkedIn-Terminservice für Video- und
Content-Agenturen im DACH-Raum. Stil: Öl-Renaissance (seit Dezember 2026). Rein statisches HTML/CSS/JS, kein Build-Schritt,
ausgeliefert über GitHub Pages vom Branch `claude/inspiring-babbage-yy5mi9`.

Die Zahlen im Abschnitt „III. Zahlen“ stammen anonymisiert aus dem Outreach-Cockpit eines aktuellen Kunden (Stand Ende November 2026). Seit 08.12.2026 kann das Cockpit sie automatisch liefern (Einstellung „Kundenzahlen aus Bereich“, Elemente `data-live="kunde…"`); bis dahin bleiben die festen Werte stehen.

Der Block „Und bei uns selbst“ zeigt seit 08.12.2026 die eigenen Zahlen aus dem Outreach-Cockpit. Eine GitHub Action
(`.github/workflows/zahlen.yml`, täglich und von Hand startbar) holt sie über `tools/zahlen.py` von
`https://system.ylvalabs.de/api/public/stats` und schreibt sie fest in `index.html` (Elemente mit `data-live="…"`).
Besucher verbinden sich deshalb nie mit dem Cockpit – die Datenschutzerklärung („nur Hosting“) bleibt richtig. Das
Cockpit macht alle 14 Tage einen Stand und veröffentlicht nur Verbesserungen (Einstellungen → Server und Anmeldung →
„Zahlen auf der Webseite“). Antwortet es nicht oder ist das Veröffentlichen aus, ändert die Action nichts.

## Struktur

```
index.html            Startseite (mit Anfrage-Quiz im Fenster, strukturierte Daten für Firma, Leistung und FAQ)
impressum.html        Impressum
datenschutz.html      Datenschutzerklärung (inkl. Anfrage-Fenster)
404.html              Fehlerseite (absolute Pfade, weil GitHub Pages sie für jede Adresse ausliefert)
favicon.ico/.svg      Favicon (Y der Wortmarke)
robots.txt, sitemap.xml
site.webmanifest
assets/site.css       Gestaltung und Animationen (Kommentar oben im CSS erklärt Idee, Farben, Schrift)
assets/site.js        Intro, Scroll-Tiefe, Einblenden, Hochzählen, Anfrage-Quiz
tools/zahlen.py       Eigene Zahlen aus dem Cockpit in index.html schreiben (GitHub Action, täglich)
assets/img/           Übermalte Motive, alle gemeinfrei (Met Museum Open Access, CC0)
assets/brand/         Wortmarke „YLVA“ (ylva.svg) und „YLVA LABS“ (ylva-labs.svg)
assets/icons/         App-Icons und Vorschaubild für Link-Vorschauen (og-image.jpg)
assets/fonts/         Inter Tight und Cormorant Garamond, selbst gehostet (SIL OFL 1.1)
assets/kunden/        Kundenlogos für später (noch nicht eingebaut, siehe README dort)
design/               Werkzeuge (Ölmalerei, Wortmarke), Vorschaubilder, Referenz des alten Pixel-Designs
```

## Lokal ansehen

```
python3 -m http.server 8000   # dann http://localhost:8000
```

## Zurück zur alten Pixel-Website

Die vorige Website ist unverändert gesichert:

- Branch `website-pixel` (Stand vom 5. Dezember 2026, Commit `3972476`).

Zurücksetzen: den Live-Branch wieder auf diesen Stand bringen, zum Beispiel mit
`git push --force-with-lease origin website-pixel:claude/inspiring-babbage-yy5mi9`.
Eine Minute später zeigt ylvalabs.de wieder die Pixel-Website. Die Öl-Website bleibt dabei im Branch
`claude/brave-galileo-jevbi5` erhalten.

## Offen

- Nach Gründung der UG den auskommentierten Block im Impressum übernehmen.
- In GitHub unter *Settings → Pages* „Enforce HTTPS“ prüfen.
