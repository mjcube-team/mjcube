# MJCube

MJCube ist unser studentisches Projekt an der Universität Passau. Wir bauen einen Crawler, der die Dokumente eines mittelständischen Unternehmens in einen Datenraum einsammelt. Unter einem Datenraum verstehen wir einen geordneten Bestand, den ein KI-Modell über MCP nutzen kann. MCP (Model Context Protocol) ist ein offener Standard, mit dem Sprachmodelle einheitlich auf Daten und Werkzeuge zugreifen.

Das Repository ist privat und liegt unter [github.com/mjcube-team/mjcube](https://github.com/mjcube-team/mjcube).

## Team

Vier KI-Studierende im Bachelor: Maximilian Leukam (Maxi), Jonas Schröder, Julian Claßen und Julian Mitterer.

In Stufe 1 lernen alle vier dieselben Grundlagen. Ab Stufe 2 teilen wir die Arbeit so: Jonas holt die Daten ins System (Ingestion, also das Einsammeln und Anbinden der Quellen). Julian Claßen kümmert sich um Verarbeitung und Speicherung, Julian Mitterer um Sicherheit und Recht, Maxi um Markt und Wettbewerb.

## Stufe 1 (7.–13. Dezember 2026)

Ziel ist ein gemeinsamer Wortschatz, nicht das fertige Produkt. Am Ende der Woche könnt ihr die zentralen Begriffe erklären, habt jeweils einen kleinen eigenen MCP-Server für einen lokalen PDF-Ordner und erklärt den anderen in zehn Minuten ein fest zugeteiltes Thema. Den Tagesplan findet ihr in [docs/stufe-1.md](docs/stufe-1.md) und im Jira-Epic [KAN-12](https://maxileukam.atlassian.net/browse/KAN-12). Rechnet fest mit 90 bis 120 Minuten pro Tag.

## Loslegen

Ihr braucht ein GitHub-Konto und Git auf eurem Rechner. Eine vollständige lokale Kopie legt ihr so an (das nennt man klonen):

```bash
git clone https://github.com/mjcube-team/mjcube.git
cd mjcube
```

Für das offizielle MCP-SDK (die Programmbibliothek, mit der ihr das Protokoll nicht selbst nachbauen müsst) braucht ihr Python 3.11 oder neuer, sobald die Mini-Übung beginnt. Lokale Pfade und später eventuell Schlüssel gehören in eine Datei `.env`, die nur auf eurem Rechner liegt. Als Erinnerung dient [`.env.example`](.env.example); kopiert sie nach `.env` und tragt die Werte nur dort ein.

## Aufbau des Repositories

- `uebungen/maxi`, `uebungen/jonas`, `uebungen/julian-classen` und `uebungen/julian-mitterer` sind die Ordner, in denen jede Person ihren eigenen Übungs-Code schreibt. Die README-Dateien dort beschreiben nur die Aufgabe. Vorlagen für den Code gibt es bewusst nicht, den schreibt ihr selbst.
- `docs/stufe-1.md` ist der Sieben-Tage-Plan, `docs/entscheidungen.md` ein kurzes Protokoll wichtiger Entscheidungen.
- `CONTRIBUTING.md` beschreibt den Git-Ablauf und die Arbeitsregeln.
- `.gitignore` sagt Git, welche Dateien nicht ins Repository gehören, zum Beispiel virtuelle Umgebungen, die lokale `.env` und der Ordner `daten/`.
- `.env.example` und `.editorconfig` helfen bei lokalen Einstellungen und einer einheitlichen Dateiformatierung (UTF-8, Zeilenumbrüche im LF-Format, vier Leerzeichen in Python-Dateien).

Den Ordner `daten/` legt ihr nur lokal an, etwa für Übungs-PDFs. Er wird nicht mit hochgeladen. In diesen Ordner und ins Repository gehören keine Firmendaten, keine privaten Postfächer und keine Passwörter oder Schlüssel.

## Jira

Die Arbeit planen wir in Jira, nicht über GitHub-Issues. Das Board erreicht ihr unter [maxileukam.atlassian.net/jira/software/projects/KAN/boards/1](https://maxileukam.atlassian.net/jira/software/projects/KAN/boards/1).

Wichtige Vorgänge der Stufe 1: das Epic [KAN-12](https://maxileukam.atlassian.net/browse/KAN-12); die Mini-Übung [KAN-51](https://maxileukam.atlassian.net/browse/KAN-51) (Maxi), [KAN-52](https://maxileukam.atlassian.net/browse/KAN-52) (Jonas), [KAN-53](https://maxileukam.atlassian.net/browse/KAN-53) (Julian Claßen) und [KAN-54](https://maxileukam.atlassian.net/browse/KAN-54) (Julian Mitterer); die Vorträge [KAN-55](https://maxileukam.atlassian.net/browse/KAN-55) bis [KAN-58](https://maxileukam.atlassian.net/browse/KAN-58); der Teach-back-Termin [KAN-59](https://maxileukam.atlassian.net/browse/KAN-59).

Jira und GitHub sind über die App GitHub for Atlassian verbunden. Steht der Jira-Schlüssel (zum Beispiel `KAN-52`) im Branch-Namen, in der Commit-Nachricht oder im Titel des Pull Requests, erscheint die Aktivität am passenden Jira-Eintrag.

## Alltag in Kürze

1. Legt von `main` einen eigenen Branch an. Ein Branch ist eine Abzweigung, auf der ihr arbeitet, ohne den gemeinsamen Stand in `main` zu verändern. Der Name beginnt mit dem Jira-Schlüssel, etwa `KAN-52-mcp-server-jonas`.
2. Speichert eure Änderungen als Commit, also als benannten Zwischenstand, ebenfalls mit Jira-Schlüssel in der Nachricht.
3. Öffnet einen Pull Request. Das ist ein Änderungsvorschlag an `main`.
4. Ein anderes Teammitglied macht ein Review: es prüft die Änderung und gibt sie frei.
5. Danach wird per Squash-Merge übernommen. Merge heißt, die Änderung geht in `main`; beim Squash-Merge werden alle Commits des Branches zu einem einzigen Commit zusammengefasst. Anschließend wird der Branch gelöscht.

Direkt auf `main` wird nicht gepusht. Die Beispielbefehle stehen in [CONTRIBUTING.md](CONTRIBUTING.md).
