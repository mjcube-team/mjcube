# So arbeiten wir in diesem Repository

Diese Datei beschreibt den gemeinsamen Git-Ablauf. Die Begriffe Branch, Commit, Pull Request, Review, Merge und `.gitignore` sind in der [README](../README.md) erklärt. Hier stehen die Schritte mit konkreten Befehlen.

## Einmalig: Repository holen

```bash
git clone https://github.com/mjcube-team/mjcube.git
cd mjcube
```

Legt bei Bedarf eine lokale `.env` an (Vorlage: [`.env.example`](../.env.example) im Repository-Stamm). Diese Datei bleibt bei euch und wird durch `.gitignore` nicht mit hochgeladen.

## Der Ablauf für eine Aufgabe

Jeder Vorgang bekommt einen eigenen Branch, dessen Name mit dem Jira-Schlüssel beginnt. Das Beispiel unten gehört zu Jonas’ Mini-Übung [KAN-52](https://maxileukam.atlassian.net/browse/KAN-52). Ersetzt Schlüssel, Branch-Namen und Texte durch eure Aufgabe.

Zuerst den aktuellen Stand von `main` holen und den Branch anlegen:

```bash
git switch main
git pull origin main
git switch -c KAN-52-mcp-server-jonas
```

Dann arbeiten, die gewünschten Dateien vormerken und den Zwischenstand speichern. In der Commit-Nachricht steht der Jira-Schlüssel vorn:

```bash
git add projekt/uebungen/jonas/
git commit -m "KAN-52 erster Entwurf des MCP-Servers"
git push -u origin KAN-52-mcp-server-jonas
```

Auf GitHub öffnet ihr danach einen Pull Request gegen `main`. Im Titel steht wieder der Jira-Schlüssel, zum Beispiel `KAN-52 erster Entwurf des MCP-Servers`. In der Beschreibung hilft die Vorlage unter `.github/pull_request_template.md`.

Ein anderes Teammitglied macht das Review und gibt den Vorschlag frei (Approve). Eine Freigabe reicht. Anschließend führt die Person, die den Pull Request eröffnet hat, oder wer gerade zusammenführt, einen Squash-Merge nach `main` aus und löscht den Branch auf GitHub. Lokal könnt ihr ihn danach ebenfalls entfernen:

```bash
git switch main
git pull origin main
git branch -d KAN-52-mcp-server-jonas
```

Direkt auf `main` wird nicht gepusht und nicht festgeschrieben. Auch kleine Änderungen laufen über einen Branch und einen Pull Request.

## Jira-Schlüssel und Smart Commits

Jira und GitHub sind verbunden. Allein der Schlüssel im Branch-Namen, in der Commit-Nachricht oder im Pull-Request-Titel reicht, damit die Aktivität in Jira unter „Entwicklung“ erscheint.

Zusätzlich könnt ihr in der Commit-Nachricht einen Smart-Commit-Befehl anhängen, zum Beispiel `#comment`. Wenn diese Funktion in der Verbindung aktiv ist, schreibt Git damit einen Kommentar an den Jira-Eintrag:

```bash
git commit -m "KAN-52 erster Test #comment Server startet im Inspector"
```

Weitere typische Befehle sind `#time` für gebuchten Aufwand und `#done`, um den Eintrag als erledigt zu markieren. Nutzt `#done` nur, wenn die Aufgabe wirklich fertig ist, nicht bei einem Zwischenstand.

## Regeln

- Nicht direkt nach `main` pushen.
- Keine Geheimnisse, keine API-Schlüssel, keine Passwörter und keine echten Kundendaten oder Firmendokumente ins Repository. Eine `.env` bleibt lokal; ins Repository gehört höchstens `.env.example` ohne echte Werte.
- Übungs-PDFs liegen lokal im Ordner `daten/`, der ignoriert wird. Nur selbst erzeugte oder frei verfügbare Dateien, keine privaten Postfächer.
- Eigener Übungs-Code liegt unter `projekt/uebungen/<name>/`. Den Code schreibt ihr selbst, es gibt keine Vorlagen dafür. Der gemeinsame plain MCP-Server liegt im Repository-Stamm (`server.py`).
- In Commit-Nachrichten, Branch-Namen und Pull-Request-Titeln steht der Jira-Schlüssel.
