import json
import sys
from fractions import Fraction
from pathlib import Path

def timeline(data):
    bpm, fps, beats, rate = [Fraction(str(v)) for v in (data["bpm"],data["fps"],data["beats"],data.get("rate",48000))]
    if min(bpm,fps,beats,rate) <= 0:
        raise ValueError("Positive tempo, frame rate, length and sample rate required")
    items = [(Fraction(str(b)),name) for b,name in data["cues"]]
    if not items or items[0][0] != 0:
        raise ValueError("First cue must start at beat 0")
    def point(b):
        t = b * 60 / bpm
        return {"beat":float(b),"frame":round(t*fps),"sample":round(t*rate),"seconds":float(t)}
    out = []
    for (a,name),(b,_) in zip(items,items[1:]+[(beats,None)]):
        start,end = point(a),point(b)
        if end["frame"] <= start["frame"] or not name:
            raise ValueError("Cue names and strictly increasing frame boundaries required")
        out.append({"name":name,"start":start,"end":end})
    return dict(data,segments=out,total=point(beats))

if __name__ == "__main__":
    result = timeline(json.loads(Path(sys.argv[1]).read_text()))
    Path(sys.argv[2]).write_text(json.dumps(result,ensure_ascii=False,indent=2))
