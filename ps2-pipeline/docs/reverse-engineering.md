# Reverse Engineering: PS2-Style AI Short Videos (3DDamien-like)

Stand: 2026-12-05 · Quelle der Referenz: [3ddamien.com](https://www.3ddamien.com/) (Gumroad-Kurs, $69.99)

## Was die Website verkauft

Öffentlich sichtbar (Landing Page / Gumroad SEO):

- Ziel: **PS2-Stil Kurzvideos** mit **eigenem Charakter** für TikTok / Reels / Shorts
- Claim: **kein Kamera**, **keine 3D-Software**
- Lieferumfang laut Seite: Video-Kurs, PDF + Prompts, Bonus **PS2 Character Starter Kit**
- Voraussetzung: **bezahlte KI-Tools** (nicht im Kurspreis enthalten)
- Marketing: ~300M+ Views / 200K+ Follower auf TikTok (nicht verifizierbar aus dem Markup)

Der eigentliche Workflow ist hinter der Bezahlschranke. Reverse Engineering stützt sich deshalb auf:

1. öffentliche Claims der Landing Page
2. nahe öffentliche „PS2 look“-Methoden derselben Content-Nische (z. B. [The 480 Method](https://byjadla.com/learn/ps2/), MotionWiki PS2 Cutscene Workflow, Blender→I2V Tutorials)
3. technische Constraints von Image→Video-Modellen 2025/2026

## Rekonstruiertes Produktionsmuster

Diese Videos wirken nicht wie „ein Prompt → fertiger Film“. Sie folgen einem **Identity-Lock + Still → Motion + Voice + Edit**-Muster:

```text
Idee / Monolog
    ↓
Charakterblatt (PS2-Look, feste Identität)
    ↓
Hero-Stills (Figur in Szene, oft 1 Shot = 1 Beat)
    ↓
TTS-Stimme (Monolog / Dialog)
    ↓
Image-to-Video (kurze Clips, oft ≤5s)
    ↓
Schnitt (ffmpeg): Bildrate, Auflösung, Titel, Sync
```

### Stufe A — Look & Identität

- **Stilanker:** Low-Poly-Ästhetik, harte Kanten, baked Lighting in Texturen, begrenzte Farbtiefe/Auflösung, oft 4:3 oder bewusst niedrig aufgelöst (z. B. 480p) statt „cinematic 4K“.
- **Charakterkonsistenz:** Ein kanonisches Referenzblatt (Front/Side/Expressions). Ohne Lock driftet jedes I2V-Modell die Figur.
- Damien betont **ohne 3D-Software** → Stil und Identität kommen aus **Bildmodellen + Referenzbildern**, nicht aus Blender-Renders.

### Stufe B — Szene als Still

- Jede Beat-Szene startet als **Standbild**: Figur + Ort + Kameraframing.
- Prompt-Disziplin: Identität möglichst aus dem Referenzbild, Text beschreibt nur Pose/Ort/Licht.

### Stufe C — Bewegung

- Still wird mit **Image-to-Video** animiert (kommerziell oft Seedance-Klasse; lokal Wan 2.2 I2V / Animate).
- Kurze Clips; lange Takes zerfallen (Gesicht/Hände).
- Optional (nicht Damien-Claim, aber in der Nische üblich): Control-Video aus Pose/Depth (Wan Fun Control / Animate), wenn Kamera/Motion deterministisch sein soll — dann oft doch Blender/Mocap als Hilfsmittel.

### Stufe D — Stimme & Schnitt

- Stimme separat (ElevenLabs o. ä. kommerziell; lokal z. B. Qwen3-TTS).
- Schnitt hält den Look: niedrige Auflösung beibehalten oder absichtlich downscalen, Titel-Overlays, Beat-Cuts, ggf. CRT/Scanline nur sparsam.

## Cloud-Stack vs. lokaler Stack (dieses Repo)

| Stufe | Typischer Cloud-/Kurs-Stack | Lokaler Offline-Stack (Handoff) |
|---|---|---|
| Skript | ChatGPT / Claude | Ollama (Loopback) |
| Bilder | GPT Image / Nano Banana o. ä. | ComfyUI + Qwen-Image |
| Stimme | ElevenLabs | Qwen3-TTS |
| Video | Seedance 2.x | ComfyUI + Wan 2.2 |
| Schnitt | CapCut / Premiere / ffmpeg | FFmpeg |

Dieses Projekt implementiert den **lokalen** Pfad: nur `127.0.0.1`, keine Cloud-APIs zur Laufzeit.

## Warum der Look „PS2“ hält

1. **Niedrige Auflösung / weiches Texture-Detail** → Modell kann nicht in Photorealismus ausweichen.
2. **Stil-Prompts + Negative** gegen Photorealism, Depth-of-Field, moderne CGI.
3. **Kurze Takes** → weniger Identity-Drift.
4. **Gleichbleibendes Character Sheet** über alle Stills.
5. Edit-Ästhetik (Aspect Ratio, Title Cards) verstärkt die Cutscene-Assoziation.

## Was bewusst nicht reverse-engineered wird

- Keine Kurs-PDFs, Prompt-Packs oder Starter-Kits aus dem Kaufprodukt.
- Keine Scraping-/Automatisierung von Gumroad oder Creator-Tools.
- Keine Nutzung realer Personenstimmen oder -gesichter.

## Nächste Umsetzungsschritte (Pipeline)

Siehe `README.md` und Meilensteine im Handoff: zuerst Schema/`--dry-run`/Tests, danach ComfyUI-Stufen einzeln.
