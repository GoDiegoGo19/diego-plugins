# Premiere → FilmCraft: why the sizing breaks, and what our project needs

261130 17:00 PT. For the next Claude session that moves Diego's SKO27 Premiere project into FilmCraft.
It is read-only research: nothing here changes a project file.

> **Corrections, 261130 21:30.** Read `../sko27/261130-2130_SKO27_LEDGER.md` alongside this one.
> - The job folder is now `/Volumes/IC_23/26_SKO_27/`.
> - The conversion was `prwrite.project_to_xmeml` → FCP7 XML → FilmCraft.
> - "Every pixel aspect ratio is square" below is wrong. It read the track items, not the media. 22 media items are tagged 16:15 or 6:5, and the FilmCraft session fixed them through Interpret Footage.
> - The FilmCraft session also found and fixed disabled clips, fake speeds, fades and audio. See the ledger, section 4.

**What this is based on:**
- FilmCraft source at `storytold/filmcraft` commit `431d5df` (261129), read directly. The importers are in `crates/interchange/src/`.
- The titles of FilmCraft's GitHub issues.
- A full parse of `SKO27_BY_DAY_261128_R1_v003.prproj`, as Premiere 26.0.1 saved it at 261130 10:16 PT.

**What it is not based on:**
- The FilmCraft session's own notes. I could not see which interchange format it used, or what it already fixed.
- The bodies of the FilmCraft issues. Only their titles were read.

## 1. The short version

FilmCraft cannot open a `.prproj`. Nothing in its source reads one, and issue #978 asking for it is still open. A Premiere timeline therefore reaches FilmCraft in one of four ways:
- FCP7 XML (`xmeml`)
- FCPXML
- OTIO
- a session rebuilding it through FilmCraft's CLI or MCP

Each route loses some sizing information. On top of that, our project barely stores any sizing for those routes to carry, because almost nothing in it is scaled:

| | Count |
|---|---|
| Sequences in v003 | 103 |
| Sequences at 1920×1080, 25 fps | 102 |
| Sequences at 1920×1080, 23.976 fps (`SKO27_DAY1_STRINGOUT_261117`) | 1 |
| Video clip placements | 5,600 |
| Placements whose media is **not** 1920×1080 | 948 |
| Of those, sitting at default Motion (100 %, no Motion component stored) | 919 |
| Placements with an explicit Motion component | 29: the 27 R1 blow-ups at 106.72 and Diego's two 180 % on a vertical clip |
| Scale-to-Frame or Set-to-Frame flags anywhere in the project | 0 |

So in Premiere and in FilmCraft alike, those 919 clips show black bars, or crop. They come out of Artlist and Artgrid at odd heights. Any difference you see between the two apps comes from the conversion route (section 3), not from the project.

## 2. Our project, broken down

`size_audit.py` (in this folder) produced this table. The fill % is the scale that removes the bars in a 1920×1080 sequence, `max(1920/w, 1080/h) × 100`.

| Media frame | Placements | Files | Sequences | Scale now | Fill to | Fit |
|---|---:|---:|---:|---|---:|---:|
| 1920×1012 | 677 | 70 | 102 | 100 (650), 106.72 (27, ours) | **106.72** | 100 |
| 1920×804 | 140 | 8 | 52 | 100 | **134.33** | 100 |
| 1080×1920 (vertical) | 37 | 8 | 18 | 100 (35), 180 (2, one keyframed) | **177.78** | 56.25 |
| 1920×900 | 17 | 1 | 17 | 100 | **120.00** | 100 |
| 1920×960 | 17 | 1 | 17 | 100 | **112.50** | 100 |
| 1920×680 | 16 | 1 | 16 | 100 | **158.82** | 100 |
| 1920×988 | 13 | 2 | 12 | 100 | **109.31** | 100 |
| 1920×692 | 3 | 1 | 3 | 100 | **156.07** | 100 |
| 1920×810 | 2 | 1 | 2 | 100 | **133.33** | 100 |
| 1920×1280 / 1318 / 1438 | 17 / 3 / 3 | 1 each | | 100 | 100 (already fills, crops top and bottom) | |
| 4096×2160 (the one 4K .mov) | 3 | 1 | 3 | 100 | **50.00** | 46.88 |

The script's verdicts:
- **BARS:** 893 placements across all 94 of Diego's own sequences.
- **Fills:** 50.
- **Over-filled:** 4. These are the 4K clip at 100 %, which shows a 2× punch-in, and the static 180 % vertical.
- **Keyframed:** 1. This is the 180 % vertical in `_DAY2_BE_PREPARED_ASSEMBLY_v01`. Check it by eye.

**Frame rates of the media inside the 25 fps sequences, by placement:**
- 25 fps: 4,109
- 23.976 fps: 547
- 29.97 fps: 408
- 24 fps: 290
- 30 fps: 188
- 50 fps: 58

Every pixel aspect ratio is square.

## 3. The gotchas, by route

### FCP7 XML (Premiere: File → Export → Final Cut Pro XML), the likeliest route

These come from reading `crates/interchange/src/fcp7.rs`:
1. **Scale-to-Frame is never set.** `scale_to_frame` stays false on every clip. A Premiere clip that relied on Scale-to-Frame or Set-to-Frame arrives at its native size. Our project has none, so this does not bite here, but it will on other projects.
2. **Basic Motion scale, center, anchor, rotation and anti-flicker are read with their keyframes.** So the 27 R1 clips at 106.72 and the two 180 % clips carry across, *if* Premiere wrote them into the XML.
3. **Crop is not part of Basic Motion.** It only survives if FilmCraft finds an effect with a matching id or name. Otherwise the report says "effect … is not supported and was skipped". Check the import report for that line.
4. **Non-square media frames.** Issue #551 (anamorphic shown squeezed) is closed. Nothing in our project is non-square.
5. **Offline at import:** a clip whose file cannot be found is built as a placeholder **the size of the sequence**, at the sequence frame rate (`offline_media()`). If you import while the paths are wrong, then relink to the real 1920×1012 files, the clip's sizing was set against 1920×1080. Issue #2267, "Offline placeholders allocate from source dimensions", is open on this. The project was just collected into `01_PROJECT/Copied_SKO27_BY_DAY_261128_R1_v003/`, so the paths have moved. **Relink before importing, or import from the copy's own XML.**
6. **Nested sequences:** Premiere writes nested clips with center −0.5/−0.5, and FilmCraft puts them at the top-left corner (#1562, open).
7. **Frame rate:** source in/out use `pproTicksIn` and `pproTicksOut` when they are present, so mixed-rate media in a 25 fps sequence keeps its tick-exact in and out points. If those ticks are missing, the conversion uses the clip's own `<rate>`.
8. **Sequence frame size:** this is read from the sequence's own `<format>`. If that is missing, it falls back to 1920×1080.

### FCPXML

- **`adjust-conform type="fill"` is imported as fit**, with the warning "fill is not supported; the clip was fitted to the frame instead" (#2218 is closed; see #2300 for the warning). No adjust-conform at all means fit.
- **Exporting FCPXML from FilmCraft:** the scale ignores the default fit conform, and the anchor is measured from the sequence centre, so Final Cut shows the clips 2× and off-centre (#2639, open).

### OTIO

- The sequence is created at 1920×1080 whatever the source is (#3256, open). That is harmless here, but wrong for the 1080×1920 vertical work.

### Rebuilding through FilmCraft's CLI or MCP

- **`sequence.inspect` does not report the per-clip `scaleToFrame`** (#2998, open), and it returns effect values as Rust debug strings rather than JSON (#2999). An agent therefore cannot confirm the conform from inspect; it has to read the Motion scale.
- **FilmCraft has no Fit or Fill command yet** (#1686, a feature request). Set the scale numerically from the table above.
- **Non-uniform Scale is soft** (#2848). Our project is uniform throughout, so stay uniform.

## 4. What to do in FilmCraft

1. **Run the audit and save its output:** `python3 size_audit.py <project.prproj> --out sizes.tsv`. It reads the `.prproj` only, and needs Python 3.8 with the standard library. Every BARS row gives the sequence, the file and the scale it needs.
2. **Import with every file online.** Relink first (gotcha 5), so each clip is sized against its real frame.
3. **For each BARS row, set Motion → Scale to `fill_scale`, uniform, with position centred.** In SKO27 that is mostly 106.72 (650 placements) and 134.33 (140).
4. **Leave these alone:**
   - the 27 R1 clips already at 106.72
   - the 1280, 1318 and 1438-tall clips, which already fill
   - the keyframed 180 % vertical, which is Diego's own framing
5. **Ask Diego about these, rather than filling them by default:**
   - **Verticals (1080×1920):** filling needs 177.78 %, which keeps only the middle 56 % of the frame's height. His one framing of a vertical is 180 % with the image moved down (position y 0.812).
   - **The 4K .mov:** at 100 % it shows a 2× punch-in. Filling the frame needs 50 %. Find out whether the punch-in was meant.
6. **After the import, read the FilmCraft import report** for "not supported and was skipped" and "imported offline". Each line is a clip that will look wrong.

## 5. Files

- `size_audit.py`: the audit described above. It reads only and writes nothing to the project.
- The private repo `Diego-work` has the same scale finding on the Premiere side: `plugins/premiere-project-file-assembly/patch-notes/261128-1640_scale-op.md`. That note explains how a `.prproj` stores Motion scale, and proposes a `scale_all fit=fill` op so this never has to be done by hand again.
