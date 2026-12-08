# Cookie-Banner — Textvorlagen (deutsch)

Vorlagen für den Client-Liefergegenstand. Nur Kategorien und Dienste einsetzen, die die Evidenz (Scan „nach Akzeptieren") tatsächlich zeigt. Jeden `[Platzhalter]` füllen; unersetzt gebliebene Platzhalter am Ende der Nachricht auflisten, nie in einer ausgelieferten Datei belassen. Wenn die Website keine einwilligungsbedürftigen Dienste einsetzt: **kein Banner** — ein Banner ohne Zweck ist Rauschen.

Rechtsgrundlagen der Gestaltung: § 25 Abs. 1 und Abs. 2 Nr. 2 TDDDG, Art. 4 Nr. 11 DSGVO (Einwilligung), Art. 7 DSGVO (Nachweis, Freiwilligkeit, Widerruf). Gestaltungsregeln: „Ablehnen" auf der ersten Ebene, gleich prominent und mit gleicher Klickzahl wie „Akzeptieren"; keine Vorauswahl; keine Dark Patterns; Widerruf so einfach wie die Erteilung (Art. 7 Abs. 3 DSGVO).

---

## Ebene 1 — Banner

**Titel:** Datenschutz-Einstellungen

**Text (Standard, mit Drittlandübermittlung):**

> Wir verwenden Cookies und ähnliche Technologien, um Informationen auf Ihrem Endgerät zu speichern bzw. auszulesen. Einige sind für den Betrieb dieser Website technisch notwendig. Andere helfen uns, die Nutzung der Website zu verstehen ([Statistik]) [, Werbung zu steuern ([Marketing])] [oder Inhalte Dritter wie [Videos / Karten] einzubinden ([Externe Medien])]. Dabei können Daten an [Anbieter, z. B. Google Ireland Ltd.] übertragen werden [, auch in die USA, wo kein dem EU-Recht gleichwertiges Datenschutzniveau garantiert ist]. Ihre Einwilligung können Sie jederzeit mit Wirkung für die Zukunft über „Cookie-Einstellungen" im Fußbereich widerrufen. Weitere Informationen finden Sie in unserer Datenschutzerklärung (`DATENSCHUTZ_URL`) und unserem Impressum (`Impressum_URL`).

**Text (kurz, ohne Drittland — z. B. nur EU-Reichweitenmessung):**

> Neben technisch notwendigen Technologien setzen wir eine Reichweitenmessung ([Anbieter], Server in der EU) ein, um unsere Website zu verbessern. Dies geschieht nur mit Ihrer Einwilligung, die Sie jederzeit über „Cookie-Einstellungen" im Fußbereich widerrufen können. Details: Datenschutzerklärung (`DATENSCHUTZ_URL`) · Impressum (`Impressum_URL`).

**Buttons (drei, gleichwertig gestaltet, gleiche Größe und Farbintensität):**

| Aktion | Beschriftung | Verhalten |
|---|---|---|
| Alle akzeptieren | **Alle akzeptieren** | Alle Kategorien zulassen, Banner schließen, Dienste laden |
| Alle ablehnen | **Nur notwendige** | Nur technisch notwendige Technologien; keine weiteren Dienste laden |
| Einstellungen | **Einstellungen** | Ebene 2 öffnen |

Nicht verwenden: „OK", „Verstanden", „Weiter" (keine informierte Einwilligung); „Ablehnen" als bloßer Textlink; ein Schließen-X, das als Einwilligung gewertet wird (X = „Nur notwendige" oder gar kein X).

---

## Ebene 2 — Einstellungen

**Titel:** Cookie-Einstellungen

**Einleitung:**

> Hier können Sie festlegen, welche Kategorien Sie zulassen. Technisch notwendige Technologien können nicht abgewählt werden, da die Website ohne sie nicht funktioniert. Ihre Auswahl speichern wir für [12 Monate] auf Ihrem Gerät. Details zu jedem Dienst finden Sie in der Datenschutzerklärung (`DATENSCHUTZ_URL`).

**Buttons:** **Auswahl speichern** · **Alle akzeptieren** · **Nur notwendige** (wieder gleichwertig).

### Kategorie „Notwendig" (immer aktiv)

> Erforderlich für Grundfunktionen wie Seitennavigation, Sicherheit, [Login, Warenkorb] und das Speichern Ihrer Cookie-Auswahl. Rechtsgrundlage: § 25 Abs. 2 Nr. 2 TDDDG, Art. 6 Abs. 1 lit. f DSGVO.

| Name | Anbieter | Zweck | Laufzeit |
|---|---|---|---|
| `[consent]` | [Domain] (wir) | Speichert Ihre Auswahl | [12 Monate] |
| `[session]` | [Domain] (wir) | Sitzung / [Login] | Sitzung |
| `[csrf]` | [Domain] (wir) | Schutz von Formularen | Sitzung |

### Kategorie „Statistik"

> Hilft uns zu verstehen, wie Besucher die Website nutzen (aufgerufene Seiten, Verweildauer, Herkunft), um Inhalte und Bedienung zu verbessern. Dabei werden [pseudonymisierte / mit gekürzter IP] Nutzungsdaten erhoben [und an [Anbieter, Land] übertragen]. Rechtsgrundlage: Art. 6 Abs. 1 lit. a DSGVO, § 25 Abs. 1 TDDDG.

| Name | Anbieter | Zweck | Laufzeit |
|---|---|---|---|
| `[_ga, _ga_XXXX]` | [Anbieter, Land (ggf. Übermittlung in die USA)] | Besucher unterscheiden, Sitzungen zählen | [2 Jahre] |
| `[_hjSession…]` | [Anbieter, Land] | Nutzungsanalyse | [30 Minuten – 1 Jahr] |

### Kategorie „Marketing"

> Ermöglicht es, Ihnen auf anderen Websites relevante Werbung zu zeigen und den Erfolg unserer Kampagnen zu messen. Dazu werden Ihre Interaktionen [anbieterübergreifend] verknüpft [und an [Anbieter, Land] übertragen]. Rechtsgrundlage: Art. 6 Abs. 1 lit. a DSGVO, § 25 Abs. 1 TDDDG.

| Name | Anbieter | Zweck | Laufzeit |
|---|---|---|---|
| `[_fbp]` | [Anbieter, Land] | Werbeerfolgsmessung, Zielgruppen | [3 Monate] |
| `[_gcl_au]` | [Anbieter, Land] | Conversion-Messung | [3 Monate] |

### Kategorie „Externe Medien"

> Inhalte von [Videoplattformen / Kartendiensten / Buchungstools] werden standardmäßig blockiert. Erst wenn Sie diese Kategorie zulassen [oder ein einzelnes Element per Klick laden], werden Daten (u. a. Ihre IP-Adresse) an [Anbieter, Land] übertragen [, auch in die USA]. Rechtsgrundlage: Art. 6 Abs. 1 lit. a DSGVO, § 25 Abs. 1 TDDDG.

| Dienst | Anbieter | Übertragene Daten | Hinweis |
|---|---|---|---|
| [YouTube] | [Anbieter, Land] | IP-Adresse, Geräteinfos | Eingebunden über youtube-nocookie.com, erst nach Klick |
| [Google Maps] | [Anbieter, Land] | IP-Adresse, Standortdaten bei Nutzung | Alternative: statisches Kartenbild + Link |
| [Terminbuchung] | [Anbieter, Land] | IP-Adresse, Terminangaben | Erst nach Klick |

---

## Zwei-Klick-Platzhalter (je eingebettetes Element)

Text auf dem Platzhalter anstelle des Iframes:

> **[Video / Karte / Terminbuchung] von [Anbieter]**
> Beim Laden werden Daten (u. a. Ihre IP-Adresse) an [Anbieter, Land] übertragen. Datenschutzinformationen des Anbieters (`LINK_URL`).
> [Button: **Einmal laden**] [Checkbox: Externe Medien von [Anbieter] immer laden]

Der Klick erteilt die Einwilligung nur für dieses Element (Art. 6 Abs. 1 lit. a DSGVO); die Checkbox setzt zusätzlich die Kategorie „Externe Medien" im gespeicherten Zustand.

---

## Einwilligungs-Textbausteine

**Hinweis am Formular mit Einwilligung (z. B. Newsletter):**

> Ich möchte per E-Mail über [Themen] informiert werden. Die Einwilligung kann ich jederzeit über den Abmelde-Link in jeder E-Mail oder an [E-Mail-Adresse] widerrufen. Es gelten die Datenschutzerklärung (`DATENSCHUTZ_URL`).

**Hinweis für besondere Kategorien (Art. 9 DSGVO, z. B. Gesundheitsangaben):**

> Soweit Sie Angaben zu Ihrer Gesundheit machen, erfolgt die Verarbeitung ausschließlich auf Grundlage Ihrer ausdrücklichen Einwilligung (Art. 9 Abs. 2 lit. a DSGVO). Sie können diese jederzeit mit Wirkung für die Zukunft widerrufen. Bitte machen Sie solche Angaben nur, soweit sie für Ihr Anliegen erforderlich sind.

**Protokollierung der Einwilligung (Nachweis Art. 7 Abs. 1 DSGVO) — intern, nicht im Banner:**

> Gespeichert werden: Zeitpunkt, Banner-Version, erteilte Zwecke, Nutzerkennung. Speicherdauer: [Frist]. Ort: [System].

---

## Footer-Link und Widerruf (Art. 7 Abs. 3 DSGVO)

- Auf jeder Seite im Fußbereich, neben Impressum und Datenschutz: **Cookie-Einstellungen** → öffnet Ebene 2 mit dem aktuellen Stand. Kein Login, keine Rückfrage.
- Widerrufshinweis in der Datenschutzerklärung und in Ebene 2:

> Sie können Ihre Einwilligung jederzeit mit Wirkung für die Zukunft widerrufen — so einfach wie sie erteilt wurde. Klicken Sie dazu auf „Cookie-Einstellungen" im Fußbereich und deaktivieren Sie die jeweiligen Kategorien.

- Nach dem Speichern einer Widerrufsentscheidung, wenn bereits geladene Dienste erst beim nächsten Seitenaufruf enden:

> Ihre Einstellungen wurden gespeichert. Damit bereits geladene Dienste vollständig beendet werden, wird die Seite neu geladen.

---

## Prüfliste vor dem Einbau

- [ ] Nur Kategorien enthalten, die die Website tatsächlich nutzt; jede Kategorie nennt Anbieter, Zweck, Laufzeit und ggf. Drittland.
- [ ] „Nur notwendige" auf Ebene 1, gleich prominent, gleiche Klickanzahl wie „Alle akzeptieren".
- [ ] Keine Vorauswahl optionaler Kategorien; kein „Weiter"/„OK"/X als Einwilligung.
- [ ] Datenschutzerklärung und Impressum aus dem Banner erreichbar, ohne Einwilligung lesbar.
- [ ] Widerruf jederzeit über den Footer-Link, ohne Anmeldung (Art. 7 Abs. 3 DSGVO).
- [ ] Banner nennt den Zugriff auf das Endgerät und, wo zutreffend, die Übermittlung in Drittländer.
- [ ] Keine Dark Patterns (Farbkontrast, Countdown, Nag-Loop); „Ablehnen" nicht abwertend benannt.
- [ ] Keine Cookie-Wall für wesentliche Inhalte (Art. 7 Abs. 4 DSGVO).
- [ ] Kein Link auf die eingestellte EU-OS-Plattform (seit 20.07.2025 abgeschaltet — ein Link ist irreführend, § 5 UWG).
- [ ] Mehrsprachige Website: vollständige Fassung des Banners in jeder angebotenen Sprache (Art. 12(1) DSGVO).