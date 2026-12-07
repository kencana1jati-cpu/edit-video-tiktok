import json, re
d = json.load(open("data/transcript.json"))
W = [w for s in d["segments"] for w in s["words"]]
norm = lambda t: re.sub(r"[^\w]", "", t.lower())
def find(seq, after=0):
    seq = [norm(x) for x in seq.split()]
    for i in range(len(W) - len(seq) + 1):
        if W[i]["start"] >= after and all(norm(W[i+k]["word"]) == seq[k] for k in range(len(seq))):
            return {"start": W[i]["start"], "end": W[i+len(seq)-1]["end"], "words": " ".join(W[i+k]["word"] for k in range(len(seq)))}
    raise SystemExit("not found: " + " ".join(seq))
beaches = [("keluang","Bukit Keluang","Pantai Bukit Keluang","Besut"),("penarik","Penarik","Pantai Penarik","Setiu"),
           ("tokjembal","Tok Jembal","Pantai Tok Jembal","Kuala Nerus"),("batuburok","Batu Burok","Pantai Batu Burok","Kuala Terengganu"),
           ("kemasik","Kemasik","Pantai Kemasik","Kemaman")]
ords = ["pertama","kedua","ketiga","keempat","kelima"]
numbers = [dict(n=i+1, **find(o)) for i, o in enumerate(ords)]
cues = [dict(id=k, n=i+1, name=full, district=dist, **find(key)) for i,(k,key,full,dist) in enumerate(beaches)]
end_kemaman = find("Kemaman")["end"]
dur = 45.6
# scene n = from its ordinal word to the next ordinal (beach 5 ends at end of "Kemaman")
for i, c in enumerate(cues):
    c["sceneStart"] = numbers[i]["start"]
    c["sceneEnd"] = numbers[i+1]["start"] if i < 4 else round(end_kemaman + 0.2, 2)
out = {"fps": 30, "duration": dur, "hook": {"start": 0, "end": numbers[0]["start"]},
       "beaches": cues, "numbers": numbers, "hookNumbers": [dict(n=5, **find("5")), dict(n=5, **find("5", after=40))],
       "map": {"start": cues[-1]["sceneEnd"], "end": dur}}
json.dump(out, open("data/cues.json", "w"), ensure_ascii=False, indent=1)
for c in cues: print(f"#{c['n']} {c['words']:<14} {c['start']:6.2f}  scene {c['sceneStart']:.2f}-{c['sceneEnd']:.2f}  cards window {c['sceneEnd']-c['start']:.2f}s")
for n in out["numbers"]+out["hookNumbers"]: print(f"num {n['n']} '{n['words']}' {n['start']:.2f}-{n['end']:.2f}")
print("map", out["map"])
