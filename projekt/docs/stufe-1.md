# Stufe 1: Gemeinsame Basis

Gemeinsame Grundlagenwoche für MJCube, 7. bis 13. Dezember 2026 (Europe/Berlin). Das zugehörige Jira-Epic ist [KAN-12](https://maxileukam.atlassian.net/browse/KAN-12), das Board liegt unter [KAN](https://maxileukam.atlassian.net/jira/software/projects/KAN/boards/1). Quelle für den Plan ist das Recherche-Heft *Recherche-Material: Datenraum-Crawler mit MCP* (Stand 3. Dezember 2026) sowie die Vorgänge in Jira.

## Ziel

Nicht das fertige Produkt entwerfen, sondern denselben Wortschatz haben. Am Ende könnt ihr erklären, was MCP, RAG, Embeddings, Vektorsuche und Chunking sind, habt jeweils einen kleinen eigenen MCP-Server laufen und könnt den anderen in zehn Minuten ein Thema erklären. MCP ist in der [README](../README.md) erklärt. Die übrigen Begriffe:

- **RAG** (Retrieval-Augmented Generation): Das Modell sucht zuerst passende Textstellen und formuliert erst dann die Antwort, statt nur aus dem Gedächtnis zu raten.
- **Embeddings**: Zahlenvektoren, die die Bedeutung eines Textes abbilden; ähnliche Texte liegen im Vektorraum nah beieinander.
- **Vektorsuche**: findet die inhaltlich nächsten Stücke zu einer Frage.
- **Chunking**: das Zerlegen langer Dokumente in solche Stücke, bevor sie gespeichert werden.

Zeitaufwand: fest 90 bis 120 Minuten pro Tag. Alle vier lernen dieselben Grundlagen.

## Regeln

Lest primäre Quellen (offizielle Dokumentation und Originaltexte), nicht nur Zusammenfassungen von KI-Assistenten. Was in die Notizen wandert, prüft ihr auf der Originalseite nach.

Was ihr an einem Tag nicht schafft, rutscht nicht einfach in den nächsten: zuerst optionale Quellen streichen. Pflichtstücke stehen ohne den Zusatz „optional“.

Für die Mini-Übung nur selbst erzeugte oder frei verfügbare PDFs, keine echten Firmendaten und keine privaten Postfächer. Das offizielle Python-SDK verlangt Python 3.11 oder neuer.

Die unversionierten Adressen der MCP-Dokumentation haben am 3. Dezember 2026 auf die Protokollfassung 2026-07-28 weitergeleitet. Wenn eine Seite anders aussieht als beschrieben, gilt immer der Text auf der Website.

## Überblick

| Tag | Datum | Jira | Thema |
| --- | --- | --- | --- |
| 1 | Mo 7.12.2026 | [KAN-13](https://maxileukam.atlassian.net/browse/KAN-13) | Was MCP ist und wie es zusammenhängt |
| 2 | Di 8.12.2026 | [KAN-14](https://maxileukam.atlassian.net/browse/KAN-14) | Spezifikation im Überblick und offizielles Python-SDK |
| 3 | Mi 9.12.2026 | [KAN-15](https://maxileukam.atlassian.net/browse/KAN-15) | Offizielles Tutorial: einen MCP-Server bauen |
| 4 | Do 10.12.2026 | [KAN-16](https://maxileukam.atlassian.net/browse/KAN-16) | Sprachmodelle verstehen und RAG im Zusammenhang sehen |
| 5 | Fr 11.12.2026 | [KAN-17](https://maxileukam.atlassian.net/browse/KAN-17) | Embeddings und Vektorsuche |
| 6 | Sa 12.12.2026 | [KAN-18](https://maxileukam.atlassian.net/browse/KAN-18) | Chunking verstehen und Mini-Übung beginnen |
| 7 | So 13.12.2026 | [KAN-19](https://maxileukam.atlassian.net/browse/KAN-19) | Mini-Übung beenden und Teach-back vorbereiten |

Die Mini-Übung hat eigene Vorgänge: [KAN-51](https://maxileukam.atlassian.net/browse/KAN-51) Maxi, [KAN-52](https://maxileukam.atlassian.net/browse/KAN-52) Jonas, [KAN-53](https://maxileukam.atlassian.net/browse/KAN-53) Julian Claßen, [KAN-54](https://maxileukam.atlassian.net/browse/KAN-54) Julian Mitterer. Die Aufgabentexte liegen unter `projekt/uebungen/<name>/`. Die Vorträge sind [KAN-55](https://maxileukam.atlassian.net/browse/KAN-55) bis [KAN-58](https://maxileukam.atlassian.net/browse/KAN-58), den gemeinsamen Termin organisiert Maxi unter [KAN-59](https://maxileukam.atlassian.net/browse/KAN-59).

Fertig ist Stufe 1, wenn alle vier Tag 1 bis Tag 7 erledigt haben, jede Person einen eigenen winzigen MCP-Server für einen lokalen PDF-Ordner mit dem MCP Inspector getestet hat, ein anderes Teammitglied den Server starten, den Ordner sehen und eine Datei lesen konnte und der Teach-back-Termin stattgefunden hat.

## Tag 1 · Montag, 7. Dezember · [KAN-13](https://maxileukam.atlassian.net/browse/KAN-13)

Heute geht es nur ums Verstehen. MCP unterscheidet drei Rollen: Der **Host** ist die KI-Anwendung (etwa ein Chatfenster), der **Client** sitzt im Host und spricht das Protokoll, der **Server** stellt Daten oder Werkzeuge bereit. Server können drei Arten von Fähigkeiten anbieten: **Resources** (lesbare Daten wie Dateiinhalte), **Tools** (Funktionen, die das Modell mit Zustimmung der Nutzerin oder des Nutzers aufrufen darf) und **Prompts** (vorbereitete Vorlagen). Lest in dieser Reihenfolge und macht euch zu jeder Rolle und jeder Fähigkeit ein eigenes Beispiel auf einen Zettel.

Pflichtquellen:

1. [What is the Model Context Protocol (MCP)?](https://modelcontextprotocol.io/docs/getting-started/intro) — offizielle Einführung. 20–30 Min.
2. [Architecture overview](https://modelcontextprotocol.io/docs/learn/architecture) — wie Host, Client und Server zusammenarbeiten. 30–40 Min.
3. [Understanding MCP servers](https://modelcontextprotocol.io/docs/learn/server-concepts) — Resources, Tools und Prompts aus Sicht des Servers. 20–30 Min.
4. [Introducing the Model Context Protocol](https://www.anthropic.com/news/model-context-protocol) — Ankündigung von Anthropic vom 25. November 2024. 10–15 Min.

Fertig, wenn alle vier Pflichtquellen auf der Originalseite gelesen sind, eigene Beispiele zu den drei Rollen und zu Resources, Tools und Prompts notiert sind und die Unteraufgabe der eigenen Person in Jira auf erledigt steht.

## Tag 2 · Dienstag, 8. Dezember · [KAN-14](https://maxileukam.atlassian.net/browse/KAN-14)

Die Spezifikation lest ihr nicht von vorn bis hinten. Es reicht die Einstiegsseite, damit ihr die verbindlichen Begriffe kennt: **JSON-RPC** als Nachrichtenformat (ein schlichtes Schema für Anfrage und Antwort) sowie die Unterscheidung von Kernfunktionen und optionalen Erweiterungen. Danach wechselt ihr zum offiziellen Python-SDK. Die deutschsprachige Einstiegsdokumentation führt von der Installation zum ersten getesteten Server. Wenn die Zeit reicht, könnt ihr das kurze Beispiel aus dem GitHub-README im **MCP Inspector** öffnen, dem offiziellen Testwerkzeug. Der Befehl steht in der SDK-Dokumentation.

Pflichtquellen:

1. [Specification (aktuelle Fassung)](https://modelcontextprotocol.io/specification/latest) — heute nur die Übersichtsseite. 25–40 Min.
2. [SDKs](https://modelcontextprotocol.io/docs/sdk) — offizielle Liste, für euch zählt vor allem Python. 10 Min.
3. [Einstieg – MCP Python SDK](https://py.sdk.modelcontextprotocol.io/de/get-started/) — Installation, erster Server, Tests, auf Deutsch. 30–45 Min.
4. [modelcontextprotocol/python-sdk](https://github.com/modelcontextprotocol/python-sdk) — offizielles Repositorium, Python 3.11+, Installation laut README mit `uv add "mcp[cli]"` oder `pip install "mcp[cli]"`. 15 Min.

Fertig, wenn die Übersichtsseite der Spezifikation, die SDK-Liste und der deutschsprachige Einstieg gelesen sind, die Installation nachvollzogen ist (Python 3.11+) und die Unteraufgabe in Jira erledigt ist. Den Beispielserver im Inspector zu öffnen ist optional, wenn die Zeit reicht.

## Tag 3 · Mittwoch, 9. Dezember · [KAN-15](https://maxileukam.atlassian.net/browse/KAN-15)

Heute baut ihr gemeinsam, aber jeder an seinem Rechner, den Wetter-Server aus dem offiziellen Tutorial. Das Beispiel stellt zwei Tools bereit, `get_alerts` und `get_forecast`. Das Tutorial prüft den Server unter anderem mit Claude for Desktop; wenn ihr diesen Client nicht einrichten wollt oder könnt, testet ihr stattdessen mit dem MCP Inspector. Anschließend schaut ihr euch den Referenzserver für das Dateisystem an. Zuerst die README lesen, nicht den Code abschreiben. Genau dieses Muster braucht ihr für die Mini-Übung an Tag 6 und 7.

Pflichtquellen:

1. [Build an MCP server](https://modelcontextprotocol.io/docs/develop/build-server) — Reiter Python, vollständig durcharbeiten. Bei STDIO-Servern nichts nach stdout schreiben (kein ungezieltes `print()`). STDIO ist der einfache Kanal über die Standard-Ein- und -Ausgabe, über den viele lokale MCP-Server mit dem Host sprechen. 60–90 Min.
2. [MCP Inspector](https://modelcontextprotocol.io/docs/tools/inspector) und das Repositorium [modelcontextprotocol/inspector](https://github.com/modelcontextprotocol/inspector). 15–20 Min.
3. [Filesystem-Referenzserver](https://github.com/modelcontextprotocol/servers/tree/main/src/filesystem), übergeordnet [modelcontextprotocol/servers](https://github.com/modelcontextprotocol/servers). 15–20 Min.

Fertig, wenn das Tutorial durchgearbeitet ist, der Wetter-Server im Inspector getestet wurde, der STDIO-Hinweis beachtet ist, die README des Filesystem-Servers gelesen ist und die Unteraufgabe in Jira erledigt ist.

## Tag 4 · Donnerstag, 10. Dezember · [KAN-16](https://maxileukam.atlassian.net/browse/KAN-16)

Bevor ihr Datenräume baut, braucht ihr ein Bild davon, was ein großes Sprachmodell kann und wo es halluziniert, also unsichere Inhalte als Tatsache ausgibt. Dafür ist Kapitel 1 des frei zugänglichen Hugging-Face-Kurses gedacht, auch auf Deutsch. Danach der kurze DeepLearning.AI-Kurs „LangChain: Chat with Your Data“. Er führt durch den typischen RAG-Ablauf: Dokumente laden, zerlegen, als Embeddings speichern, passende Stellen suchen und erst dann antworten.

Der LangChain-Kurs dauert laut Anbieter 1 Stunde 18 Minuten (Stand der Kursseite: aktualisiert am 7. Oktober 2025, Niveau Beginner, Unterricht von Harrison Chase). Wenn die 1,5 Stunden knapp werden, beendet ihr Kapitel 1 vollständig und macht vom LangChain-Kurs mindestens die Lektionen zu Laden, Zerlegen und Embeddings; den Rest holt ihr am nächsten Tag nach, bevor neue Quellen beginnen.

Pflichtquellen:

1. [Hugging-Face-LLM-Kurs, Kapitel 1 (Deutsch)](https://huggingface.co/learn/llm-course/de/chapter1/1), englische Fassung: [chapter1/1](https://huggingface.co/learn/llm-course/chapter1/1). 35–50 Min., inklusive Quiz.
2. [LangChain: Chat with Your Data](https://www.deeplearning.ai/courses/langchain-chat-with-your-data) — kostenlos, Anmeldung beim Anbieter nötig. 1 Std. 18 Min.

Fertig, wenn Kapitel 1 inklusive Quiz durch ist, mindestens die genannten LangChain-Lektionen erledigt sind, in eigenen Worten notiert ist, was RAG ist und wo ein Modell ohne Suche typischerweise scheitert, und die Unteraufgabe in Jira erledigt ist.

## Tag 5 · Freitag, 11. Dezember · [KAN-17](https://maxileukam.atlassian.net/browse/KAN-17)

Heute verdichtet ihr, was der LangChain-Kurs schon angerissen hat. Zuerst den Rest von Tag 4 nachholen, falls der LangChain-Kurs noch nicht fertig war, bevor neue Quellen beginnen.

Pflichtquellen:

1. [Getting Started With Embeddings](https://huggingface.co/blog/getting-started-with-embeddings) — praktischer Einstieg von Hugging Face. 20–30 Min.
2. [Embedding Models: from Architecture to Implementation](https://www.deeplearning.ai/courses/embedding-models-from-architecture-to-implementation) — kostenloser Short Course (laut Kursseite: Beginner, 1 Stunde, Unterricht von Ofer Mendelevitch, aktualisiert am 17. Juli 2026).

Optional, nur wenn nach dem Pflichtprogramm noch Zeit bleibt: der Kurs „Vector Databases: from Embeddings to Applications“ (Intermediate, 1 Stunde 5 Minuten, Sebastian Witalec, aktualisiert am 12. Oktober 2026). Den deutlich längeren DeepLearning.AI-Kurs „Retrieval Augmented Generation (RAG)“ mit 26 Stunden 3 Minuten lasst ihr in dieser Woche weg; er eignet sich als Vertiefung nach Stufe 1, nicht als Tagespensum.

Fertig, wenn der offene Rest von Tag 4 erledigt ist, der Hugging-Face-Beitrag gelesen und der Short Course durchgearbeitet ist, in eigenen Worten notiert ist, was ein Embedding ist und wie Vektorsuche Ähnlichkeit nutzt, optionale Kurse bewusst weggelassen oder als spätere Vertiefung markiert sind und die Unteraufgabe in Jira erledigt ist.

## Tag 6 · Samstag, 12. Dezember · [KAN-18](https://maxileukam.atlassian.net/browse/KAN-18)

In der ersten Stunde lest ihr, warum die Art des Zerlegens die späteren Antworten stark beeinflusst: zu große Stücke verwässern die Suche, zu kleine reißen den Zusammenhang. Plant dafür etwa 40 Minuten. Die restliche Zeit beginnt die Mini-Übung, die ihr an Tag 7 beendet. Den Aufgabentext findet ihr in eurem Ordner unter `projekt/uebungen/` und in eurem Jira-Vorgang.

Pflichtquellen (etwa 40 Minuten):

1. [Chunk documents for retrieval](https://docs.langchain.com/oss/python/langchain/chunking) — aktuelle LangChain-Dokumentation zu Größe und Überlappung. 20–30 Min.
2. [Chunking Strategies for LLM Applications](https://www.pinecone.io/learn/chunking-strategies/) — freier Überblick von Pinecone, Angaben später am eigenen Beispiel prüfen. 15–25 Min.

Fertig, wenn beide Quellen gelesen sind, in eigenen Worten notiert ist, warum die Stückgröße die Antwortqualität verändert, der Übungsordner mit eigenen oder freien PDFs angelegt ist, das Gerüst des MCP-Servers begonnen ist und die Unteraufgabe in Jira erledigt ist.

## Tag 7 · Sonntag, 13. Dezember · [KAN-19](https://maxileukam.atlassian.net/browse/KAN-19)

Die Mini-Übung von Tag 6 fertigstellen, gegenseitig kurz testen und danach die Zehn-Minuten-Erklärung vorbereiten. Ziel ist nicht Schönheit, sondern dass ein anderer aus dem Team euren Server starten, den Ordner sehen und eine Datei lesen kann. Testet ausschließlich mit dem MCP Inspector.

Zuteilung der Teach-back-Themen:

- **Jonas** ([KAN-55](https://maxileukam.atlassian.net/browse/KAN-55)): MCP-Server in der Praxis – Unterschied von Tools und Resources, was der Wetter-Server und was der Dateisystem-Server jeweils zeigen, und wie der Inspector beim Testen hilft.
- **Julian Claßen** ([KAN-56](https://maxileukam.atlassian.net/browse/KAN-56)): Von der Datei zur Suche – Chunking, Embeddings und Vektorsuche, und warum die Stückgröße die Antwortqualität verändert.
- **Julian Mitterer** ([KAN-57](https://maxileukam.atlassian.net/browse/KAN-57)): Sicherheit schon im Kleinen – warum ein Server nur einen festgelegten Ordner sehen darf, warum ungezielte Ausgaben den Protokollkanal stören können, und warum echte Firmendaten in dieser Übung nichts zu suchen haben.
- **Maxi** ([KAN-58](https://maxileukam.atlassian.net/browse/KAN-58)): RAG im Zusammenhang – der Weg von der Nutzerfrage über Suche und gefundene Stellen bis zur Antwort, und wo ein Modell ohne diese Suche typischerweise scheitert.

Maxi vereinbart Uhrzeit und Ort (oder einen Videocall) mit allen vier, siehe [KAN-59](https://maxileukam.atlassian.net/browse/KAN-59). Wer es erklären kann, hat es verstanden. Ohne Folienzwang, in eigenen Worten, zehn Minuten.

Fertig, wenn der eigene Server mit dem Inspector getestet ist, ein anderes Teammitglied ihn starten, den Ordner sehen und eine Datei lesen konnte, die Zehn-Minuten-Erklärung vorbereitet ist und die Unteraufgabe in Jira erledigt ist.
