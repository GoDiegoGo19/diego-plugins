#!/usr/bin/env python3
"""size_audit.py — list every video clip in a Premiere .prproj whose media frame does not match its
sequence frame, with the Motion scale it carries now and the scale that would fill / fit the frame.

Reads only. Writes a TSV to stdout (or --out). Python 3.8+, standard library only.

    python3 size_audit.py PROJECT.prproj [--out sizes.tsv] [--all]

Columns: sequence, seq_w, seq_h, seq_fps, track, media_file, media_w, media_h, media_fps,
         scale_now (blank = default Motion, i.e. 100), keyframed, fill_scale, fit_scale, verdict
--all also lists clips whose media already matches the sequence.
"""
import argparse, csv, gzip, sys
import xml.etree.ElementTree as ET

TICKS = 254016000000  # Premiere ticks per second


def load(path):
    raw = open(path, "rb").read()
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    return ET.fromstring(raw)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prproj")
    ap.add_argument("--out")
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    root = load(a.prproj)
    by_id, by_uid = {}, {}
    for e in root:
        if "ObjectID" in e.attrib:
            by_id[e.attrib["ObjectID"]] = e
        if "ObjectUID" in e.attrib:
            by_uid[e.attrib["ObjectUID"]] = e

    def ref(x):
        if x is None:
            return None
        if "ObjectRef" in x.attrib:
            return by_id.get(x.attrib["ObjectRef"])
        if "ObjectURef" in x.attrib:
            return by_uid.get(x.attrib["ObjectURef"])
        return None

    def fps(t):
        try:
            return round(TICKS / int(t), 3)
        except (TypeError, ValueError, ZeroDivisionError):
            return ""

    def rect(s):
        p = [int(v) for v in (s or "0,0,0,0").split(",")]
        return p[2], p[3]

    def media(vi):
        sub = ref(vi.find(".//SubClip"))
        clip = ref(sub.find("Clip")) if sub is not None else None
        src = ref(clip.find(".//Source")) if clip is not None else None
        if src is None or src.tag != "VideoMediaSource":
            return None  # nested sequence, graphic, or generator
        med = ref(src.find(".//Media"))
        vs = ref(med.find("VideoStream")) if med is not None else None
        if vs is None:
            return None
        path = med.findtext("FilePath") or med.findtext("ActualMediaFilePath") or ""
        return rect(vs.findtext("FrameRect")), fps(vs.findtext("FrameRate")), path.replace("\\", "/").split("/")[-1]

    def motion(vi):
        chain = ref(vi.find(".//Components"))
        comps = chain.find(".//Components") if chain is not None else None
        for c in comps if comps is not None else []:
            f = ref(c)
            if f is not None and f.findtext(".//MatchName") == "AE.ADBE Motion":
                scale, anim = None, False
                for p in f.find(".//Params"):
                    pp = ref(p)
                    if pp is None:
                        continue
                    anim |= pp.findtext("IsTimeVarying") == "true"
                    if pp.findtext("ParameterID") == "2":
                        sk = (pp.findtext("StartKeyframe") or "").split(",")
                        scale = float(sk[1]) if len(sk) > 1 else None
                return scale, anim
        return None, False

    w = csv.writer(open(a.out, "w", newline="") if a.out else sys.stdout, delimiter="\t")
    w.writerow(["sequence", "seq_w", "seq_h", "seq_fps", "track", "media_file", "media_w", "media_h", "media_fps",
                "scale_now", "keyframed", "fill_scale", "fit_scale", "verdict"])
    n = 0
    for seq in root.iter("Sequence"):
        if "ObjectUID" not in seq.attrib:
            continue
        name = seq.findtext("Name")
        for tg in seq.iter("TrackGroup"):
            g = ref(tg.find("Second"))
            if g is None or g.tag != "VideoTrackGroup":
                continue
            sw, sh = rect(g.findtext(".//FrameRect"))
            sf = fps(g.findtext(".//FrameRate"))
            for t in g.iter("Track"):
                tr = ref(t)
                if tr is None or tr.tag != "VideoClipTrack":
                    continue
                items = tr.find(".//ClipItems/TrackItems")
                for it in items if items is not None else []:
                    vi = ref(it)
                    if vi is None or vi.tag != "VideoClipTrackItem":
                        continue
                    m = media(vi)
                    if m is None:
                        continue
                    (mw, mh), mf, fname = m
                    if (mw, mh) == (sw, sh) and not a.all:
                        continue
                    scale, anim = motion(vi)
                    fill = round(max(sw / mw, sh / mh) * 100, 2)
                    fit = round(min(sw / mw, sh / mh) * 100, 2)
                    now = scale if scale is not None else 100.0
                    if (mw, mh) == (sw, sh):
                        verdict = "matches"
                    elif anim:
                        verdict = "keyframed: check by eye"
                    elif abs(now - fill) < 0.05:
                        verdict = "fills"
                    elif now < fill:
                        verdict = "BARS (needs %.2f to fill)" % fill
                    else:
                        verdict = "over-filled (punched in past fill)"
                    w.writerow([name, sw, sh, sf, tr.findtext(".//Index") or "", fname, mw, mh, mf,
                                "" if scale is None else scale, "yes" if anim else "", fill, fit, verdict])
                    n += 1
    print("rows: %d" % n, file=sys.stderr)


if __name__ == "__main__":
    main()
