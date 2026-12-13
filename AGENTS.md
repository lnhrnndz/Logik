# Arbeitsregeln

## Mock Exams verfassen und überarbeiten

- Vor Änderungen an Prüfungsinhalten `README.md` und `docs/exam-blueprint.md`
  lesen, insbesondere «Kursnahe Aufgabenformulierungen» und die Kurskonventionen.
- Die Formulierungen an passenden Originalaufgaben aus den lokalen
  Kursunterlagen prüfen: sachlicher Sie-Stil, kursübliche Begriffe und
  vergleichbarer Umfang des Arbeitsauftrags.
- Lösungen müssen nicht nur semantisch richtig sein, sondern auch hinsichtlich
  Verfahren, Notation, Zwischenschritten und Regelangaben den offiziellen
  Musterlösungen, Korrekturvorgaben und Vorlesungs-/Übungsfolien entsprechen.
  Studentenabgaben sind dafür keine Vorlage. Vor Freigabe jede Lösung gegen
  eine passende offizielle Quelle prüfen und den Quellenanker festhalten;
  bei ungeklärten Abweichungen keine Prüfungszulässigkeit behaupten.
- Im Baumkalkül ausschliesslich die Kursregeln direkt anwenden: α/β gemäss
  Vorlesung 08, Folie 7, AB/EB gemäss Vorlesung 10, Folie 4. Keine freien
  Äquivalenzumformungen als Ersatz für Regelschritte; insbesondere ¬∃ direkt
  mit AB und ¬∀ direkt mit EB behandeln, Doppelnegation mit α. Beweisbeginn
  und Zeilenherkunft an offiziellen Musterlösungen ausrichten (z. B. Lösung 11,
  A14–15: negierte Schlussformel, NdF). Alternative Verfahren nicht allein
  wegen eines richtigen Ergebnisses als gleichwertige Musterlösung anbieten.
- Nach dem Erstellen oder Überarbeiten eines Mock Exams eine separate
  Subagent-Prüfung erwägen: Aufgabenstil und Lösungswege anhand der originalen
  Kursunterlagen gegenprüfen lassen. Dies ist optional; die vorgeschriebene
  Quellenprüfung bleibt auch ohne Subagent erforderlich. Bei einer solchen
  Prüfung festgestellte Probleme vor Freigabe klären und nötigenfalls beheben.
- Persönliche Lernbefunde dürfen die Auswahl und Schwierigkeit steuern, aber
  keine individuellen Fehlerwarnungen, Verbote oder zusätzlichen Lösungshinweise
  im Prüfungstext erzeugen. Feedback gehört in Lösungen oder Nachbesprechungen.
- Fachlich verlangte Leistungen (z. B. Baumkalkül samt Zeilenherkunft und
  Regelangaben) beibehalten. Keine richtige Startmenge, EB-Frische oder
  Ungültigkeit vorwegnehmen, wenn dies selbst zu erkennen ist.
- Aufgabeninhalt, Antwortoptionen und Schlüssel bei reinen Sprachänderungen
  unverändert lassen. Kursblatt-Transkriptionen nicht stilistisch umschreiben.
- Vorhandene Tests wiederverwenden und die Testsuite klein halten. Neue Tests
  nur ergänzen, wenn sie ausdrücklich verlangt werden oder eine konkrete,
  bisher ungeprüfte Regression abfangen. Für Mock Exams die gemeinsame Datei
  `tests/test_mock_content.py` nutzen. Wortlaut, genaue Quellenangaben und
  Beweisformat bei der Quellenprüfung kontrollieren.
- Prüfen: `python3 -m unittest discover -s tests -v`,
  `node --test tests/grading.test.cjs`, `python3 scripts/build.py`.
  `site/` wird generiert und bleibt ignoriert; keine PDFs oder privaten
  Lernbefunde committen.
