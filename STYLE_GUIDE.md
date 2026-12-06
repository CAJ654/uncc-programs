# Style Guide

Source of truth: the current UNC Charlotte Undergraduate Catalog, Academic Programs list
(https://charlotte.catalog.acalog.com/content.php?catoid=42&navoid=5403).

## 1. Note names
- A program note is named exactly as the catalog lists it, degree included:
  `Finance, Real Estate Concentration, B.S.B.A.` · `Accounting, B.S.` · `Civil Engineering, B.S.C.E.`
- Characters that can't go in Windows/Obsidian file names are replaced:

  | Catalog | Note name |
  |---|---|
  | `/` | ` & ` (`Finance/Accounting Joint` → `Finance & Accounting Joint`) |
  | `: ` | ` - ` (`3D Interdisciplinary Studies: Art in Space` → `3D Interdisciplinary Studies - Art in Space`) |
  | `’` (curly apostrophe) | `'` |

- No delivery markers such as `(Online)`. Online or on-campus goes in the note's content, not its name.
- Every note name is unique across the vault, because Obsidian resolves links by name.
- Known exception: the catalog lists `Computer Science, Human-Computer Interaction, B.A.` without the word
  "Concentration". The note is `Computer Science, Human-Computer Interaction Concentration, B.A.`

## 2. Parent notes, concentrations and tracks
- A major with concentrations has a **parent note** named `<Major>, <Degree>` (`Finance, B.S.B.A.`),
  even when the catalog lists only its concentrations.
- **Concentrations, licensure options and teaching options** that the catalog lists as programs keep
  their catalog name (`Mathematics, Teacher Licensure, B.A.`).
- A **track** is a choice students make inside a degree that the catalog doesn't list as a separate
  program. It's named `<Major>, <Track name> Track, <Degree>` (`Middle Grades Education, Mathematics Track, B.A.`).

## 3. Folders
```
Undergraduate Majors/
  <College name>/
    <Area> Majors Index.md
    <Standalone major>.md                         e.g. Accounting, B.S..md
    <Major> (<Degree>)/                           only for majors with concentrations or tracks
      <Major>, <Degree>.md                        parent note
      <Major>, <...> Concentration, <Degree>.md
```
- No degree-type folders (no `BSBA/`, `BA/`, `BS/`), and no folders inside major folders.
- A major folder always puts the degree in parentheses, `Finance (B.S.B.A.)`, because Windows folder
  names can't end in `.`
- Dual degrees are standalone notes in the college that offers them. To list one in another college's
  index too, add it to `CROSS_LIST` in `scripts/build_indexes.py`.

## 4. College indexes (`<Area> Majors Index.md`)
- Line 1: `[Undergraduate Degrees](<the college's page on academics.charlotte.edu>)`, then a blank line.
  This is the only line you write by hand. The script generates everything below it.
- Headings are the exact degree abbreviation (`B.A.`, `B.S.`, `B.S.B.A.`, `B.S.C.E.`, `B.S.N.` …), in
  alphabetical order, with `Dual Degree` last.
- Under each heading: one tab + `[[Note name]]` per major, alphabetical. Concentrations are indented
  two tabs and sorted alphabetically, followed by tracks (also alphabetical).
- Links are plain `[[Note name]]`, with no aliases and no `.md`.
- Tabs for indentation, LF line endings, UTF-8.

## 5. Main index (`Undergraduate Majors Index.md`)
Generated, never edited by hand. It has one `[[<Area> Majors Index|<College name>]]` line per college,
in alphabetical order, each followed by that college's index body indented one more tab.

## 6. Minors
`Undergraduate Minors/` follows the same rules, with these differences:
- Notes use the catalog's "Undergraduate Minors" list names, which end in `, Minor` (`Economics, Minor`).
  The one combined program keeps its full catalog name:
  `Film Studies, Minor; and Video Production, Undergraduate Certificate`.
- Each minor goes in the folder of the college that offers it. Minors have no concentrations, so there
  are no subfolders.
- College indexes are named `<Area> Minors Index.md`. Their first line is
  `[Undergraduate Minors](<the college's page on academics.charlotte.edu>)`, and everything is under a
  single `Minor` heading.
- `Undergraduate Minors Index.md` is generated the same way as the majors main index.

## 7. Adding or changing a program
1. Create or rename the note following sections 1–3. When a major gains its first concentration, create
   its `<Major> (<Degree>)` folder and move the major's note into it.
2. Run `python scripts/build_indexes.py`. It rewrites every majors and minors index and exits with an error that
   names the problem if anything breaks these rules.
