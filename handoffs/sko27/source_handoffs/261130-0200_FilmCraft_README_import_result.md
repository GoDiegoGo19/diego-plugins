# SKO27 v003 -> FilmCraft (261130 02:00)

- Source: copy of `01_PROJECT/SKO27_BY_DAY_261128_R1_v003.prproj` (byte-identical; the original was not touched).
- Converter: `prproj_to_xmeml.py` in this folder, a 10-line wrapper around Diego's `prwrite` library (premiere-project-file-assembly plugin 2.4.1): `_load_project` -> `project_to_xmeml`. Output `SKO27_BY_DAY_261128_R1_v003_converted.xml`, plugin validator PASS (0 findings), counts equal to v003: 75 bins, 662 clips, 103 sequences, 662 files.
- FilmCraft: one `file.import` of that XML into a new project. 608 media linked, 0 offline, 23 s. Report: 55 overlapping clip items moved to a new track.
- Saved as a NEW file: `01_PROJECT/FILM CRAFT/261130-0200_SKO27_BY_DAY_R1_v003_FilmCraft.fcproj`.
- Check (`compare_fc2.py`): every clip's start and length compared to v003 within 1 frame. 100 of 103 sequences exact. The other 3 (DAY1_BE_BOLD_ASSEMBLY_v01, DAY2_BE_PREPARED_ASSEMBLY_v01, one of the two DAY3_BE_UNDENIABLE_ASSEMBLY_65s_FULL) are each missing one Premiere "Graphic" (Essential Graphics) item.
- NOT carried by the converter: effects. v003 has 29 Motion components (27 are the 106.72% scale on the 9 barred R1 clips), 13 transitions, 4 Lumetri, 4 Graphics. Audio levels not checked.
