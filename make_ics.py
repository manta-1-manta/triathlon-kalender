#!/usr/bin/env python3
"""Erzeugt training.ics aus dem Plan Basis 14.12.2026-31.1.2027 (FTP 200 W seit 13.12.).
UIDs sind stabil (Woche + Einheit), damit Kalender-Updates Einträge ersetzen statt duplizieren."""
import datetime as dt, sys

START = dt.date(2026, 12, 14)  # Montag Woche 1
# Woche: (Fokus, L1, L2 Hauptteil, R2 Hauptteil, R1 Dauer/Inhalt)  -- ab W2 leistungsorientiert (16.12.)
WEEKS = {
 1: ("Tests", "14 km", None, None, "75–90 min"),
 2: ("Feiertage, flexibel", "16 km Z2", "4×6 min Z4 (4:30–4:35)", "3×10 min Sweet Spot 176–186 W", "2:00 h Z2"),
 3: ("Aufbau", "17 km, letzte 3 km Z3", "3×10 min Z4 (4:25–4:41)", "2×15 min Sweet Spot 176–186 W", "2:15 h Z2"),
 4: ("Aufbau", "18 km, letzte 4 km Z3", "2×15 min Z4 (4:25–4:41)", "4×8 min Schwelle 195–205 W", "2:30 h Z2"),
 5: ("Entlastung", "14 km Z2", "6×1 min Z5, 2 min locker", "60 min locker, 6×30 s hohe Trittfrequenz", "1:30 h Z2"),
 6: ("Aufbau", "19 km, letzte 5 km Z3", "3×12 min Z4 (4:25–4:41)", "5×4 min VO2max 220–235 W, 3 min locker", "2:30 h mit 3×15 min Z3 (155–175 W)"),
 7: ("Aufbau, FTP-Retest", "20 km, letzte 5 km Z3", "6×1 km in 4:20, 90 s Trab", None, "2:30 h Z2"),
}
L1_TXT = "Flach bis wellig. Locker = Puls 140–155, bergauf bis 160 (Sprechtest). Z3-Ende = 4:44–5:03/km, Puls 173–182."
L2_TXT = "15 min einlaufen, Hauptteil: {x}, Pause 2 min traben, 10 min auslaufen. Z4 = 4:25–4:41/km, Puls 183–192 (LTHR 193)."
L3_TXT = "45–60 min ruhig, Puls 140–155, am Ende 4×20 s Steigerungen nach Gefühl."
R1_TXT = "{x}. MyWhoosh oder bei gutem Wetter draußen (Karoo). Trittfrequenz 92–98. Z2: 112–150 W (FTP 200 W). Outdoor ohne Powermeter: Puls ca. 135–150."
R2_TXT = "15 min einfahren, Hauptteil: {x}, Pause 3–5 min locker, 10 min ausfahren. FTP 200 W."
R3_TXT = "75 min Z2 auf MyWhoosh (120–145 W), direkt danach 15 min laufen (ca. 5:15/km)."
K_TXT = "Hip Mobility plus Rumpf: Kniebeugen, Ausfallschritte, Wadenheben, Planks, Glute Bridges, je 3 Sätze. Kein Muskelkater vor L1."
FTP_TXT = ("FTP-Test MyWhoosh, ca. 60 min. 1) 20 min einfahren mit 3×1 min zügig. 2) 5 min sehr hart, 10 min locker. "
           "3) 20 min so gleichmäßig hart wie möglich. 4) 10 min ausfahren. FTP = 95 % der 20-min-Leistung. Diesmal gleichmäßig ab ca. 205 W starten, nicht negativ pacen.")
FTP_DONE = ("FTP-Test erledigt (13.12., MyWhoosh): 20 min Ø 211 W, Puls Ø 193, max. 207. "
            "FTP für die Planung: 200 W (ca. 3,1 W/kg). Retest Ende Jänner.")
RUN_DONE = ("Lauftest erledigt (16.12.): 6,7 km in 30 min, Ø 4:28/km, LTHR 193 (Ø Puls letzte 20 min). Zonen im Plan-Doc, Tab Zonen.")
RUN_TXT = ("Lauftest 30 min, ca. 55 min. 15 min einlaufen mit 3 Steigerungen, 30 min allein flach so schnell wie gleichmäßig möglich "
           "(Runde bei Minute 10), 10 min auslaufen. Erste 5 min bewusst kontrolliert. Ich lese LTHR und Schwellenpace aus Strava.")
PRIO = "Prio {p} von 7. Bei 3 Einheiten: Prio 1–3, bei 5: Prio 1–5, bei 7: alle. Tag frei verschiebbar; harte Einheiten nie an zwei Tagen hintereinander."

def events():
    for w, (fokus, l1, l2, r2, r1) in WEEKS.items():
        mon = START + dt.timedelta(weeks=w - 1)
        d = lambda i: mon + dt.timedelta(days=i)
        if w == 1:
            # Mo 14.12. Ruhetag, Sa 19.12. frei; FTP-Test schon am So 13.12. erledigt
            yield w, "R2", mon - dt.timedelta(days=1), "✓ FTP-Test erledigt: 211 W → FTP 200 W", FTP_DONE, 4
            yield w, "L3", d(1), "L3 Lockerer Lauf (40–50 min)", L3_TXT, 5
            yield w, "K", d(1), "K Kraft und Mobility (25–35 min)", K_TXT, 6
            yield w, "L2", d(2), "✓ Lauftest erledigt: 4:28/km, LTHR 193", RUN_DONE, 3
            yield w, "R1", d(3), "R1 Rad locker 115–135 W (75–90 min)", R1_TXT.format(x="75–90 min, nach dem Lauftest am unteren Ende (115–135 W)"), 2
            yield w, "R3", d(4), "R3 Rad locker + Koppellauf (60+15 min)", R3_TXT, 7
            yield w, "L1", d(6), f"L1 Langer Lauf {l1}", L1_TXT, 1
        elif w == 2:
            # 23.12. umgebaut: Laufwoche ruhig, keine schnellen Läufe/Steigerungen, Reize aufs Rad
            yield w, "K", d(0), "K Kraft und Mobility (25–35 min)", K_TXT, 6
            yield w, "R2", d(1), "✓ R2 Sweet Spot 3×10 min erledigt", "Gefahren 22.12.: Intervalle ca. 185–190 W, Puls bis 178. FTP 200 W passt.", 4
            yield w, "L3", d(2), "✓ L3 Lockerer Lauf 8,8 km erledigt", "Gelaufen 23.12.: 8,8 km, 5:46/km, Puls Ø 158.", 5
            yield w, "L2", d(3), "Laufpause, optional Rad locker 30–40 min", "Kein Lauf. Optional 30–40 min MyWhoosh 110–130 W, Trittfrequenz 92–98.", 6
            yield w, "R3", d(4), "R3 Rad Tempo 3×10 min 160–170 W (70 min)", "15 min einfahren, 3×10 min Tempo 160–170 W, 5 min locker dazwischen, 10 min ausfahren. Trittfrequenz 92–98. Kein Koppellauf.", 3
            yield w, "R1", d(5), f"R1 Rad lang: {r1}", R1_TXT.format(x=r1), 2
            yield w, "L1", d(6), "L1 Lockerer Lauf 8–10 km (oder Rad Z2)", "Nur wenn morgens beide Füße ruhig sind: 8–10 km locker, Puls 140–155, keine Steigerungen. Sonst 60–90 min Rad Z2 (112–150 W).", 1
        else:
            yield w, "K", d(0), "K Kraft und Mobility (25–35 min)", K_TXT, 6
            if r2 is None:
                yield w, "R2", d(1), "FTP-Retest MyWhoosh (60 min)", FTP_TXT, 4
            else:
                yield w, "R2", d(1), f"R2 Rad Qualität: {r2}", R2_TXT.format(x=r2), 4
            yield w, "L3", d(2), "L3 Lockerer Lauf (45–60 min)", L3_TXT, 5
            yield w, "L2", d(3), f"L2 Lauf: {l2}", L2_TXT.format(x=l2), 3
            yield w, "R3", d(4), "R3 Rad Z2 + Koppellauf (75+15 min)", R3_TXT, 7
            yield w, "R1", d(5), f"R1 Rad lang: {r1}", R1_TXT.format(x=r1), 2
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
