# Prüfungsprofil: Aufgabenfamilien und Grundlage für Mock Exams

Stand: 12.12.2026. Kurs: Einführung in die formale Logik I, UZH, HS 2026.

## Zweck und Aussagegrenzen

Dieses Dokument bestimmt, **welche kursnahen Aufgaben wir üben**. Das private
`course-materials/learning-profile.md` bestimmt ergänzend, wo mehr Übung oder
individuelle Überprüfung nötig ist. Es geht nicht um ein allgemeines Logikquiz.

Drei Arten von Evidenz bleiben getrennt:

1. **Explizite Lehrangaben:** Prüfungsorganisation und ausdrücklich als
   Prüfungsstoff bezeichnete Inhalte.
2. **Beobachtete Aufgabenmuster:** wiederkehrende Aufgaben der Übungsblätter,
   insbesondere des abschliessenden Blatts 11.
3. **Persönliche Prognose:** beispielsweise die Erwartung, dass Formelarten
   angekreuzt werden müssen. Diese Prognose wird durch die Blätter gestützt,
   ist aber keine Zusage der Lehrperson.

**Stark**, **mittel** und **nachrangig** bezeichnen begründete Übungsrelevanz,
nicht Auftretenswahrscheinlichkeiten oder vorausgesagte Punkteanteile.
Blatt 11 ist ein abschliessendes Übungsblatt, **keine nachgewiesene Altklausur**.
Sein 100-Punkte-Aufbau beweist nicht die Aufgabenverteilung der Prüfung.

## 1. Bestätigte Prüfungsangaben

Quelle: `course-materials/lectures/lecture-11.pdf`, PDF-/Folienseiten 3–4;
Text und Seitenbilder geprüft.

- Schriftliche Prüfung am 14.12.2026, 12.15–13.45 Uhr: **90 Minuten**.
- **Keine Hilfsmittel**; keine Unterlagen, elektronischen Geräte oder eigenes
  Notizpapier. Notizpapier wird mit den Prüfungsbögen ausgegeben.
- Ankreuzaufgaben sind als **single-Choice (sc), multiple-choice (mc) oder
  Kprim** gekennzeichnet. Nicht jede Auswahlaufgabe ist also Kprim.
- Maximale Punkte stehen an der jeweiligen Aufgabe.
- **Kprim:** volle Punkte ohne Fehler, halbe Punkte bei einem Fehler,
  null Punkte bei mehr als einem Fehler.
- Undeutliche oder uneindeutige Markierungen gelten als Fehler.
- Bestanden/nicht bestanden; **mindestens 60 von 100 Punkten** zum Bestehen.

Nicht geklärt sind die genaue MC-Bewertung, die Teilpunkte für schriftliche
Lösungen und die tatsächliche Themengewichtung. Die Behandlung ausgelassener
Antworten im Browser ist eine Übungsregel, keine hier belegte Prüfungsregel.
Ein automatisch bewerteter Teil einer Website ist keine 100-Punkte-Klausurnote.

Zusätzlicher expliziter Stoffhinweis: `exercises/exercise-08.pdf`, S. 1,
Aufgabe 5, erklärt das Begleitblatt zum Baumkalkül und das Begleitblatt zum
Zusammenhang atomarer und boolescher Bewertungen zu Prüfungsstoff.
Im Folgenden sind verkürzte PDF-Pfade relativ zu `course-materials/` angegeben.

## 2. Aufgabenfamilien und Quellen

Die Kennungen werden in Fragen und Ergebnisexporten als `task_families` und
`topics` verwendet; mehrere Kennungen sind bei gemischten Aufgaben möglich. Aufgabenformat und Thema
sind getrennt: Kprim ist ein Format, keine eigene logische Fähigkeit.

### F01-consequence — Folgerung, Gültigkeit, Konsistenz und Äquivalenz

- **Relevanz: stark.** Quellen: `exercises/exercise-02.pdf`, S. 1–2, A1–3;
  Blatt 03, S. 1–5, A2–6 und A10–14; Blatt 06, S. 1–2, A1–2;
  Blatt 09, S. 2, A5; Blatt 11, S. 1–2, A2–6.
- Formen: Aussagen beurteilen, Kprim, kurze Begründungen und eigene Beispiele.
- Prüfpunkte: Wahrheit eines Satzes versus Gültigkeit eines Schlusses;
  Umkehrung der Folgerung; Explosion; tautologische Konklusionen;
  Konsistenz von Mengen und echten Obermengen.
- Themen: `T-entailment`, `T-consistency`, `T-equivalence`.

### F02-syntax-classification — Formelhaftigkeit und Formelart

- **Relevanz: stark.** Quellen: Blatt 05, S. 1, A1; Blatt 09, S. 1, A1–4;
  Blatt 10, S. 3, A4; Blatt 11, S. 5, A12.
- Formen: PL-Ausdruck versus PL-Formel unterscheiden; freie Vorkommnisse
  markieren; offene Formeln erkennen; Formelart per Einzelauswahl bestimmen.
- Kategorien: Konjunktion, Adjunktion, Konditional, Bikonditional, deren
  negierte Formen sowie All-/Existenzaussage. Blatt 10 bietet zusätzlich
  **„keine PL-Formel“**, Blatt 11 A12 dagegen nicht.
- Fallen: Anfangszeichen mit Hauptoperator verwechseln; Quantorenskopus;
  unzulässige Zeichen; wechselnde Stelligkeit eines Prädikats; freie Variablen
  fälschlich als Syntaxfehler behandeln. Sonderfall negierter Quantoren: §3.
- Die persönliche Prognose zu dieser Aufgabenart ist damit gut gestützt,
  aber nicht als konkreter Prüfungsbestandteil angekündigt.
- Themen: `T-wellformedness`, `T-main-operator`, `T-quantifier-scope`, `T-free-bound`.

### F03-subformulas — Teilformeln und Klammerkonventionen

- **Relevanz: stark.** Quellen: Blatt 05, S. 2, A4–6; Blatt 11, S. 2,
  A4 und A7; `lectures/lecture-05.pdf`, S. 5–8; Vorlesung 09, S. 14–15.
- Formen: überflüssige Klammern entfernen, Teilformeln auswählen/zählen,
  unmittelbare Teilformeln und begriffliche Aussagen beurteilen.
- Fallen: beliebige Zeichenabschnitte statt echter Teilformeln; doppelte
  Vorkommnisse mehrfach zählen; die Gesamtformel vergessen; die besondere
  PL-Definition des Kurses durch eine fremde Lehrbuchdefinition ersetzen.
- Themen: `T-subformula`, `T-immediate-subformula`, `T-precedence`.

### F04-polish — Polnische Notation

- **Relevanz: stark.** Quellen: Blatt 06, S. 3–4, A4; Blatt 11, S. 3, A8.
- Formen: Übersetzung in beide Richtungen; Varianten mit gezielt veränderten
  Klammern und ansonsten ähnlicher Zeichenfolge.
- Fallen: falsche Bindungsstärke; Argumente oder Operatoren vertauschen;
  Präfixfolge nach Aussehen statt anhand des Formelaufbaus erzeugen.
- Themen: `T-prefix-notation`, `T-parsing`.

### F05-valuations — Boolesche Bewertungen und ihre Erweiterbarkeit

- **Relevanz: stark; Begleitblatt ausdrücklich Prüfungsstoff.** Quellen:
  Blatt 05, S. 2, A7–8 und Begleitblatt auf PDF-S. 3; Blatt 06, S. 3, A3;
  Blatt 11, S. 3, A9; Stoffhinweis in Blatt 08, S. 1, A5.
- Formen: prüfen, ob vorgegebene Werte zusammengesetzter Formeln zu einer
  booleschen Bewertung erweitert werden können; Kprim; Wahrheitstabellen.
- Fallen: jeder Formel unabhängig einen Wert geben, statt eine gemeinsame
  atomare Bewertung zu verlangen; Erfüllbarkeit mit Tautologicität verwechseln.
  In Blatt 11 A9 ist jeweils eine ganze vierzeilige Bewertung eine Antwortoption.
- Themen: `T-boolean-extension`, `T-truth-functions`.

### F06-formalization — Formalisieren und Interpretieren

- **Relevanz: stark.** Quellen: Blatt 04, S. 1, A1–2; Blatt 06, S. 4, A5;
  Blatt 08, S. 1, A4; Blatt 09, S. 2–3, A6; Blatt 10, S. 1–2, A1–2;
  Blatt 11, S. 4–5, A11 und S. 6, A15.
- Formen: natürliche Sprache in AL/PL übertragen; äquivalente Übersetzungen
  auswählen; Konstanten einer gegebenen Formel passend interpretieren.
- Fallen: „nur“ und Implikationsrichtung; Einschränkungen bei All-/Existenzsätzen;
  Quantorenreihenfolge; fehlende Symbolinterpretationen; nicht erlaubte
  Existenzannahmen; verlangten Detaillierungsgrad oder Individuenbereich übersehen.
- Themen: `T-al-translation`, `T-pl-translation`, `T-symbol-interpretation`, `T-quantifier-order`.

### F07-arguments — Schlussformen, Fehlschlüsse und Gegenbeispiele

- **Relevanz: stark.** Quellen: Blatt 07, S. 1, A1–6; Blatt 08, S. 1, A4;
  Blatt 10, S. 2, A1.4–1.5; Blatt 11, S. 4, A10 und S. 6, A13.
- Formen: Beispiele und Gegenbeispiele bilden; Wahrheitstabellen;
  sprachlich anspruchsvolle Argumente als gültig/ungültig beurteilen.
- Fallen: Umkehrung versus Kontraposition; fallacia consequentis/antecedentis;
  notwendige versus hinreichende Bedingungen; inklusive/exklusive Alternativen.
- Themen: `T-valid-patterns`, `T-fallacies`, `T-counterexample`.

### F08-tableaux — Baum-/Beth-Kalkül mit Erläuterungen

- **Relevanz: stark; Begleitblatt ausdrücklich Prüfungsstoff.** Quellen:
  Blatt 08, S. 1, A1–4 und Begleitblatt PDF-S. 2–4; Blatt 10, S. 2, A3;
  Blatt 11, S. 6, A14–15; Vorlesung 10, S. 11–14.
- Formen: Kontradiktion, logische Wahrheit oder Folgerung nachweisen;
  Formalisierung und Beweis verbinden; Zeilen und Regeln erläutern.
- Fallen: falsche Startannahmen; nicht alle Äste schliessen; α/β verwechseln;
  EB mit nicht frischer Konstante; AB nicht ausreichend wiederholen;
  fehlende Zeilenherkunft oder Regelbezeichnung.
- Themen: `T-al-tableau`, `T-pl-tableau`, `T-proof-annotation`.

### F09-metatheory — Semantische Grundlagen und Kalküleigenschaften

- **Relevanz: stark als Stoff; mittel für die Prognose eines vollständigen
  Beweisauftrags.** Quellen: Blatt 05, S. 2, A8 und Begleitblatt PDF-S. 3;
  Blatt 08, S. 1, A5 und Begleitblatt PDF-S. 2–4; Blatt 09, S. 2, A5(j).
- Formen: Bewertungsfortsetzung, Induktionsargument, Korrektheit und
  Vollständigkeit verstehen; Modellgewinnung aus offenen fertigen Ästen.
- Fallen: Korrektheit und Vollständigkeit gleichsetzen; einen noch unfertigen
  offenen Ast vorschnell als abschliessendes Gegenmodell behandeln.
- Themen: `T-soundness`, `T-completeness`, `T-induction`, `T-hintikka`.

### F10-relations-sets — Mengen und Relationseigenschaften

- **Relevanz: mittel**, mit Verbindungen zu Folgerung und abschliessendem PL-Beweis.
  Quellen: Blatt 03, S. 1–4, A1 und A7–13; Blatt 11, S. 2, A5 und S. 6, A14.
- Formen: kurze Begründungen, Eigenschaften beurteilen, relationale PL-Beweise.
- Fallen: nicht reflexiv versus irreflexiv; nicht symmetrisch versus asymmetrisch;
  nicht transitiv versus intransitiv; Eigenschaft und Negation sauber trennen.
- Themen: `T-set-relations`, `T-relation-properties`.

### F11-language-connectives — Sprachebenen, Erwähnen und Junktoren

- **Relevanz: mittel.** Quellen: Blatt 04, S. 1–2, A1–5;
  Blatt 05, S. 1, A2–3 und S. 2, A7; Blatt 11, S. 2, A6(a).
- Formen: Objekt-/Metasprache erkennen; Anführungszeichen ergänzen;
  Operatoren/Konstituenten zerlegen; Junktoren mit Wahrheitstabellen zurückführen.
- Fallen: Erwähnung versus Verwendung; nicht jeder Satzoperator ist
  wahrheitsfunktional; Folgerungsbeziehung nicht als materiales Konditional lesen.
- Sheffer-/Peirce-Zurückführungen sind engeres Vertiefungsmaterial, kein
  belegter Schwerpunkt eines ganzen Mock Exams.
- Themen: `T-use-mention`, `T-meta-object`, `T-connective-reduction`.

### F12-puzzles — Ritter und Schurken sowie begründetes Rätseln

- **Relevanz: mittel für Ritter/Schurken**, die auf Blatt 11 zurückkehren;
  **nachrangig für Zahlen-/Häuserrätsel**, die nur einleitend auftreten.
- Quellen: Blatt 01, S. 1–2, A1–6 (A6 ausdrücklich optional);
  Blatt 11, S. 1, A1.
- Formen: begründete Lösungen oder Kprim. Eine falsche Konjunktion kann
  durchaus ein wahres Konjunkt enthalten.
- Themen: `T-knights-knaves`, `T-constraint-reasoning`.

## 3. Kurskonventionen, die neue Aufgaben berücksichtigen müssen

### Syntax und Formelklassifikation

- Folgerungsbeziehungen mit `⇒` statt `⊨` schreiben, wie auf Blatt 08,
  S. 1, A3 (Originalseite visuell geprüft). `Γ ⇒ A` bezeichnet die logische
  Folgerung; `→` bleibt der Junktor innerhalb einer AL-/PL-Formel.
- Bindungsstärke in AL: **¬, ∧, ∨, →, ↔**, von stark nach schwach.
  Quelle: Vorlesung 05, S. 8, visuell geprüft.
- Quantoren binden stärker als alle Junktoren. Offene, geschlossene und reine
  Formeln sind verschiedene Kategorien; „rein“ heisst ohne Individuenkonstanten.
  Quelle: Vorlesung 09, S. 15, visuell geprüft.
- Die genannten Folien legen keine allgemeine Assoziativitätsregel für
  gleich starke Operatoren fest. In neuen Aufgaben nötige Klammern beibehalten.
- **Adjunktion** bezeichnet das inklusive Oder `∨`; Blatt 05, A7, verwendet
  **Disjunktion** für das ausschliessende Oder `><`. Nicht beliebig austauschen.
- Negierte Allaussagen werden im Kurs als **Existenzaussagen** klassifiziert,
  negierte Existenzaussagen als **Allaussagen**. Das ist keine versehentliche
  Abweichung der Schlüssel: `tutorials/tutorial-10.pdf`, S. 19, erklärt es
  ausdrücklich. Visuell geprüft; auch Lösung 11, S. 5, A12(h), bestätigt es.
  Lösung 10, S. 5, A4(f), ist ein weiterer Quellenanker.
- Neue Lösungen müssen diese Kursklassifikation von einer Frage nach dem rein
  syntaktischen äussersten Operator unterscheiden. In Quellenübertragungen
  den Originalschlüssel nicht stillschweigend „korrigieren“.

### Teilformeln

- Bei AL zählt die ganze Formel mit; gleiche Teilformeln werden nicht pro
  Vorkommnis mehrfach gezählt. Quellen: Vorlesung 05, S. 5–7;
  Lösung 05, S. 2, A6. Lösung 11, S. 2, A7, gibt **13** an (visuell geprüft).
- Die PL-Definition des Kurses benutzt bei quantifizierten Formeln
  **Einsetzungen von Individuenkonstanten**. Vorlesung 09, S. 14, nennt etwa
  `(Pa ∧ Qa)` als unmittelbare Teilformel von `∀x(Px ∧ Qx)` und `∃x(Px ∧ Qx)`.
  Das wurde visuell geprüft und ist nicht die übliche endliche Syntaxbaumzählung.
- Deshalb keine Standardbibliothek zur Teilformelzählung ungeprüft übernehmen.
  Auch „jede quantifizierte Formel hat unendlich viele Teilformeln“ wäre zu
  pauschal; wirkungslose Bindung muss berücksichtigt werden. Die Gegenüberstellung
  auf Blatt 11 A4 ist anhand von Lösung 11 **S. 1** zu prüfen.

### Beweise

Für logische Wahrheit die Negation ansetzen; für Kontradiktion die Formel;
für Folgerung die Prämissen und die negierte Konklusion. Geschlossener Ast,
geschlossener Baum und fertiger Ast sind nicht dasselbe. AB darf wiederholt
werden; EB verlangt eine auf dem Ast neue Konstante. Zeilenherkunft und
Regelbezeichnungen (`α`, `β`, `AB`, `EB`) gehören zu verlangten Erläuterungen.
Quellen: Blatt 08 mit Begleitblatt; Blatt 10 A3; Blatt 11 A14–15.

Musterlösungen müssen den **Kurskalkül Schritt für Schritt** zeigen, nicht bloss
semantisch äquivalente Formeln erzeugen. Massgeblich sind offizielle Lösungen,
Korrekturvorgaben und Folien, nicht frühere Studentenabgaben. Insbesondere:

- α/β direkt nach Vorlesung 08, Folie 7, anwenden, einschliesslich der direkten
  Bikonditionalregeln. Doppelnegation ist ein α-Schritt (`¬¬Y` ergibt `Y`),
  keine zusätzliche, frei eingeführte «Negationsregel».
- AB/EB direkt nach Vorlesung 10, Folie 4, anwenden: `¬∃x Φ` ergibt mit AB
  `¬Φ[a/x]`; `¬∀x Φ` ergibt mit EB `¬Φ[a/x]` mit neuer Konstante. Nicht zuvor
  durch Quantorennegation in eine äquivalente quantifizierte Formel umschreiben.
  Dabei bezeichnet `Φ[a/x]` die Einsetzung von `a` für die freien Vorkommnisse
  von `x` in `Φ`. Vorlesung 10, Folien 11–13, zeigt die direkte AB-Anwendung.
- Bei Folgerungsbeweisen die Startdarstellung der offiziellen Musterlösung
  verwenden: die negierte Schlussformel `¬(P → K)` mit Prämissenkonjunktion `P`
  und Konklusion `K` als `NdF` ansetzen, dann durch α entwickeln. So werden auch
  die Prämissen und die negierte Konklusion mit Zeilenherkunft ausgewiesen.
  Quellen: `official-solutions/solution-11.pdf`, S. 6–7, A14–15, visuell geprüft.
- Jede neue Zeile mit Herkunft und Kursregel erläutern, Verzweigungen und
  Widerspruchspaare ausweisen. Freie Äquivalenzumformungen sind kein Ersatz
  für diese Schritte. Eine alternative Reihenfolge regelgerechter Entwicklungen
  ist von einem Wechsel des Beweisverfahrens zu unterscheiden.

Diese Vorgaben gelten für Musterlösungen und deren Kontrolle; sie sind keine
zusätzlichen Lösungshinweise im Prüfungstext. Aus semantischer Richtigkeit allein
folgt keine Anerkennung einer alternativen Beweisführung in der Kurskorrektur.

## 4. Regeln für künftige Mock Exams

1. Für jede Frage Aufgabenfamilie, feinere Themen, Antwortformat, Quellenanker
   und geprüften Lösungsschlüssel festhalten. `task_families` und `topics`
   verwenden die stabilen Kennungen dieses Dokuments.
2. Kursnahe Aufgabenmuster variieren, statt beliebige Logikfragen zu erzeugen.
   Nicht nur Definitionen abfragen: auch produzieren, begründen und beweisen.
3. Starke Familien über die Serie wiederholt abdecken; mittlere rotieren.
   Nachrangige Rätsel dürfen zentrale Prüfungsvorbereitung nicht verdrängen.
4. Das Lernprofil verändert den Schwerpunkt, nicht die Stoffgrenzen.
   Schwächen gezielt prüfen, unklare Befunde diagnostizieren und erfolgreich
   bearbeitete Themen regelmässig ohne Hilfe erneut abrufen. Kein Thema ausmustern.
5. Eine vollständige Simulation darf 90 Minuten und 100 Punkte vorsehen;
   ihre Themenverteilung bleibt eine Entwurfsentscheidung. Kürzere Übungen
   ausdrücklich als solche kennzeichnen. Keine erfundenen offiziellen Gewichte.
6. Bestätigte Kprim-Regel verwenden; andere Bewertungsregeln und schriftliche
   Teilpunkte ausdrücklich als Entwurfsentscheidungen kennzeichnen.
7. Automatische Punkte und nicht automatisch bewertete schriftliche Aufgaben
   getrennt ausweisen. Keine Bestehensprognose aus einem Teilscore ableiten.
8. Neue Fragen, Schlüssel und vollständige Lösungswege unabhängig gegenprüfen.
   Studentenabgaben sind keine autoritativen Lösungen. Verfahren, Notation,
   Zwischenschritte und Regelangaben anhand passender offizieller Lösungen,
   Korrekturvorgaben und Folien prüfen und die Quellen vermerken. Nicht nur das
   Ergebnis kontrollieren oder ungeprüft ein alternatives Verfahren zulassen.
   Syntax, Stelligkeit, Skopus und Interpretationen prüfen; absichtlich fehlerhafte
   Ausdrücke nur zur entsprechenden Aufgabenart.
9. Formeln, Tabellen und handschriftliche Hinweise nicht blind aus PDF-Text
   kopieren. Bei Symbol- oder Layoutzweifeln Seitenbilder prüfen.
10. Öffentliche Dokumente enthalten keine persönlichen Noten, Namen oder
    Lernbefunde. PDFs und Lernprofil bleiben lokal und ausserhalb des Website-Builds.

### Kursnahe Aufgabenformulierungen

- Nicht nur Thema und Aufgabenformat, sondern auch Wortwahl, Anrede und Umfang
  des Arbeitsauftrags an den Kursunterlagen ausrichten. Vor dem Schreiben oder
  Überarbeiten eine passende Originalaufgabe prüfen; bevorzugt deren sachlichen
  Sie-Stil und etablierte Wendungen verwenden. Eigene Varianten nicht als
  Originalprüfungsaufgaben ausgeben.
- Das private Lernprofil steuert Auswahl und Schwierigkeit, nicht den Wortlaut
  persönlicher Ermahnungen. Keine auf frühere individuelle Fehler zugeschnittenen
  Warnungen oder Verbote in Aufgaben, Antwortoptionen oder Konventionen einbauen.
  Solche Rückmeldungen gehören in Lösungen, Nachbesprechungen oder das Lernprofil.
- Keine Lösungsschritte, Definitionen oder Erinnerungen ergänzen, die der Kurs
  bei dieser Aufgabenart voraussetzt. Beispielsweise nicht die EB-Frische
  vorsagen, die richtige Startmenge anmahnen oder einen offenen Ast ankündigen,
  bevor die Gültigkeit geprüft wurde. Nötige Angaben wie Individuenbereich,
  Symbolinterpretation, Stelligkeit und Antwortformat bleiben erhalten.
- Fachliche Arbeitsaufträge sind keine persönlichen Fehlerhinweise: Wenn wie
  auf Blatt 11 A14–15 ein Baumbeweis mit Zeilenherkunft und Regelangaben verlangt
  wird, bleibt diese Anforderung ausdrücklich im Aufgabentext. Statt
  «Verwenden Sie keine freien Äquivalenzumformungen anstelle von Baumregeln»
  genügt ein kursüblicher Auftrag wie «Beweisen Sie im Baumkalkül …» mit der
  verlangten Erläuterung.
- Richtzeiten, Übungsstrategie und Entwurfsbegründungen gehören nicht in einzelne
  Aufgaben. Vor Freigabe jede Aufgabe einschliesslich Optionen und Konventionen
  darauf prüfen: Könnte dieser Wortlaut unabhängig vom persönlichen Lernverlauf
  so oder ähnlich auf einem Kursblatt stehen? Lösungen separat gegenprüfen;
  die sprachliche Straffung darf Aufgabeninhalt und Lösungsschlüssel nicht ändern.

Formulierungsvorlagen: `exercises/exercise-11.pdf`, S. 1–2 (Kprim), S. 3
(polnische Notation und Bewertungen), S. 5 (Formelarten), S. 6 (Baumkalkül).
Diese Vorlagen belegen den Kursstil, nicht den Wortlaut einer künftigen Prüfung.

### Kurze Einleitungen auf Aufgabenseiten

- Die Aufgaben stehen im Vordergrund; die Einleitung ist kein Handbuch.
- Kurze Titel nach dem bestehenden Namensschema verwenden. Dauer, Aufgabenzahl
  und Hilfsmittel separat anzeigen (`duration_minutes`, automatisch gezählte
  Aufgaben, `aids`), nicht in den Titel oder Beschreibungstext packen.
- `description`: höchstens zwei kurze Sätze / 40 Wörter zu Schwerpunkt und
  unbedingt nötigen Besonderheiten. Die gesamte standardmässig sichtbare
  Einleitung bleibt unter 100 Wörtern, ohne Titel und Bedienelemente.
- Jede Regel nur einmal nennen. Gemeinsame Bewertungsregeln nicht in
  Beschreibungen wiederholen; Punktetotal und Aufgabenzahl werden berechnet.
- Den Verlust von Antworten beim Neuladen sichtbar warnen. Bewertungsdetails,
  `conventions` sowie Bedienung und Datenschutz in klar benannten, zunächst
  geschlossenen Aufklappbereichen anbieten.
- Quellen, Herkunft und Entwurfsbegründungen gehören in Dokumentation oder
  Lösungsnotizen, nicht vor die erste Aufgabe.
- Generierte Seite bei Desktop- und Mobilbreite prüfen: keine Textwand vor
  Aufgabe 1. Wortgrenzen ersetzen keine Prüfung des tatsächlichen Layouts.

Mock Exam 01 ist eine neu entworfene, inoffizielle Kurzprüfung, keine Abschrift.
Als unverbindliche Zeiteinteilung sind etwa 14 Minuten für Aufgaben 1–9 und
16 Minuten für Aufgaben 10–12 vorgesehen. Dauer und Aufgabenverteilung sind
Entwurfsentscheidungen; die 18 automatischen Punkte sind keine Simulation
von 100 Prüfungspunkten und erlauben keine Bestehensprognose.

## 5. Pflege, offene Fragen und nächste Stufe

- Neue Belege mit Datum, PDF-Seite und Aufgabe ergänzen. Prognosen nicht
  nachträglich als bestätigte Lehrangaben darstellen.
- Änderungen an Familienkennungen dokumentieren; spätere Ergebnisdateien müssen
  weiterhin eindeutig zuordenbar sein. Noch gibt es keinen Ergebnisimport.
- Nicht belegt: tatsächliche Klausuraufgaben, Themenanteile, MC-Teilpunkte und
  genaue Bewertung alternativer schriftlicher Beweisführungen.
- Die Website nennt Vorlesung 11 als Beleg der Kprim-Punkteverteilung.
  Die Unsicherheit bei MC-Regeln, Leerantworten und automatischen Teilscores
  bleibt bestehen.
- Implementiert: stabile Frage-/Prüfungskennungen, Inhaltsversionen,
  Familien-/Themenmetadaten, getrennte optionale Notizen und lokaler JSON-Export
  mit Erstabgabe und Korrekturen. Das private Lernprofil wird nur manuell nach
  Prüfung individueller Ergebnisse aktualisiert (Ablauf und Schema: README).
  Ein neuer gezielter Mock folgt erst nach Ergebnissen und ausdrücklicher Freigabe.

Prüfumfang dieser Fassung: Texte aller elf Aufgabenblätter, ausgewählte Lösungen
und Vorlesungs-/Übungsfolien; gezielte visuelle Prüfung der Prüfungsangaben sowie
kritischer Syntax-, Klassifikations- und Teilformelkonventionen. Nicht jede
Formel oder jede Lösung der gesamten Sammlung wurde visuell neu überprüft.
