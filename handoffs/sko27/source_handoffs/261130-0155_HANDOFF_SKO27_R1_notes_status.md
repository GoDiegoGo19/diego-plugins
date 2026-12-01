# SKO27 Round 1 notes: status and handoff (261130 01:55)

From the claude.ai session that read the Round 1 notes, pulled the replacements and built the R1 string-outs. This sits beside `261130-0146_HANDOFF_Premiere_to_FilmCraft.md`, which covers the move to FilmCraft. This file covers **what the client asked for and where each note stands**.

## The cuts under review
`07_REVIEW/261118_SNEAK_PEEKS`: `DAY1_BE_BOLD_SneapPeak_v01`, `DAY2_BE_PREPARED_SneakPeak_v01`, `DAY3_BE_UNDENIABLE_SneakPeak_01`. Reviewed on Wipster.

## Round 1 notes and status
Tracker: `10_DOCUMENTS/261124-0504_SKO27_openers_notes_R1.xlsx`, one row per note (ID, video, TC, reviewer, verbatim note) with a Status dropdown. **Action, Owner and Response columns are still empty, and every Status is Open**: fill them as notes close. Raw notes: `10_DOCUMENTS/261124-1259_wipster_notes_round1.md`. Visual page: the claude.ai artifact "SKO27 Round 1 Notes".

| ID | Who | TC | Note | Status |
|---|---|---|---|---|
| V1-N01 | MM (Matt Maggart, 261120) | global (left at 01:07:03 on Day 1, applies to all three) | Punch in on any shot with black bars | OPEN in Diego's cuts. Not yet measured: the exports still need watching and every barred shot logged with its timecode. The R1 replacement clips are already fixed (below). |
| V1-N02 | MH | 00:51:15 | Swap so this shot is a woman | Material pulled (20 clips); not cut in yet |
| V1-N03 | MH | 00:57:02 | Intermix men and women at the end | Same pool as N02; not cut in yet |
| V2-N01 | MH | 00:15:17 | More techy | 10 techy clips pulled; not cut in yet |
| V2-N02 | MH | 00:23:07 | Like the attached (robot car line, hard hats) | 10 assembly clips pulled; not cut in yet |
| V2-N03 | MH | 00:28:19 | Another type of shot (server rack ref) | 10 data-centre clips pulled; not cut in yet |
| V2-N04 | MH | 00:40:12 | Swap this shot | Techy pool covers it; not cut in yet |
| V3-N01 | MH | 00:06:17 | Factory or assembly line, and an airport | 30 clips pulled (assembly, factory wide, airport); not cut in yet |
| V3-N02 | MH | 00:59:13 | "Be Undeniable will show up when the VO says it, but I think we should add 'Built to Win' too" | OPEN: add a "Built to Win" title alongside the VO-timed Be Undeniable; nothing done |

## What was done (261128)
1. **Pull, through the v9 gate:** 80 Artgrid HD clips, closed with `RULE ZERO PASS | CLOSE PASS`.
   - Job folder: `02_SOURCE/261124_R1_REPLACEMENTS/`, holding the brief spec, the plan, `gate/` (log, worklist, manifest) and `ledger/` (one per day).
   - Clips: `02_SOURCE/261124_R1_REPLACEMENTS/clips/261124_ARTGRID/1305/`, named `DAYn_ACT1_<cell>_ARTGRID_<id>_<title>.mp4`.
   - Cells: D1-W01..20 = woman (Day 1 end); D2-A = assembly; D2-D = data centre; D2-T = techy; D3-A = assembly; D3-F = factory wide; D3-P = airport.
   - Ledger slips: D2-D10 (6601012) is a cable tunnel, not a "server aisle"; D3-P10 (6196805) is a distant runway, not a "jet bridge"; D1-W02 and W03 are logged under the wrong search words. The clips themselves are correct.
2. **Grades:** `10_DOCUMENTS/261128-1555_SKO27_R1_candidates.xlsx`, with A / B / C per clip (22 / 36 / 22), the note each answers, a reason, and a blank Use? column for Diego.
   - Graded by Claude from two stills per clip, at 25% and 70%.
   - C grades worth refilling first: the posed office shots, D2-D10, D3-P10 and D3-F07 (smoke stacks read as pollution).
3. **Premiere project:** `01_PROJECT/SKO27_BY_DAY_261128_R1_v003.prproj` is **the one to use**.
   - It is Diego's `SKO27_BY_DAY_261118_v04` with all his sequences, plus the 80 clips.
   - It adds 7 string-outs, one per note, in `01_SEQUENCES/261128_R1_STRINGOUTS_A_ON_V2`. **A-grade clips are on V2**, the rest on V1.
   - The 9 clips that are 1920x1012 (D1-W05, D2-A02, D2-A09, D2-D02, D2-T05, D2-T07, D3-A03, D3-A05, D3-P02) are scaled to **106.72%** (no bars) in all 27 places they appear.
   - Built with the premiere-project-file-assembly plugin (build plus revise), then a hand patch for scale: `11_CLAUDE_WORK/261128-1625_R1_ppf/`.
   - Not yet opened in Premiere. v002 is the same project without the scale; v04 is untouched.
4. **XML fallback:** `11_CLAUDE_WORK/261128-1605_R1_project/261128-1615_SKO27_R1_STRINGOUTS_bars_scaled.xml`, with the same string-outs plus an A-grade selects sequence, barred clips at 107%.
5. **Plugin patch note**, on GitHub main (Diego-work commit `57d1f7b`): `plugins/premiere-project-file-assembly/patch-notes/261128-1640_scale-op.md`. A proposed `scale` / `scale_all fit=fill` op, with Motion stored the way Diego's AIMS project stores it.
6. **Local watch engine:** read-shots ran on all 80 clips. Output: `11_CLAUDE_WORK/261128-1600_R1_read_shots/261124_ARTGRID_1305/` (`ledger.jsonl`, `sentences.md`).
   - Measured slots are filled.
   - 18 picture slots (subject, verb, mood, lighting style, production value and so on) are still unread: they need the vision lane. Diego says SmolVLM is installed and another session is debugging the plugin.

## Open, in order
1. Diego picks from the string-outs and the grades ledger, and cuts the swaps into Day 1, 2 and 3 at the note timecodes above.
2. **V1-N01 (Matt):** watch Diego's current cuts and log every shot with black bars (timecode plus clip), then punch in. Use the plugin's scale op once it exists, or the method in the patch note.
3. **V3-N02:** add "Built to Win".
4. Optional: 20 more clips to reach Diego's "100". That needs a second gate job (`init` with his number), aimed at refilling the C grades.
5. Mark the Status column in the R1 tracker as each note closes. Export for Wipster Round 2.

## Rules on this job (Diego's)
- Everything downloaded goes to IC_23, never Downloads; never rename clips; Artgrid only, HD only, no AI content.
- Stock pulls go through the v9 gate (`11_CLAUDE_WORK/tools/pull_v9/scripts/p00_pull_gate.py`), never outside it.
- Never write over Diego's project file: new `_vNNN` versions only.
- Heavy looking goes to the local watch engine, not Claude tokens. Long jobs run on the iMac as a `.command` opened from Finder.
- One sequence per called-out beat.
- Black-led casting, not exclusively. Judge shots on cinematic first, then dynamic, then story.

## Verified 261130 08:50 (each item checked on disk, not from memory)
- Gate: 80 LANDED (20 / 30 / 30), 80 files = 80 ledger rows, `CLOSE PASS` logged 261128 22:57 UTC. (`status` still says "running"; that is only its label after close.)
- v003: reads back with 103 sequences. Its 80 R1 media paths are all `/Volumes/IC_23/...` and all 80 files exist. 0 container paths left.
- v003 string-outs: all 80 clips present; V2 holds exactly the 22 A grades from the ledger; no A grade sits on V1.
- v003 scale: 27 Motion components at 106.72, on exactly the 9 barred clips. The 2 at 180 are Diego's own, from v04.
- v003 in 01_PROJECT is byte-identical to the copy in `261128-1625_R1_ppf/`. v04's checksum is unchanged.
- XML fallback: 8 sequences, 11 placements at 107, 0 container paths.
- Grades ledger: 80 rows, A 22 / B 36 / C 22.
- Patch note and script are on GitHub main (`57d1f7b`).
- Minor: in 3 string-outs (TECHY D2-T08/T09, FACTORY_WIDE D3-F02/F03, AIRPORT D3-P06/P07), two neighbouring clips touch by a sub-frame rounding at the same timecode. Harmless; nudge one frame if Premiere flags it.
- Pre-check copy of this file: `261130-0155_HANDOFF_SKO27_R1_notes_status_pre-check.md`.
