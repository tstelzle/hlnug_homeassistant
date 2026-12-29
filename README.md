# HLNUG Messdatenportal für Home Assistant

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://hacs.xyz/)

Diese Custom Integration liest tägliche Grundwassermesswerte aus dem öffentlichen
HLNUG-Messdatenportal in Hessen.

Die Integration erstellt pro Messstelle bis zu zwei Sensoren:

- **Grundwasserstand** in m über NN
- **Flurabstand** in m unter Geländeoberkante
- Einen festen Standort `Messstellenstandort` auf der Home-Assistant-Karte

Die Daten werden standardmäßig stündlich aktualisiert.

## Installation über HACS

1. Öffne in Home Assistant **HACS**.
2. Öffne das Menü oben rechts und wähle **Benutzerdefinierte Repositories**.
3. Füge die URL dieses GitHub-Repositories ein.
4. Wähle als Kategorie **Integration**.
5. Öffne die Integration **HLNUG Messdatenportal** und klicke auf **Herunterladen**.
6. Starte Home Assistant neu.
7. Öffne **Einstellungen > Geräte & Dienste > Integration hinzufügen**.
8. Suche nach `HLNUG` und gib die Stations-ID ein.

### Beispiel

Für die Messstelle `Ober-Roden` lautet die Stations-ID `12213`. Die ID steht auch
direkt in der URL:

<https://www.hlnug.de/messwerte/datenportal/messstelle/4/10/12213>

## Manuelle Installation

1. Lade die neueste Version des Repository als ZIP-Datei herunter.
2. Entpacke das Archiv.
3. Kopiere den Ordner `custom_components/hlnug` in:

   ```text
   /config/custom_components/hlnug
   ```

4. Starte Home Assistant neu.
5. Füge die Integration unter **Einstellungen > Geräte & Dienste** hinzu.

## Aktualisierung

- Bei Installation über HACS können Updates im HACS-Bereich heruntergeladen werden.
- Nach einem Update ist ein Neustart von Home Assistant erforderlich.
- Bei einer manuellen Installation muss der Ordner `custom_components/hlnug`
  ersetzt und anschließend Home Assistant neu gestartet werden.

## Repository veröffentlichen

Für ein öffentliches GitHub-Repository kann dieses Verzeichnis direkt verwendet
werden. Die relevante Struktur ist:

```text
.
├── README.md
├── hacs.json
└── custom_components/
    └── hlnug/
        ├── manifest.json
        ├── __init__.py
        ├── config_flow.py
        ├── const.py
        ├── sensor.py
        ├── strings.json
        └── translations/
            └── de.json
```

Repository erstellen und Inhalt hochladen:

```bash
cd hlnug_homeassistant
git init
git add .
git commit -m "Add HLNUG Home Assistant integration"
git branch -M main
git remote add origin https://github.com/<github-benutzer>/<repository-name>.git
git push -u origin main
```

Danach kann in HACS als Benutzerdefiniertes Repository die URL
`https://github.com/<github-benutzer>/<repository-name>` eingetragen werden.

## Fehler und Support

Bei Problemen bitte in deinem GitHub-Repository ein Issue erstellen und
möglichst folgende Angaben ergänzen:

- verwendete Home-Assistant-Version
- verwendete Versionsnummer der Integration
- Stations-ID
- genaue Fehlermeldung oder Logauszug
- ob der Zugang zum öffentlichen HLNUG-Portals aus dem HA-Netz erreichbar ist

## Datenschutz und Datenquelle

Die Integration greift direkt auf die öffentliche JSON-Datenquelle des
HLNUG-Messdatenportals zu. Es werden keine API-Schlüssel oder persönlichen
Kontodaten benötigt.
