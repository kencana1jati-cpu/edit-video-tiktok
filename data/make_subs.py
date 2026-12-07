# Build video/src/subs.json: two-tier subtitle phrases from transcript word timings.
import json, re
d = json.load(open("data/transcript.json"))
W = [w for s in d["segments"] for w in s["words"]]
clean = lambda t: re.sub(r"[.,!?]", "", t)
# (first word idx, last word idx, BIG keyword or None, idx of word that triggers BIG, style)
P = [
 (0, 3, "5 PANTAI", 0, "hook"), (4, 5, "KENA SINGGAH", 4, "hook"), (6, 10, "TERENGGANU", 10, "hook"),
 (11, 13, "PERTAMA", 13, "num"), (14, 17, "BUKIT KELUANG", 15, "name"), (18, 20, "TINGGI", 20, "key"), (21, 24, "TEBING BUKIT", 22, "key"),
 (25, 27, "KEDUA", 27, "num"), (28, 30, "PENARIK", 29, "name"), (31, 32, "PANJANG", 32, "key"), (33, 37, None, 0, "key"), (38, 40, "CELUP TEPUNG", 39, "key"),
 (41, 44, "KETIGA", 43, "num"), (45, 47, "TOK JEMBAL", 46, "name"), (48, 52, "KUALA NERUS", 51, "key"), (53, 57, "BATU-BATU", 56, "key"), (58, 60, None, 0, "key"), (61, 65, "MENARIK", 63, "key"),
 (66, 69, "KEEMPAT", 68, "num"), (70, 72, "BATU BUROK", 71, "name"), (73, 75, "KUALA TERENGGANU", 74, "key"), (76, 79, None, 0, "key"), (80, 82, "KOTA NGANU", 81, "key"),
 (83, 86, "TERAKHIR", 86, "num"), (87, 89, "KELIMA", 88, "num"), (90, 91, "KEMASIK", 91, "name"), (92, 95, "KEMAMAN", 95, "key"),
 (96, 102, None, 0, "out"),  # hidden under the map
 (103, 106, "TERENGGANU", 106, "out"), (107, 109, "SIF VIDEO NI", 107, "out"),
]
out = []
for k, (a, b, big, bi, style) in enumerate(P):
    start = W[a]["start"]
    nxt = W[P[k + 1][0]]["start"] if k + 1 < len(P) else 45.6
    end = min(nxt, W[b]["end"] + 0.6)
    out.append({"start": round(start, 3), "end": round(end, 3), "style": style,
                "words": [{"t": clean(W[i]["word"]), "s": W[i]["start"]} for i in range(a, b + 1)],
                "big": big, "bigAt": W[bi]["start"] if big else None})
json.dump(out, open("video/src/subs.json", "w"), ensure_ascii=False, indent=1)
for p in out: print(f"{p['start']:6.2f}-{p['end']:6.2f} [{p['style']:4}] {' '.join(w['t'] for w in p['words']):<35} {p['big'] or ''}")
