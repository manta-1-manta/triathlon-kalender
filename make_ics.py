#!/usr/bin/env python3
"""Erzeugt training.ics aus dem Plan Basis 14.12.2026-31.1.2027 (FTP 200 W seit 13.12.).
UIDs sind stabil (Woche + Einheit), damit Kalender-Updates Einträge ersetzen statt duplizieren."""
import datetime as dt, sys

START = dt.date(2026, 12, 14)  # Montag Woche 1
# Woche: (Fokus, L1 km, L2 Hauptteil, R2 Hauptteil)
WEEKS = {
 1: ("Tests", "14 km", None, None),
 2: ("Feiertage, flexibel", "15 km", "8×20 s Steigerungen", "3×8 min Sweet Spot"),
 3: ("Aufbau", "16 km", "3×8 min Schwelle", "3×10 min Sweet Spot"),
 4: ("Aufbau", "17 km", "3×10 min Schwelle", "3×12 min Sweet Spot"),
 5: ("Entlastung", "13 km", "8×20 s Steigerungen", "locker, Trittfrequenz"),
 6: ("Aufbau", "17 km", "2×12 min Schwelle", "2×15 min Sweet Spot"),
 7: ("Aufbau, FTP-Retest", "18 km", "2×15 min Schwelle", None),
}
L1_TXT = "Durchgehend locker, flach bis wellig. Ab Woche 4 die letzten 2 km etwas zügiger, nicht hart. Intensität: Z2, Puls ≤ 150 bis zum Test."
L2_TXT = "15 min einlaufen, Hauptteil: {x}, Pause 2–3 min traben, 10 min auslaufen. Schwelle = Pace aus dem 30-min-Test, Steigerungen bis ca. 90 %."
L3_TXT = "40–55 min ruhig, optional 4×20 s Steigerungen am Ende. Z1–Z2."
R1_TXT = "MyWhoosh 75–120 min, bei gutem Wetter draußen (Karoo) bis 150 min. Trittfrequenz 85–95. Z2: 112–150 W (56–75 % von FTP 200 W). Outdoor ohne Powermeter: Puls ca. 135–150."
R2_TXT = "15 min einfahren, Hauptteil: {x}, Pause 3–5 min locker, 10 min ausfahren. Sweet Spot 176–186 W (88–93 % von FTP 200 W)."
R3_TXT = "60 min locker auf MyWhoosh (110–140 W), direkt danach 15 min locker laufen."
K_TXT = "Hip Mobility plus Rumpf: Kniebeugen, Ausfallschritte, Wadenheben, Planks, Glute Bridges, je 3 Sätze. Kein Muskelkater vor L1."
FTP_TXT = ("FTP-Test MyWhoosh, ca. 60 min. 1) 20 min einfahren mit 3×1 min zügig. 2) 5 min sehr hart, 10 min locker. "
           "3) 20 min so gleichmäßig hart wie möglich. 4) 10 min ausfahren. FTP = 95 % der 20-min-Leistung. Diesmal gleichmäßig ab ca. 205 W starten, nicht negativ pacen.")
FTP_DONE = ("FTP-Test erledigt (13.12., MyWhoosh): 20 min Ø 211 W, Puls Ø 193, max. 207. "
            "FTP für die Planung: 200 W (ca. 3,1 W/kg). Retest Ende Jänner.")
RUN_TXT = ("Lauftest 30 min, ca. 55 min. 15 min einlaufen mit 3 Steigerungen, 30 min allein flach so schnell wie gleichmäßig möglich "
           "(Runde bei Minute 10), 10 min auslaufen. Erste 5 min bewusst kontrolliert. Ich lese LTHR und Schwellenpace aus Strava.")
PRIO = "Prio {p} von 7. Bei 3 Einheiten: Prio 1–3, bei 5: Prio 1–5, bei 7: alle. Tag frei verschiebbar; harte Einheiten nie an zwei Tagen hintereinander."

def events():
    for w, (fokus, l1, l2, r2) in WEEKS.items():
        mon = START + dt.timedelta(weeks=w - 1)
        d = lambda i: mon + dt.timedelta(days=i)
        if w == 1:
            # Mo 14.12. Ruhetag, Sa 19.12. frei; FTP-Test schon am So 13.12. erledigt
            yield w, "R2", mon - dt.timedelta(days=1), "✓ FTP-Test erledigt: 211 W → FTP 200 W", FTP_DONE, 4
            yield w, "L3", d(1), "L3 Lockerer Lauf (40–50 min)", L3_TXT, 5
            yield w, "K", d(1), "K Kraft und Mobility (25–35 min)", K_TXT, 6
            yield w, "L2", d(2), "Lauftest 30 min (55 min gesamt)", RUN_TXT, 3
            yield w, "R1", d(3), "R1 Rad Ausdauer 112–150 W (75–120 min)", R1_TXT, 2
            yield w, "R3", d(4), "R3 Rad locker + Koppellauf (60+15 min)", R3_TXT, 7
            yield w, "L1", d(6), f"L1 Langer Lauf {l1}", L1_TXT, 1
        else:
            yield w, "K", d(0), "K Kraft und Mobility (25–35 min)", K_TXT, 6
            if r2 is None:
                yield w, "R2", d(1), "FTP-Retest MyWhoosh (60 min)", FTP_TXT, 4
            else:
                yield w, "R2", d(1), f"R2 Rad Qualität: {r2}", R2_TXT.format(x=r2), 4
            yield w, "L3", d(2), "L3 Lockerer Lauf (40–55 min)", L3_TXT, 5
            yield w, "L2", d(3), f"L2 Lauf: {l2}", L2_TXT.format(x=l2), 3
            yield w, "R3", d(4), "R3 Rad locker + Koppellauf (60+15 min)", R3_TXT, 7
            yield w, "R1", d(5), "R1 Rad Ausdauer 112–150 W (75–150 min)", R1_TXT, 2
            yield w, "L1", d(6), f"L1 Langer Lauf {l1}", L1_TXT, 1

def esc(s):
    return s.replace("\\", "\\\\").replace(";", r"\;").replace(",", "\\,").replace("\n", "\\n")

def fold(line):
    b = line.encode()
    out, cur = [], b""
    for ch in line:
        c = ch.encode()
        if len(cur) + len(c) > (75 if not out else 74):
            out.append(cur); cur = b""
        cur += c
    out.append(cur)
    return "\r\n ".join(x.decode() for x in out)

def main(path, seq):
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Triathlon Training//Plan//DE", "CALSCALE:GREGORIAN",
         "METHOD:PUBLISH", "X-WR-CALNAME:Triathlon Training", "X-WR-TIMEZONE:Europe/Vienna",
         "REFRESH-INTERVAL;VALUE=DURATION:PT6H", "X-PUBLISHED-TTL:PT6H"]
    for w, code, day, title, txt, p in events():
        fokus = WEEKS[w][0]
        opt = " (optional)" if p >= 6 else ""
        desc = f"Woche {w} – {fokus}.\n{txt}\n\n{PRIO.format(p=p)}"
        L += ["BEGIN:VEVENT", f"UID:2026-27-basis-w{w}-{code.lower()}@triathlon-training",
              f"DTSTAMP:{stamp}", f"SEQUENCE:{seq}",
              f"DTSTART;VALUE=DATE:{day:%Y%m%d}", f"DTEND;VALUE=DATE:{day + dt.timedelta(days=1):%Y%m%d}",
              "SUMMARY:" + esc(f"{title}{opt}"), "DESCRIPTION:" + esc(desc),
              "TRANSP:TRANSPARENT", "END:VEVENT"]
    L.append("END:VCALENDAR")
    with open(path, "w", newline="") as f:
        f.write("\r\n".join(fold(x) for x in L) + "\r\n")

if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 0)
