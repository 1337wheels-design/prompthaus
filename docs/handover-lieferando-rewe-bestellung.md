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
| **Inhalt** | Zutaten aus Abschnitt 4 — nur **Mochis**, **Creamy Miso Udon**, **Crispy Rice Salad** (je 2 Pers.). |

---

## 2. Voraussetzungen — User muss vor Start liefern

Der Agent **stoppt und fragt**, wenn etwas fehlt:

```text
LIEFERADRESSE:     [Straße, PLZ, Stadt — exakt wie auf Lieferando]
GERICHTE:          Mochis + Miso Udon + Crispy Rice Salad (fest, Abschnitt 4)
TARGET_WARENWERT:  [ ] Mindest-MBW erfüllen  [ ] ca. 59 €+ (kostenlose Lieferung, PLZ-abhängig)
MBW_TOLERANZ:      Extra Artikel erlaubt ja/nein bis Zielwert erreicht
LOGIN:             User ist in Lieferando eingeloggt (Session im Browser)
ZAHLUNG:           User gibt Zahlungsmittel frei — Agent endet vor finaler Bestätigung, sofern nicht anders beauftragt
GUTSCHEIN:         [optional Code] — Alkohol/Tabak zählen oft nicht zum Gutschein-MBW
ALLERGENE/SKIP:    z. B. Erdnüsse, Sesam, Gluten
ZUHAUSE (Stand):   **Frische** aus 4.0/4.1 **komplett** (ohne Seidentofu); **Tofu fest** da. Trocken/Saucen 4.3–4.4 **nicht** pauschal bestätigt — siehe Abschnitt **4.6** + Restliste **4.5**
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

## 4. Einkaufsliste — konsolidiert (3 Gerichte, 2 Pers.)

**Gerichte:** Mochis Blueberries · Creamy Miso Udon · Crispy Rice Salad with Peanut-Chili Dressing.

Suchbegriffe sind für die REWE-Express-Suche auf Lieferando gedacht.

### 4.0 Frische Lebensmittel (nur Kühl vs. Zimmertemperatur)

| Kühl (Kühlschrank / Tiefkühl) | Trocken / Zimmertemperatur (frisch) |
|-------------------------------|-------------------------------------|
| Gurke(n), 2 Stück | Avocado, 1 Stück |
| Frühlingszwiebeln, 1 Bund | Paprika rot, 1 Stück |
| Koriander frisch, 1 Bund | Knoblauch, 1 Knolle |
| Dill frisch, 1 Bund | Limette(n), 1–2 Stück (Salad, optional) |
| Heidelbeeren, 250 g | |
| ~~Seidentofu, 200 g~~ → **fehlt** (Abschn. 4.5) | |
| Tofu fest, 200 g | ✅ zu Hause |
| Jasminreis **vorgekocht** ~300 g *oder* gekochter Tag-1-Reis | |
| Edamame geschält, 150 g (TK) | |
| Pflanzenmilch, ~100 ml (Packung Kühlregal) | |
| Schlagsahne (fest), 150–200 ml | |
| Butter (oder vegan), kleine Packung | |

*Trockener Jasminreis, Nudeln, Gläser und Backzutaten siehe 4.3–4.4 — nicht „frisch“.*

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
| Limette(n) | 1–2 Stück | Salad (optional) |

### 4.2 Kühl / Tofu / Milchprodukte (vegan wo nötig)

| Produkt | Ca.-Menge | Für Gericht(e) |
|---------|-----------|----------------|
| ~~Seidentofu~~ | 200 g | Miso Udon — **fehlt, bestellen** |
| Tofu fest | 200 g | Miso Udon Topping — **zu Hause** |
| Jasminreis (trocken) oder gekochter Reis | 100 g trocken **oder** 300 g gekocht | Crispy Rice Salad |
| Edamame geschält | 150 g (TK) | Salad |
| Hafer-/Pflanzenmilch | 100 ml | Mochis |
| Schlagfix o.ä. vegane Schlagsahne | 150–200 ml | Mochis |
| Butter (oder vegan) | 10 g + ggf. kleine Packung | Mochis |

### 4.3 Trocken, Nudeln, Backen

| Produkt | Ca.-Menge | Für Gericht(e) |
|---------|-----------|----------------|
| Udon-Nudeln | 2 Portionen (~400 g vorgekocht) | Miso Udon |
| Klebreismehl (glutinous rice flour) | 55 g — **Packung** kaufen | Mochis |
| Speisestärke | 50 g Packung | Mochis |
| Zucker | vorhanden oder kleine Packung | Mochis |
| Zimtstange(n) | 1 | Mochis |
| Maisstärke / Speisestärke extra | zum Bestäuben | Mochis |
| Lebensmittelfarbe lila | optional klein | Mochis |
| Gerösteter Sesam | kleine Packung | Miso Udon |

### 4.4 Saucen, Öle, Aufstriche

| Produkt | Ca.-Menge | Für Gericht(e) |
|---------|-----------|----------------|
| Sojasauce | 1 Flasche (Rest für viele EL) | Salad, Udon |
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

### 4.5 Noch zu kaufen (Restliste)

**Logik:** Frische (4.0/4.1) + fester Tofu = **zu Hause**. Alles in 4.3–4.4 gilt als **fehlend**, bis du es in 4.6 als ✅ markierst — **nicht** mit „normalem“ Reis/Jasminreis verwechseln.

#### Bestätigt fehlend (User)

| Produkt | Menge | Gericht | Lieferando-Suche | Hinweis |
|---------|-------|---------|------------------|---------|
| **Seidentofu** | 200 g (Pack. 300–400 g) | **Udon** (Soße) | `Seidentofu`, `Silkentofu` | — |
| **Klebreismehl** | Packung (Bedarf **55 g**) | **Mochis** (Teig) | `Klebreismehl`, `Mochiko`, `glutinous rice flour` | **≠** Jasminreis / **≠** normales Reismehl |

#### Fehlend, sofern nicht ohnehin im Vorrat (4.3 — Trocken & Nudeln)

| Produkt | Menge | Gericht | Lieferando-Suche |
|---------|-------|---------|------------------|
| Udon-Nudeln | ~400 g vorgekocht / 2 Port. | **Udon** | `Udon` |
| Speisestärke | Packung (~50 g) | **Mochis** | `Speisestärke` (Teig + Bestäuben) |
| Zucker | kleine Packung, falls leer | **Mochis** | `Zucker` |
| Zimtstange | 1 | **Mochis** (Kompott) | `Zimt Stangen` |
| Gerösteter Sesam | kleine Packung | **Udon** | `Sesam geröstet` |
| Lebensmittelfarbe lila | optional | Mochis | Asia / Backen |

*Tipp: Eine Speisestärke-Packung deckt Teig (15 g) und Bestäuben ab.*

#### Fehlend, sofern nicht im Vorrat (4.4 — Saucen & Toppings)

| Produkt | Menge | Gericht(e) |
|---------|-------|------------|
| Sojasauce | 1 Flasche | **Salad**, **Udon** |
| Chiliöl | 1 klein | **Salad** |
| Erdnussmus | ~200 g | **Salad** |
| Reisessig | 1 Flasche | **Salad**, **Udon** |
| Helle Misopaste | 1 Glas | **Udon** |
| Tahini | 1 Glas | **Udon** |
| Sesamöl | 1 klein | **Udon** |
| Chilicrisp / Chili-Crunch | 1 Glas | **Udon** |
| Ahornsirup | 1 klein | **Udon** |
| Teriyaki-Sauce | 1 Flasche | **Udon** |
| Erdnüsse geröstet/gehackt | 40–100 g | **Salad** |
| Sriracha | optional | Salad |

#### Bereits zu Hause (nicht bestellen)

Obst/Gemüse/Kräuter (4.1), **Heidelbeeren**, **Edamame**, **Jasminreis gekocht** oder Vorrats-Reis, **Pflanzenmilch**, **Sahne**, **Butter**, **Avocado**, **Gurke**, **Paprika**, **Frühlingszwiebeln**, **Koriander**, **Dill**, **Knoblauch**, **Limette**, **Tofu fest** — laut User.

*Hinweis MBW: Nur Seidentofu + Klebreismehl reichen für den Mindestbestellwert meist **nicht** (`MBW_TOLERANZ` oder Rest aus 4.5 mitbestellen).*

### 4.6 Inventar-Matrix (vollständig aus Datei)

Status: ✅ zu Hause · ❌ fehlt (bestätigt) · 🛒 fehlt (4.3/4.4, wenn nicht ✅ selbst gesetzt)

| Nr | Produkt | Abschnitt | Gericht(e) | Status |
|----|---------|-----------|------------|--------|
| 1 | Avocado | 4.1 | Salad | ✅ |
| 2 | Gurke | 4.1 | Salad, Udon | ✅ |
| 3 | Paprika rot | 4.1 | Salad | ✅ |
| 4 | Frühlingszwiebeln | 4.1 | Salad, Udon | ✅ |
| 5 | Koriander | 4.1 | Salad | ✅ |
| 6 | Dill | 4.1 | Salad | ✅ |
| 7 | Knoblauch | 4.1 | Salad, Udon | ✅ |
| 8 | Heidelbeeren | 4.1 | Mochis | ✅ |
| 9 | Limette | 4.1 | Salad (opt.) | ✅ |
| 10 | Seidentofu | 4.2 | Udon | ❌ |
| 11 | Tofu fest | 4.2 | Udon | ✅ |
| 12 | Jasminreis (gekocht/trocken) | 4.2 | Salad | ✅ |
| 13 | Edamame | 4.2 | Salad | ✅ |
| 14 | Pflanzenmilch | 4.2 | Mochis | ✅ |
| 15 | Schlagsahne | 4.2 | Mochis | ✅ |
| 16 | Butter | 4.2 | Mochis | ✅ |
| 17 | Udon-Nudeln | 4.3 | Udon | 🛒 |
| 18 | **Klebreismehl** | 4.3 | Mochis | ❌ |
| 19 | Speisestärke | 4.3 | Mochis | 🛒 |
| 20 | Zucker | 4.3 | Mochis | 🛒 (prüfen) |
| 21 | Zimtstange | 4.3 | Mochis | 🛒 |
| 22 | Gerösteter Sesam | 4.3 | Udon | 🛒 |
| 23 | Farbe lila | 4.3 | Mochis | optional |
| 24–34 | Sojasauce … Erdnüsse (4.4) | 4.4 | Salad/Udon | 🛒 |

**Wichtig:** **Jasminreis** (Salad) und **Klebreismehl** (Mochis) sind **zwei verschiedene Produkte**.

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
- **Klebreismehl** heißt auf REWE ggf. „Mochiko“ / „Reismehl glutinous“ / Asia-Regal.
- **Crispy Rice:** kalter, trockener Reis vom Vortag crimpt besser — ggf. Reis 1 Tag vorher kochen.

---

## 9. Copy-Paste Prompt für den IDE-Agenten

```text
Lies die Datei docs/handover-lieferando-rewe-bestellung.md in diesem Repo vollständig.

Setze LIEFERADRESSE und GERICHTE mit mir ab (Abschnitt 2), dann:

1. Führe das Browser-Playbook (Abschnitt 5) aus.
2. Bestelle Abschnitt **4.5** (alle ❌ und 🛒; User kann 4.6 vorher auf ✅ setzen).
3. Halte MBW/Gratis-Lieferung laut UI ein (Abschnitt 3).
4. Bezahle NICHT ohne mein explizites "Jetzt bestellen".
5. Liefere das Abschluss-Protokoll (Abschnitt 7) mit Screenshots vom Warenkorb und der Kasse.
```

---

*Erstellt als Übergabe aus Chat: Einkaufslisten (2 Pers./Gericht) + Lieferando-Limits REWE Express Richtweg.*