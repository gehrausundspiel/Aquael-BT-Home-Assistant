# HyperMax 4500 BT · 2026.12.2b0

[Issue #6](https://github.com/gehrausundspiel/Aquael-BT-Home-Assistant/issues/6) · [ULTRAMAX](ULTRAMAX_PROTOCOL.md)

## English

This beta has only been tested with simulated devices. The contributor reported
hardware results for their own implementation. Look for an AQ payload on service
data UUID 0000a0b7-0000-1000-8000-00805f9b34fb with byte 10 equal to 0x03.
During setup, use the exact name “Hyper Max BT” only when no scanner supplies
Aquael data. Malformed data cannot authorize a name match.

Append -341f-435e-a93c-ebf6b117074c to each identifier below.
The first 25 filter bytes, day/night and feeding follow the ULTRAMAX layout.
Bytes 25–28 are the current flow (unsigned little-endian 32-bit value).
Compare raw readings with the app at several settings before assigning a unit.
The unknown b2a4 service is unused.

| Function / Funktion | Read / Lesen | Bytes | Write / Schreiben |
| --- | --- | --- | --- |
| Filter | b2a100ee | 29 | b2a10001–b2a10007 |
| Day and night / Tag und Nacht | b2a200ee | 13 | b2a20001–b2a20004 |
| Feeding / Fütterung | b2a300ee | 25 | b2a30001–b2a30007 |

## Deutsch

Diese Beta wurde nur mit simulierten Geräten geprüft. Die Hardware-Ergebnisse
aus Issue #6 betreffen die Implementierung des Beitragenden. Die AQ-Daten der
Service-UUID 0000a0b7-0000-1000-8000-00805f9b34fb enthalten an Byte 10 den
Typ 0x03. Nur wenn kein Scanner Aquael-Daten liefert, genügt beim Start der
exakte Name „Hyper Max BT“. Fehlerhafte Daten verhindern diese Zuordnung.

Alle Kennungen der Tabelle enden auf -341f-435e-a93c-ebf6b117074c.
Die ersten 25 Filterbytes, Tag/Nacht und Fütterung entsprechen dem ULTRAMAX.
Bytes 25–28 enthalten den aktuellen Durchfluss (uint32, Little Endian).
Die Einheit bleibt offen, bis Messpaare aus App und Rohwert für mehrere
Einstellungen vorliegen. Der unbekannte Dienst b2a4 bleibt ungenutzt.
