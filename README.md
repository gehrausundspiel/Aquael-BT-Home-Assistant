# Aquael BT for Home Assistant

<img src="icon.png" alt="Aquael BT" width="128">

[English](#english) · [Deutsch](#deutsch)

---

## English

### Overview

Aquael BT is an experimental Home Assistant custom integration for Aquael Flow Heater BT, ULTRAMAX BT and HyperMax 4500 BT aquarium devices. It communicates locally over Bluetooth without a cloud connection.

Devices are discovered automatically using Aquael service data (`0xA0B7`) and can also be added manually. Settings can be read from and written to the device over Bluetooth Low Energy GATT.

### Installation

1. Once Aquael BT is listed in the catalog, open **Settings → Marketplace** in Home Assistant (or **HACS** on older versions), search for **Aquael BT**, and install the integration.
2. Until the catalog listing is available, use [this Marketplace repository link](https://my.home-assistant.io/redirect/marketplace_repository/?owner=gehrausundspiel&repository=Aquael-BT-Home-Assistant&category=integration) or add `https://github.com/gehrausundspiel/Aquael-BT-Home-Assistant` as a custom repository of type **Integration** in Marketplace or HACS, then install it.
3. Restart Home Assistant.

### Versioning

Starting with `2026.12.1`, Aquael BT uses `year.month.release`. The first release each month is numbered 1. Subsequent releases that month increment the last number independently of Home Assistant.

### Setup

Accept the automatic Bluetooth discovery notification or go to **Settings → Devices & services → Add integration → Aquael BT** and select a currently visible supported device. Its Bluetooth address is used as the unique identifier for that physical device.

### Flow Heater BT entities

| Entity | Home Assistant platform | Device access |
| --- | --- | --- |
| Water temperature | Sensor | Read only (advertisements) |
| Signal strength | Sensor | Read only (advertisements) |
| Heating | Switch | Read/write: enable or disable heating |
| Day & Night | Switch | Read/write: enable or disable scheduled mode |
| Day temperature, night temperature | Number (2) | Read/write: temperature setpoints, 18–32 °C |
| Heating power | Number | Read/write: power limit, 50–500 W |
| Mode transition time | Number | Read/write: 0–180 minutes |
| Sunrise, sunset | Time (2) | Read/write: schedule times |

### HyperMax 4500 BT (2026.12.2b0)

This beta has not been verified on hardware. It offers the ULTRAMAX filter controls listed below, including feeding. Current flow is a unitless raw reading pending comparison with the Aquael app. See [protocol notes](docs/HYPERMAX_PROTOCOL.md).

### ULTRAMAX BT entities

| Entity | Home Assistant platform | Device access |
| --- | --- | --- |
| Signal strength | Sensor | Read only (advertisements) |
| Wave mode raw | Diagnostic sensor | Read only (GATT) |
| Filtration | Switch | Read/write: enable or disable filtration |
| Day & Night | Switch | Read/write: enable or disable scheduled mode |
| Wave mode | Select | Read/write: constant, pulse, sine, or mode 4 |
| Day flow, day minimum flow, night flow, night minimum flow | Number (4) | Read/write: pump flow setpoints, 50–100% |
| Wave period | Number | Read/write: 1–60 seconds |
| Transition time | Number | Read/write: 1–60 minutes |
| Sunrise, sunset | Time (2) | Read/write: schedule times |
| Fish feeding | Switch | Read/write: optional feeding mode |
| Feeding time 1–4 enabled | Switch (4) | Read/write: optional individual schedule enables |
| Feeding time 1–4 | Time (4) | Read/write: optional feeding schedule times |
| Flow during feeding | Number | Read/write: optional feeding flow, 0–100% |

Feeding entities require the optional feeding GATT service. They are unavailable on devices without that service.

### Hardware validation

- **Flow Heater BT, firmware 1.3.0 (hardware v10, software 2.4.0):** on December 18, 2026, the night temperature was written from Home Assistant and read back over GATT (24.0 → 24.1 → 24.0 °C). The original value was restored. The heater's heating and scheduling settings have also been compared with the Aquael app. See [Flow Heater protocol and verification notes](docs/FLOW_HEATER_PROTOCOL.md).
- **ULTRAMAX 2000, firmware 1.7.0 (hardware 1.2.0, software 2.18.0):** on December 18, 2026, the day minimum flow was written from Home Assistant and read back over GATT (50% → 51% → 50%). The original value was restored. Filtration, day/night flow and scheduling, and all four wave modes were also checked against app settings and GATT observations during development. See [ULTRAMAX protocol and verification notes](docs/ULTRAMAX_PROTOCOL.md).
- **ULTRAMAX 2000, same firmware 1.7.0 (contributor's separate device):** @phaeton82 verified feeding settings by changing them in the Aquael app and reading the GATT characteristics. A feeding-flow write from Home Assistant was confirmed in the app (40% → 45%). See the [feeding protocol notes](docs/ULTRAMAX_PROTOCOL.md).

The December 18 tests used Home Assistant 2026.12.2 with Aquael BT v0.2.4. The recorded physical write results cover the three settings named above. Other controls have varying levels of verification, as detailed in the protocol notes. The entity ranges reflect the implementation.

### Bluetooth connections and polling

The temperature and signal-strength sensors use passive Bluetooth advertisements. To read device settings, one shared GATT coordinator per device establishes an active Bluetooth connection every minute and disconnects after the reads. Changing a writable entity also opens a connection. On both filters, the separate optional feeding coordinator performs an additional GATT read every minute.

Each active connection occupies a connection slot on the Bluetooth adapter or proxy for its duration. A connectable Bluetooth path with sufficient free slots is required for the control entities. When a regular settings read fails, previously read values can remain visible until a successful refresh.

### Reverse-engineered protocol

Observed Flow Heater BT service data includes the `41 51` (`AQ`) identifier at bytes 0–1, the Bluetooth device address at bytes 4–9, device type `0x04` at byte 10 and temperature at bytes 16–17 (little-endian, hundredths of a degree Celsius). For example, `24 0A` represents 25.96 °C. The decoder applies plausibility checks. The ULTRAMAX BT device type is `0x07`.

### Disclaimer

This is an independent community project based on reverse engineering. It is not affiliated with, sponsored by, or endorsed by Aquael.

Aquael does not provide support for this integration. **Use it at your own risk.**

---

## Deutsch

### Übersicht

Aquael BT ist eine experimentelle Home-Assistant-Custom-Integration für die Aquael-Aquariengeräte Flow Heater BT, ULTRAMAX BT und HyperMax 4500 BT. Die Kommunikation erfolgt lokal über Bluetooth ohne Cloud-Verbindung.

Geräte werden anhand der Aquael-Service-Data-UUID `0xA0B7` automatisch erkannt und können auch manuell hinzugefügt werden. Einstellungen lassen sich über Bluetooth Low Energy GATT direkt am Gerät lesen und schreiben.

### Installation

1. Sobald Aquael BT im Katalog gelistet ist, **Einstellungen → Marketplace** in Home Assistant öffnen (bei älteren Versionen **HACS**), nach **Aquael BT** suchen und die Integration installieren.
2. Bis zur Katalogaufnahme [diesen Marketplace-Repository-Link](https://my.home-assistant.io/redirect/marketplace_repository/?owner=gehrausundspiel&repository=Aquael-BT-Home-Assistant&category=integration) nutzen oder `https://github.com/gehrausundspiel/Aquael-BT-Home-Assistant` als benutzerdefiniertes Repository vom Typ **Integration** in Marketplace oder HACS hinzufügen und installieren.
3. Home Assistant neu starten.

### Versionsnummern

Ab `2026.12.1` verwendet Aquael BT das Schema `Jahr.Monat.laufende Nummer`. Die erste Veröffentlichung jedes Monats beginnt bei 1. Mit jeder weiteren Veröffentlichung im selben Monat steigt die letzte Zahl um eins, unabhängig von Home Assistant.

### Einrichtung

Die automatische Bluetooth-Erkennung bestätigen oder unter **Einstellungen → Geräte & Dienste → Integration hinzufügen → Aquael BT** ein aktuell sichtbares unterstütztes Gerät auswählen. Seine Bluetooth-Adresse dient als eindeutige Kennung des physischen Geräts.

### Flow Heater BT – Entitäten

| Entität | Home-Assistant-Plattform | Gerätezugriff |
| --- | --- | --- |
| Wassertemperatur | Sensor | Nur lesen (Advertisements) |
| Signalstärke | Sensor | Nur lesen (Advertisements) |
| Heizung | Schalter | Lesen/Schreiben: Heizung ein- oder ausschalten |
| Tag & Nacht | Schalter | Lesen/Schreiben: Zeitmodus ein- oder ausschalten |
| Tagestemperatur, Nachttemperatur | Zahl (2) | Lesen/Schreiben: Solltemperaturen, 18–32 °C |
| Heizleistung | Zahl | Lesen/Schreiben: Leistungsbegrenzung, 50–500 W |
| Zeit für Moduswechsel | Zahl | Lesen/Schreiben: 0–180 Minuten |
| Sonnenaufgang, Sonnenuntergang | Zeit (2) | Lesen/Schreiben: Schaltzeiten |

### HyperMax 4500 BT (2026.12.2b0)

Diese Beta wurde noch nicht an echter Hardware geprüft. Sie bietet die unten beschriebenen ULTRAMAX-Steuerungen einschließlich Fütterung. Bis zum Abgleich mit der Aquael-App erscheint der aktuelle Durchfluss als Rohwert ohne Einheit. Siehe [Protokollnotizen](docs/HYPERMAX_PROTOCOL.md).

### ULTRAMAX BT – Entitäten

| Entität | Home-Assistant-Plattform | Gerätezugriff |
| --- | --- | --- |
| Signalstärke | Sensor | Nur lesen (Advertisements) |
| Wellenmodus Raw | Diagnosesensor | Nur lesen (GATT) |
| Filtration | Schalter | Lesen/Schreiben: Filtration ein- oder ausschalten |
| Tag & Nacht | Schalter | Lesen/Schreiben: Zeitmodus ein- oder ausschalten |
| Wellenmodus | Auswahl | Lesen/Schreiben: Konstant, Pulswelle, Sinuswelle oder Modus 4 |
| Tagdurchfluss, Tag Mindestdurchfluss, Nachtdurchfluss, Nacht Mindestdurchfluss | Zahl (4) | Lesen/Schreiben: Pumpen-Sollwerte, 50–100 % |
| Wellenperiode | Zahl | Lesen/Schreiben: 1–60 Sekunden |
| Übergangszeit | Zahl | Lesen/Schreiben: 1–60 Minuten |
| Sonnenaufgang, Sonnenuntergang | Zeit (2) | Lesen/Schreiben: Schaltzeiten |
| Fütterung | Schalter | Lesen/Schreiben: optionaler Fütterungsmodus |
| Fütterungszeit 1–4 aktiviert | Schalter (4) | Lesen/Schreiben: optionale einzelne Fütterungszeiten aktivieren |
| Fütterungszeit 1–4 | Zeit (4) | Lesen/Schreiben: optionale Fütterungszeiten |
| Durchfluss beim Füttern | Zahl | Lesen/Schreiben: optionaler Fütterungsdurchfluss, 0–100 % |

Die Fütterungsentitäten benötigen den optionalen GATT-Dienst für Fütterung. Bei Geräten ohne diesen Dienst sind sie nicht verfügbar.

### Hardwaretests

- **Flow Heater BT, Firmware 1.3.0 (Hardware v10, Software 2.4.0):** Am 18. Dezember 2026 wurde die Nachttemperatur aus Home Assistant geschrieben und per GATT ausgelesen (24,0 → 24,1 → 24,0 °C). Der Ursprungswert wurde wiederhergestellt. Die Heizungs- und Zeitplaneinstellungen wurden zusätzlich mit der Aquael-App verglichen. Siehe [Flow-Heater-Protokoll und Testnachweise](docs/FLOW_HEATER_PROTOCOL.md).
- **ULTRAMAX 2000, Firmware 1.7.0 (Hardware 1.2.0, Software 2.18.0):** Am 18. Dezember 2026 wurde der Mindestdurchfluss am Tag aus Home Assistant geschrieben und per GATT ausgelesen (50 % → 51 % → 50 %). Der Ursprungswert wurde wiederhergestellt. Filtration, Tag-/Nachtdurchfluss, Zeitsteuerung und alle vier Wellenmodi wurden zusätzlich bei der Entwicklung anhand der App-Einstellungen und GATT-Daten geprüft. Siehe [ULTRAMAX-Protokoll und Testnachweise](docs/ULTRAMAX_PROTOCOL.md).
- **ULTRAMAX 2000, ebenfalls Firmware 1.7.0 (separates Gerät des Contributors):** @phaeton82 überprüfte die Fütterungseinstellungen durch Änderungen in der Aquael-App und anschließendes Auslesen der GATT-Characteristics. Eine Änderung des Fütterungsdurchflusses aus Home Assistant wurde in der App bestätigt (40 % → 45 %). Siehe [Fütterungsprotokoll](docs/ULTRAMAX_PROTOCOL.md).

Die Tests am 18. Dezember erfolgten mit Home Assistant 2026.12.2 und Aquael BT v0.2.4. Die dokumentierten physischen Schreibtests umfassen die drei oben genannten Einstellungen. Die übrigen Steuerungsfunktionen wurden unterschiedlich tief geprüft, wie in den Protokollnotizen beschrieben. Die angegebenen Wertebereiche entsprechen der Implementierung.

### Bluetooth-Verbindungen und Abfrageintervall

Wassertemperatur und Signalstärke werden passiv aus Bluetooth-Advertisements gelesen. Für die Geräteeinstellungen öffnet ein gemeinsamer GATT-Koordinator pro Gerät jede Minute eine aktive Bluetooth-Verbindung und trennt sie nach dem Auslesen wieder. Auch Änderungen über steuerbare Entitäten öffnen eine Verbindung. Bei beiden Filtern führt der separate Koordinator für die optionalen Fütterungsfunktionen eine zusätzliche GATT-Abfrage pro Minute durch.

Jede aktive Verbindung belegt für ihre Dauer einen Verbindungsplatz am Bluetooth-Adapter oder -Proxy. Die Steuerungsentitäten benötigen einen verbindungsfähigen Bluetooth-Pfad mit ausreichend freien Verbindungsplätzen. Wenn das regelmäßige Lesen der Einstellungen fehlschlägt, können die zuletzt gelesenen Werte bis zur nächsten erfolgreichen Abfrage sichtbar bleiben.

### Reverse Engineering des Protokolls

Die beobachteten Service-Daten des Flow Heater BT enthalten an Byte 0–1 die Kennung `41 51` (`AQ`), an Byte 4–9 die Bluetooth-Adresse, an Byte 10 den Gerätetyp `0x04` und an Byte 16–17 die Temperatur (Little-Endian, Hundertstel Grad Celsius). Beispiel: `24 0A` entspricht 25,96 °C. Der Decoder prüft die Werte auf Plausibilität. Der Gerätetyp des ULTRAMAX BT ist `0x07`.

### Hinweis

Dies ist ein unabhängiges Community-Projekt auf Basis von Reverse Engineering. Es besteht keine Verbindung, Partnerschaft oder offizielle Unterstützung durch Aquael.

**Die Nutzung dieser Integration erfolgt auf eigene Gefahr.**
