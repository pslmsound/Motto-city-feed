#!/usr/bin/env python3
"""Build feed.json for the Motto city calendar from a plain-text event list.

Input (stdin or file): one event per line, tab-separated:
    source<TAB>cal<TAB>start<TAB>end<TAB>title<TAB>venue
  source: bridgestone | mcc
  cal:    ent | conf
  start/end: YYYY-MM-DD (end may be blank)
Output: feed.json with stable ids (hash of source+title+start) so the calendar
never re-adds something a desk agent deleted.
"""
import sys, json, hashlib, re, datetime

NICK = {"blue jackets":"Blue Jackets","red wings":"Red Wings","golden knights":"Golden Knights","maple leafs":"Maple Leafs"}
def short_title(t):
    t = re.sub(r"\s+", " ", t).strip()
    m = re.match(r"(?i)nashville predators vs\.? (.+)", t)
    if m:
        opp = m.group(1).strip()
        low = opp.lower()
        for k, v in NICK.items():
            if low.endswith(k): return "Predators vs " + v
        return "Predators vs " + opp.split()[-1]
    # drop tour subtitles: "Pentatonix: Christmas In the City Tour" -> "Pentatonix"
    if ":" in t and not re.match(r"^\d", t):
        head, tail = t.split(":", 1)
        if re.search(r"(?i)tour|live|presented|series|'\d\d|world", tail): t = head.strip()
    return t

def etype(title, cal):
    l = title.lower()
    if cal == "conf": return "conf"
    if "predators vs" in l: return "hockey"
    if "titans vs" in l or "vanderbilt vs" in l and "football" in l: return "football"
    if "nashville sc" in l: return "soccer"
    if any(k in l for k in ["basketball","hoops","globetrotters","wwe","monster jam","comedy","dancing with the stars","invitational","doubleheader","pwhl","scott hamilton"]): return ""
    return "music"

def main():
    src = open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin
    events, seen = [], set()
    for line in src:
        if not line.strip() or line.startswith("#"): continue
        parts = [p.strip() for p in line.rstrip("\n").split("\t")]
        while len(parts) < 6: parts.append("")
        source, cal, start, end, title, venue = parts[:6]
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", start): continue
        title = short_title(title) if source == "bridgestone" else re.sub(r"\s+"," ",title).strip()
        key = f"{source}|{title.lower()}|{start}"
        if key in seen: continue
        seen.add(key)
        fid = "feed-" + source[:3] + "-" + hashlib.sha1(key.encode()).hexdigest()[:10]
        events.append({"id": fid, "cal": cal or ("conf" if source=="mcc" else "ent"), "title": title,
                       "start": start, "end": end or start, "venue": venue, "type": etype(title, cal), "source": source})
    events.sort(key=lambda e: (e["start"], e["title"]))
    out = {"generatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z"),
           "sources": sorted({e["source"] for e in events}), "events": events}
    json.dump(out, open("feed.json", "w"), indent=1)
    print(f"feed.json: {len(events)} events from {out['sources']}")

if __name__ == "__main__": main()
