# Arbeitsregeln

## Mock Exams verfassen und überarbeiten

- Vor Änderungen an Prüfungsinhalten `README.md` und `docs/exam-blueprint.md`
  lesen, insbesondere «Kursnahe Aufgabenformulierungen» und die Kurskonventionen.
- Die Formulierungen an passenden Originalaufgaben aus den lokalen
  Kursunterlagen prüfen: sachlicher Sie-Stil, kursübliche Begriffe und
  vergleichbarer Umfang des Arbeitsauftrags.
- Persönliche Lernbefunde dürfen die Auswahl und Schwierigkeit steuern, aber
  keine individuellen Fehlerwarnungen, Verbote oder zusätzlichen Lösungshinweise
  im Prüfungstext erzeugen. Feedback gehört in Lösungen oder Nachbesprechungen.
- Fachlich verlangte Leistungen (z. B. Baumkalkül samt Zeilenherkunft und
  Regelangaben) beibehalten. Keine richtige Startmenge, EB-Frische oder
  Ungültigkeit vorwegnehmen, wenn dies selbst zu erkennen ist.
- Aufgabeninhalt, Antwortoptionen und Schlüssel bei reinen Sprachänderungen
  unverändert lassen. Kursblatt-Transkriptionen nicht stilistisch umschreiben.
- Prüfen: `python3 -m unittest discover -s tests -v`,
  `node --test tests/grading.test.cjs`, `python3 scripts/build.py`.
  `site/` wird generiert und bleibt ignoriert; keine PDFs oder privaten
  Lernbefunde committen.
