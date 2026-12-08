# AGB Klauselcheck — Red-Flag Clauses and Model Wording (B2B SaaS)

Catalogue of the clauses that fail AGB-Kontrolle most often in B2B SaaS terms. Each entry: the red-flag wording, the risk rating (unwirksam / abmahnrisiko / negotiation), the norm anchor, and a German model replacement skeleton with `[Platzhalter]`. The skeletons are starting points, not finished clauses — adapt them to the deal and label any deviation as *drafting advice*.

Rating logic: **unwirksam** = AGB-rechtlich unwirksam per §§ 305 ff. BGB (statutory law applies, § 306 BGB); **abmahnrisiko** = wettbewerbsrechtliches Abmahnrisiko (UWG) or misleading to customers; **negotiation** = enforceable but off-market.

---

## 1. Haftungsausschluss für leichte Fahrlässigkeit (blanket)

- **Red flag:** „Die Haftung ist für leichte Fahrlässigkeit vollständig ausgeschlossen."
- **Risk:** unwirksam (where it guts the contract's core purpose) — in pure financial-loss B2B cases a limited exclusion can hold, but never for Kardinalpflichten, never for intent.
- **Norm:** § 276 Abs. 3 BGB (Vorsatz nicht erlassbar), § 307 BGB, § 309 Nr. 7 BGB i. V. m. § 310 Abs. 1 Satz 2 BGB (life, body, health; grobe Fahrlässigkeit).
- **Model replacement:**
  „Die Haftung ist bei Vorsatz und grober Fahrlässigkeit sowie für Schäden aus der Verletzung des Lebens, des Körpers oder der Gesundheit unbeschränkt. Im Übrigen ist die Haftung auf den vertragstypisch vorhersehbaren Schaden begrenzt und auf einen Betrag von [BETRAG, z. B. die in den letzten 12 Monaten gezahlte Vergütung] je Vertragsjahr beschränkt."

## 2. Haftungsausschluss für Vorsatz / grobe Fahrlässigkeit

- **Red flag:** „Die Haftung wird ausgeschlossen, soweit gesetzlich zulässig."
- **Risk:** unwirksam as to intent (§ 276 Abs. 3 BGB) and, in Verbraucherverträgen, as to grobe Fahrlässigkeit and injury to life, body, or health (§ 309 Nr. 7 BGB).
- **Norm:** § 276 Abs. 3 BGB, § 309 Nr. 7 BGB, § 310 Abs. 1 Satz 2 BGB.
- **Model replacement:** same structure as entry 1 — one unlimited-liability sentence for intent, gross negligence, and protected legal interests; a cap for everything else. Never write "soweit gesetzlich zulässig" as the only control.

## 3. As-is-Klauseln („wie besehen", „keine Gewähr")

- **Red flag:** „Die Software wird wie besehen bereitgestellt; jegliche Gewährleistung wird ausgeschlossen."
- **Risk:** unwirksam against Verbraucher (§ 309 Nr. 8 BGB, §§ 327 ff. BGB); against Unternehmer it survives only if it does not contradict the Leistungsbeschreibung or the essential contract purpose (§ 307 Abs. 2 Nr. 2 BGB).
- **Norm:** § 307 Abs. 2 Nr. 2 BGB, § 309 Nr. 8 BGB, § 327 BGB (digitale Produkte).
- **Model replacement:**
  „Die Leistung entspricht der Leistungsbeschreibung in [ANHANG/VERWEIS]. Für Mängel gelten die gesetzlichen Rechte mit folgender Maßgabe: [NACHERFÜLLUNGSRISTEN / MODIFIZIERUNG, z. B. Nacherfüllung durch Nachbesserung innerhalb angemessener Frist]. Ein Ausschluss der Gewährleistung gilt nicht für zugesicherte Eigenschaften."

## 4. Unilaterale Änderungsvorbehalte (AGB und Leistung)

- **Red flag:** „[ANBIETER] kann diese Bedingungen jederzeit ändern; die fortgesetzte Nutzung gilt als Zustimmung."
- **Risk:** unwirksam — no triftiger Grund, no notice, no exit right, plus a Zustimmungsfiktion (§ 308 Nr. 5 BGB).
- **Norm:** § 307 BGB, § 308 Nr. 4 BGB (Änderungsvorbehalt), § 308 Nr. 5 BGB (Zustimmungsfiktion).
- **Model replacement:**
  „[ANBIETER] kann diese Bedingungen mit Wirkung für die Zukunft ändern, wenn dafür ein triftiger Grund vorliegt (insbesondere geänderte Rechtslage, technische Anforderungen, neue Sicherheitsstandards). Änderungen werden dem Kunden [FRIST] vor Inkrafttreten in Textform angekündigt. Widerspricht der Kunden der Änderung innerhalb dieser Frist nicht, gilt sie als angenommen; der Hinweis auf diese Folge ist Bestandteil der Ankündigung. Die Änderung wird dem Kunden nicht zugemutet, wenn das vertragliche Leistungsgleichgewicht nachhaltig gestört würde. Bei Ablehnung kann der Vertrag außerordentlich zum Inkrafttreten der Änderung gekündigt werden."

## 5. Automatische Verlängerung (Laufzeitverlängerung)

- **Red flag:** „Der Vertrag verlängert sich automatisch um [12 MONATE], wenn nicht bis [3 MONATE] vor Vertragsende gekündigt wird."
- **Risk:** abmahnrisiko, in Verbraucherverträgen unwirksam — a tacit renewal with an unreasonably early objection deadline sits on the Art. 3 Directive 93/13/EEC blacklist (via § 310 Abs. 1 Satz 2 BGB) and violates § 309 Nr. 9 BGB transparency expectations.
- **Norm:** § 307 BGB, § 309 Nr. 9 BGB, § 310 Abs. 1 Satz 2 BGB.
- **Model replacement:**
  „Der Vertrag verlängert sich um jeweils [DAUER], wenn nicht eine Partei mit einer Frist von [ANGEMESSENE FRIST, z. B. 1 Monat] zum Ende der Laufzeit kündigt. [ANBIETER] erinnert den Kunden rechtzeitig vor Ablauf der Kündigungsfrist in Textform an die Verlängerung."

## 6. Preiserhöhungsklauseln

- **Red flag:** „[ANBIETER] kann die Preise jederzeit anpassen."
- **Risk:** unwirksam (no objective yardstick, no symmetry, no exit).
- **Norm:** § 307 Abs. 1 Satz 1 BGB, § 307 Abs. 2 Nr. 1 BGB; PAngV Preisangaben where Verbraucher are addressed.
- **Model replacement:**
  „[ANBIETER] kann die Vergütung anpassen, wenn sich [OBJEKTIVER FAKTOR, z. B. Personalkostenindex, Energiekosten, Lizenzkosten Dritter] seit Vertragsschluss um mehr als [SCHWELLE] geändert hat. Die Anpassung wirkt sich symmetrisch nach oben und unten aus und wird [FRIST] vorher angekündigt. Übersteigt die Erhöhung [PROZENT] innerhalb von 12 Monaten, kann der Kunde den Vertrag außerordentlich zum Wirksamwerden der Anpassung kündigen."

## 7. Kündigungsfristen und Sonderkündigungsrecht

- **Red flag:** „[ANBIETER] kann den Vertrag jederzeit ohne Frist kündigen; der Kunde nur mit einer Frist von 6 Monaten."
- **Risk:** unwirksam as one-sided favour (§ 307 BGB, § 308 Nr. 3 BGB interface); in Verbraucherdauerschuldverhältnissen additionally § 309 Nr. 9 BGB.
- **Norm:** § 307 BGB, § 308 Nr. 3 BGB, § 309 Nr. 9 BGB.
- **Model replacement:**
  „Beide Parteien können den Vertrag zum [LAUFZEITENDE] mit einer Frist von [FRIST] in Textform kündigen. Das Recht zur außerordentlichen Kündigung aus wichtigem Grund bleibt unberührt. Nach Beendigung stellt [ANBIETER] dem Kunden die Kundendaten in [FORMAT] für [ZEITRAUM] zum Download bereit."

## 8. Vertragsstrafen

- **Red flag:** „Bei jeder Verletzung dieses Vertrags ist eine Vertragsstrafe in Höhe von [HOHER BETRAG] fällig."
- **Risk:** unwirksam if not tied to a determinable obligation or if the amount is out of proportion (AGB review via § 307 BGB; individually agreed penalties can be reduced under § 343 BGB).
- **Norm:** § 307 BGB, § 309 Nr. 6 BGB interface (Vertragsstrafe), § 343 BGB.
- **Model replacement:**
  „Für jeden Fall der schuldhaften Verletzung der Vertraulichkeitspflicht nach [ZIFFER] oder der Verpflichtung nach [ZIFFER] schuldet die verletzende Partei eine Vertragsstrafe in Höhe von [ANGEMESSENER BETRAG] im Einzelfall und insgesamt höchstens [DECKEL]. Der Nachweis eines höheren Schadens und die Geltendmachung einer Minderung bleiben unberührt. Bei AGB-Verwendung: Höhe und Anknüpfungspunkt müssen verhältnismäßig sein."

## 9. Abtretungsverbote

- **Red flag:** „Eine Abtretung von Ansprüchen aus diesem Vertrag bedarf der vorherigen schriftlichen Zustimmung von [ANBIETER]."
- **Risk:** negotiation — between Unternehmer often tolerable, but a blanket ban is limited by § 354a HGB for Geldforderungen against merchants, and one-sided bans in AGB attract § 307 BGB scrutiny.
- **Norm:** § 354a HGB, § 307 BGB.
- **Model replacement:**
  „Die Abtretung von Ansprüchen aus diesem Vertrag bedarf der Zustimmung der anderen Partei, es sei denn, es handelt sich um die Abtretung einer Geldforderung an einen verbundenen Konzern oder an eine Bank zur Sicherung; § 354a HGB bleibt unberührt. Die Zustimmung darf nur aus sachlichen Gründen versagt werden."

## 10. Salvatorische Klauseln

- **Red flag:** „Sollte eine Bestimmung unwirksam sein, tritt an ihre Stelle diejenige wirksame Bestimmung, die dem wirtschaftlichen Zweck am nächsten kommt."
- **Risk:** unwirksam as written — the promise of geltungserhaltende Reduktion conflicts with § 306 BGB (ineffective terms are simply not incorporated).
- **Norm:** § 306 BGB, § 307 BGB.
- **Model replacement:**
  „Sollte eine Bestimmung dieses Vertrags unwirksam oder undurchführbar sein oder werden, so wird die Wirksamkeit der übrigen Bestimmungen hiervon nicht berührt. An die Stelle der unwirksamen Bestimmung gilt das Gesetz. Entsprechendes gilt für Regelungslücken."

## 11. Zustimmungsfiktionen und Stillschweigen

- **Red flag:** „Das Schweigen des Kunden gilt als Zustimmung."
- **Risk:** unwirksam — classic § 308 Nr. 5 BGB case; also fails as a change mechanism under entry 4.
- **Norm:** § 308 Nr. 5 BGB, § 307 BGB.
- **Model replacement:** never model silence as consent. Require an active declaration (Textform) or design the change process as in entry 4 with an explicit, informed objection window that names the consequence in the announcement.

---

## Usage notes

- Quote the red-flag text from the user's actual document when filing a finding; the examples above are generic patterns.
- Combine entries: a single clause often trips two norms (e.g. a change clause with deemed consent = entry 4 + entry 11) — cite both.
- For mixed B2B/B2C documents, apply the B2C result (unwirksam) to the whole document and say so.
- Anything that turns on the individual deal (cap amount, penalty amount, minimum term) is *drafting advice* or a negotiation point, not a legal requirement — label it.