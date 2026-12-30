# Handover: REWE Express (Richtweg) über Lieferando — Browser-Agent

Dokument für einen **IDE-Browser-Agenten** am PC: Lebensmittel für die unten genannten Gerichte (je **2 Personen**) bei REWE Express Bremen Richtweg bestellen.

**Stand:** 30.12.2026 (Europe/Berlin)

---

## 1. Ziel

| Was | Details |
|-----|---------|
| **Aktion** | Warenkorb auf Lieferando füllen und zur Kasse führen (**nicht** ohne ausdrückliche User-Freigabe bezahlen/abschließen). |
| **Shop** | [REWE Express Bremen Richtweg](https://www.lieferando.de/speisekarte/rewe-express-bremen-richtweg) |
| **Adresse Markt** | Richtweg 19, 28195 Bremen |
| **Inhalt** | Zutaten aus Abschnitt 4 (konsolidiert). Optional nur Teilmenge — User-Vorgabe in Abschnitt 2. |

---

## 2. Voraussetzungen — User muss vor Start liefern

Der Agent **stoppt und fragt**, wenn etwas fehlt:

```text
LIEFERADRESSE:     [Straße, PLZ, Stadt — exakt wie auf Lieferando]
GERICHTE:          [ ] alle 5  [ ] nur: _______________
TARGET_WARENWERT:  [ ] Mindest-MBW erfüllen  [ ] ca. 59 €+ (kostenlose Lieferung, PLZ-abhängig)
MBW_TOLERANZ:      Extra Artikel erlaubt ja/nein bis Zielwert erreicht
LOGIN:             User ist in Lieferando eingeloggt (Session im Browser)
ZAHLUNG:           User gibt Zahlungsmittel frei — Agent endet vor finaler Bestätigung, sofern nicht anders beauftragt
GUTSCHEIN:         [optional Code] — Alkohol/Tabak zählen oft nicht zum Gutschein-MBW
ALLERGENE/SKIP:    z. B. Erdnüsse, Sesam, Gluten
```

---

## 3. Bestellregeln (Shop / Lieferando)

Werte **nach Adresseingabe im UI prüfen** — sie können von dieser Tabelle abweichen.

| Regel | Richtweg / PLZ 28195 (Listing, ohne Straße) | Hinweis |
|-------|---------------------------------------------|---------|
| **Mindestbestellwert** | oft **10,00 €** Warenwert | Andere Bremen-PLZ: z. B. 20 € / 35 € möglich |
| **Kostenlose Lieferung ab** | oft **59,00 €** Warenwert | Presse/andere Städte teils **69 €** |
| **Höchstbestellwert** | nicht öffentlich | Sehr große Körbe können im Checkout scheitern |
| **Liefergebühr** | unter Gratis-Schwelle, distanzabhängig (typ. ab ~1,99 €) | In Kasse anzeigen lassen |
| **Verfügbarkeit** | Shop kann „keine Fahrer“ / geschlossen anzeigen | Dann abbrechen oder später retry |

**Referenz-Links**

- Speisekarte: https://www.lieferando.de/speisekarte/rewe-express-bremen-richtweg  
- Partner-Listing PLZ 28195: https://www.lieferando.de/en/delivery/food/bremen-28195  

---

## 4. Einkaufsliste — konsolidiert (alle Gerichte, 2 Pers.)

Suchbegriffe sind für die REWE-Express-Suche auf Lieferando gedacht. Mengen **anpassen**, wenn der User nur Teilerichte bestellt (Abschnitt 4.6).

### 4.1 Obst & Gemüse

| Produkt | Ca.-Menge | Für Gericht(e) |
|---------|-----------|----------------|
| Avocado | 1 Stück | Crispy Rice Salad |
| Gurke(n) | 2 Stück | Salad, Miso Udon |
| Paprika rot | 1 Stück | Crispy Rice Salad |
| Frühlingszwiebeln / Lauchzwiebel | 1 Bund (4–5 Stück) | Salad, Udon |
| Koriander frisch | 1 Bund | Salad |
| Dill frisch | 1 Bund | Salad |
| Knoblauch | 1 Knolle | Salad, Udon |
| Heidelbeeren | 250 g | Mochis |
| Himbeeren TK | 150 g | Tiramisu (kleine Form) |
| Limette(n) | 1–2 Stück | Salad (optional) |

### 4.2 Kühl / Tofu / Milchprodukte (vegan wo nötig)

| Produkt | Ca.-Menge | Für Gericht(e) |
|---------|-----------|----------------|
| Seidentofu | 200 g | Miso Udon |
| Tofu fest | 200 g | Udon Topping |
| Jasminreis (trocken) oder gekochter Reis | 100 g trocken **oder** 300 g gekocht | Crispy Rice Salad |
| Edamame geschält | 150 g (TK) | Salad |
| Hafer-/Pflanzenmilch | 100 ml | Mochis |
| Schlagfix o.ä. vegane Schlagsahne | 200 ml | Mochis + Tiramisu |
| Vegane Mascarpone | 125 g | Tiramisu |
| Veganer Frischkäse | 75 g | Tiramisu |
| Alpro Skyr Vanille (o.Ä.) | 150 g | Tiramisu |
| Butter (oder vegan) | 10 g + ggf. kleine Packung | Mochis |

### 4.3 Trocken, Nudeln, Backen

| Produkt | Ca.-Menge | Für Gericht(e) |
|---------|-----------|----------------|
| Udon-Nudeln | 2 Portionen (~400 g vorgekocht) | Miso Udon |
| Klebreismehl (glutinous rice flour) | 55 g — **Packung** kaufen | Mochis |
| Speisestärke | 50 g Packung | Mochis |
| Zucker | vorhanden oder 250 g Packung | Mochis, Tiramisu |
| Zimtstange(n) | 1 | Mochis |
| Maisstärke / Speisestärke extra | für Mochi bestäuben | Mochis |
| Lebensmittelfarbe lila | optional klein | Mochis |

### 4.4 Saucen, Öle, Aufstriche

| Produkt | Ca.-Menge | Für Gericht(e) |
|---------|-----------|----------------|
| Sojasauce | 1 Flasche (Rest für viele EL) | Salad, Udon, Dressing |
| Chiliöl | 1 klein | Salad |
| Erdnussmus cremig | 1 Glas (~200 g) | Salad |
| Sriracha | optional | Salad |
| Reisessig | 1 Flasche | Salad, Udon |
| Helle Misopaste | 1 Glas | Udon |
| Tahini | 1 Glas | Udon |
| Sesamöl | 1 klein | Udon |
| Chilicrisp / Chili-Crunch | 1 Glas | Udon |
| Ahornsirup | 1 klein | Udon |
| Teriyaki-Sauce | 1 Flasche | Udon Topping |
| Erdnüsse geröstet / gehackt | 40–100 g | Salad |

### 4.5 Tiramisu & Snacks

| Produkt | Ca.-Menge | Für Gericht(e) |
|---------|-----------|----------------|
| Spekulatius / Spekulatiusaufstrich | ~100 g Kekse + ~50 g Aufstrich | Tiramisu |
| Cornflakes | 40–150 g | Tiramisu |
| Vegane Schokolade | 50–100 g | Tiramisu |
| Instant-/Filterkaffee oder fertiger Kaltkaffee | 25–100 ml Äquivalent | Tiramisu |

### 4.6 Nur einzelne Gerichte — Streichliste

Wenn der User **nicht alle** Gerichte kocht, nicht bestellen:

| Gericht | Kurz-Keyword zum Streichen |
|---------|---------------------------|
| Crispy Rice Salad | Rezept: https://drveganblog.com/crispy-rice-salad-with-peanut-chili-dressing/ — Reis, Edamame, Avocado, Erdnussmus, Koriander, Dill |
| Creamy Miso Udon | Seidentofu, Udon, Miso, Tahini, Chilicrisp, Teriyaki-Tofu |
| Mochis Blueberries | Klebreismehl, Heidelbeeren, Sahne |
| Spekulatius-Tiramisu | Spekulatius, Mascarpone vegan, Himbeeren TK, Cornflakes |

---

## 5. Agent-Playbook (Browser)

### Phase A — Setup

1. Browser öffnen (headed, User kann Cloudflare ggf. bestätigen).
2. `https://www.lieferando.de/` → Lieferadresse aus Abschnitt 2 setzen.
3. Partner **REWE Express** wählen → URL wie oben oder Suche „REWE Express Richtweg“.
4. Im Shop-Header notieren: **Mindestbestellwert**, **Gratis-Lieferung ab**, Öffnungszeiten.
5. Wenn „keine Fahrer“ / geschlossen: **Screenshot + Meldung an User**, stoppen.

### Phase B — Warenkorb

Für jede Zeile aus Abschnitt 4:

1. Suchfeld: deutsche Suchbegriffe aus Tabelle.
2. **Bio-Alternative** nur wenn User will; sonst günstigste passende Größe.
3. Wenn Produkt fehlt: nächstbestes Substitut (gleiche Kategorie/Menge) — in **Protokoll** (Abschnitt 7) festhalten.
4. Doppelkäufe vermeiden (z. B. nur **eine** Sojasauce, **eine** Reisessig-Flasche).
5. Nach jedem ~10 Artikel: Zwischensumme **Warenwert** (ohne Liefergebühr) prüfen.

**MBW / Gratis-Lieferung**

- Unter **MBW**: fehlende Basics ergänzen (Milch, Eier-Ersatz, Brot, Getränke) nur wenn `MBW_TOLERANZ=ja`.
- Ziel **59 €+ Gratis**: gleiche Regel, keine unnötigen Teureinheiten ohne User-OK.

### Phase C — Kasse (Stop vor Bezahlung)

1. Warenkorb öffnen → Warenwert, Liefergebühr, Servicegebühr, Gesamt screenshotten.
2. Gutscheincode eintragen, falls in Abschnitt 2 — prüfen ob Rabatt greift.
3. **Stop:** Bezahlung / „Jetzt bestellen“ nur nach expliziter User-Nachricht im Chat.
4. User Summary senden (Abschnitt 7).

---

## 6. Rezept-Referenz (Kontext, nicht im Shop suchen)

| Gericht | Quelle | Portionen Handover |
|---------|--------|---------------------|
| Crispy Rice Salad with Peanut-Chili Dressing | [drveganblog.com](https://drveganblog.com/crispy-rice-salad-with-peanut-chili-dressing/) | 2 (Originalrezept) |
| Creamy Miso Udon | Instagram @momos.rezepte (Screenshots User) | 2 (halbiert von 4) |
| Mochis Blueberries | Instagram (span. Rezept, Screenshots User) | ~6–8 Mochis / 2 Pers. |
| Veganes Spekulatius-Crunch-Tiramisu | Instagram @okonomikitchen-Stil (Screenshots User) | 2–4 Stücke (kleine Form) |

---

## 7. Abschluss-Protokoll (an User zurückgeben)

```markdown
## REWE Express Bestellung — Status

- Adresse: …
- Warenwert: … € | MBW: … € | Gratis ab: … €
- Liefergebühr: … € | Gesamt: … €
- Artikel: … (Anzahl)
- Substitute: …
- Nicht gefunden: …
- Screenshots: [Pfade]
- Nächster Schritt: User bestätigt Checkout / Gutschein / Abbruch
```

---

## 8. Bekannte Stolpersteine

- **Cloudflare** auf lieferando.de — User einmal verifizieren lassen.
- **Preise online > Markt** — normal bei REWE Express.
- **Gutschein-MBW** kann **höher** sein als Shop-MBW (z. B. 25–30 €); Alkohol/Tabak oft ausgenommen.
- **Tiramisu-Mengen** sind für große Form skaliert; kleine Mengen kaufen reicht für 2 Pers.
- **Klebreismehl** heißt auf REWE ggf. „Mochiko“ / „Reismehl glutinous“ / Asia-Regal.

---

## 9. Copy-Paste Prompt für den IDE-Agenten

```text
Lies die Datei docs/handover-lieferando-rewe-bestellung.md in diesem Repo vollständig.

Setze LIEFERADRESSE und GERICHTE mit mir ab (Abschnitt 2), dann:

1. Führe das Browser-Playbook (Abschnitt 5) aus.
2. Bestelle nur Produkte aus Abschnitt 4 passend zu meinen gewählten Gerichten.
3. Halte MBW/Gratis-Lieferung laut UI ein (Abschnitt 3).
4. Bezahle NICHT ohne mein explizites "Jetzt bestellen".
5. Liefere das Abschluss-Protokoll (Abschnitt 7) mit Screenshots vom Warenkorb und der Kasse.
```

---

*Erstellt als Übergabe aus Chat: Einkaufslisten (2 Pers./Gericht) + Lieferando-Limits REWE Express Richtweg.*