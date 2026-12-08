# MCP-Server-Übung – Julian Mitterer

Jira: [KAN-54](https://maxileukam.atlassian.net/browse/KAN-54) (Mini-Übung), zugehöriger Vortrag [KAN-57](https://maxileukam.atlassian.net/browse/KAN-57). Zeitraum: Samstag, 12. Dezember bis Sonntag, 13. Dezember 2026 (Beginn an Tag 6, Fertigstellung an Tag 7). Den Tagesplan findet ihr in [docs/stufe-1.md](../../docs/stufe-1.md).

## Ziel

Einen eigenen, ganz kleinen MCP-Server in Python mit dem offiziellen SDK bauen. Der Server gibt einen lokalen Ordner mit einigen PDFs als Resources frei und bietet mindestens ein einfaches Tool, zum Beispiel eine Liste der Dateinamen oder eine Suche nach einem Wort im Dateinamen. Als Vorbild dienen das Tutorial von Tag 3 und der Filesystem-Referenzserver. Testet ausschließlich mit dem MCP Inspector. Ziel ist nicht Schönheit, sondern dass ein anderer aus dem Team euren Server starten, den Ordner sehen und eine Datei lesen kann.

Den Code schreibt ihr selbst in diesem Ordner. Es gibt dafür keine Vorlage in diesem Repository.

## Fertig, wenn

- der Server startet und genau einen Übungsordner als Resources freigibt,
- mindestens ein einfaches Tool vorhanden ist,
- ihr mit dem MCP Inspector getestet habt,
- ein anderes Teammitglied den Server starten, den Ordner sehen und eine Datei lesen konnte.

## Hinweise

Nur selbst erzeugte oder frei verfügbare PDFs, keine echten Firmendaten und keine privaten Postfächer. Den Zugriff fest auf diesen einen Übungsordner beschränken und keine geheimen Dateien hineinlegen. Bei einem STDIO-Server nichts nach stdout schreiben (kein ungezieltes `print()`). Python 3.11 oder neuer.

Übungs-PDFs gehören in einen lokalen Ordner, zum Beispiel `daten/` im Repository-Stamm, der nicht mit hochgeladen wird.

## Nützliche offizielle Links

- [Build an MCP server](https://modelcontextprotocol.io/docs/develop/build-server) (Reiter Python)
- [MCP Inspector](https://modelcontextprotocol.io/docs/tools/inspector) und [modelcontextprotocol/inspector](https://github.com/modelcontextprotocol/inspector)
- [Filesystem-Referenzserver](https://github.com/modelcontextprotocol/servers/tree/main/src/filesystem) (zuerst die README lesen, nicht den Code abschreiben)
- [Official Python SDK](https://github.com/modelcontextprotocol/python-sdk) — Installation laut README: `uv add "mcp[cli]"` oder `pip install "mcp[cli]"`. Test zum Beispiel mit `uv run mcp dev server.py`, sofern eure Datei so heißt.

## Teach-back

Beim gemeinsamen Termin ([KAN-59](https://maxileukam.atlassian.net/browse/KAN-59)) erklärst du in zehn Minuten, frei und mit eigenen Worten, ohne Folienzwang: **Sicherheit schon im Kleinen**. Warum ein Server nur einen festgelegten Ordner sehen darf, warum ungezielte Ausgaben den Protokollkanal stören können, und warum echte Firmendaten in dieser Übung nichts zu suchen haben.
