#!/usr/bin/env python3
"""prproj -> FCP7 xmeml via Diego's prwrite library (premiere-project-file-assembly plugin). Read-only on the input."""
import sys, json
sys.path.insert(0, sys.argv[1])
from prwrite.cli import _load_project
from prwrite.export_xmeml import project_to_xmeml
src, out = sys.argv[2], sys.argv[3]
proj = _load_project(src)
xml = project_to_xmeml(proj)
open(out, "w", encoding="utf-8").write(xml)
seqs = proj.sequences if isinstance(proj.sequences, list) else list(proj.sequences.values())
items = sum(len(t.items) for s in seqs for t in list(getattr(s, "video_tracks", []) or []) + list(getattr(s, "audio_tracks", []) or []))
print(json.dumps({"sequences": len(seqs), "track_items": items, "master_clips": len(getattr(proj, "master_clips", {}) or {}), "xml_bytes": len(xml)}))
