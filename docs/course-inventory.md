# Local course inventory

Course: Einführung in die formale Logik I, Universität Zürich, HS 2026.
The PDFs are private local reference material, not website assets. They and
`course-materials/` are ignored by Git. Do not upload them with the site.

## Organization

| Local directory | Contents | PDF count |
| --- | --- | ---: |
| `course-materials/lectures/` | `lecture-01.pdf` through `lecture-11.pdf` | 11 |
| `course-materials/exercises/` | `exercise-01.pdf` through `exercise-11.pdf` | 11 |
| `course-materials/official-solutions/` | Solutions 02–11 | 10 |
| `course-materials/tutorials/` | Tutorials 01–10 and tutorial 09 supplementary valuation examples | 11 |
| `course-materials/student-submissions/` | Submitted/corrected work for exercises 02–10 | 9 |
| `course-materials/administrative/` | Student association presentation | 1 |

Names from the original cleanup are lowercase ASCII, hyphenated, and
zero-padded. The later solution 06 upload retains its supplied filename.
All retained PDF bytes are unchanged. Student submissions are **not**
authoritative solution keys.

The current inventory contains 53 PDFs, including the later solution 06 upload
at `course-materials/official-solutions/06 Musterloesung Logik I HS 26.pdf`.

## Cleanup results

- 72 original PDFs → 52 unique PDFs.
- Removed 20 SHA-256-identical duplicates: lecture slides 01–10, exercise sheets
  01–03 and 05–10, and one duplicate scan of corrected exercise 10.
- This saves 65,581,881 bytes (about 62.5 MiB).
- Removed eight macOS metadata files (`.DS_Store` and AppleDouble `._*` files).
- The two files formerly named only “Latin Square Enjoyers” are different:
  corrected exercises 04 and 05. Both were retained after visual identification.
- The hash-named scan is corrected exercise 10, not an official solution.
- `course-materials/cleanup-manifest.json` records every original PDF path,
  retained path, SHA-256, size, and duplicate decision. It is local and ignored
  because original filenames can contain personal information.

Original cleanup verification: all 72 original PDF hashes match their retained
destination; all 52 PDFs retained at that stage open successfully.

## Probably missing / worth checking

1. **Standalone official solution 01** is absent, but its solution content is
   present in `tutorials/tutorial-01.pdf` (from PDF p. 20). A separate file is
   optional, not missing answer content. Standalone solution 06 is now present;
   its content is also covered in `tutorials/tutorial-06.pdf` (solution section
   announced on PDF p. 2, worked tasks from p. 5).
2. **Tutorial 11 slides** are absent, if an eleventh session took place. The
   available tutorial series ends at session 10 on 08.12.2026. Do not infer a
   missing session just because there are eleven lectures/exercise sheets.
3. No clearly named **past exam** is present. A later content review found
   explicit exam guidance inside `lectures/lecture-11.pdf`, pp. 3–4:
   a 90-minute closed-book exam; single-choice, multiple-choice, and Kprim
   labels; full Kprim credit for no errors, half for one, zero for more; and
   a pass threshold of 60/100. This is not a complete topic-weighting or
   single/multiple-choice scoring specification. See `docs/exam-blueprint.md`.
   Exercise 11 is useful exam-style practice, not a verified past exam.
   Its introduction calls it the last exercise sheet, so exercise 12 is not
   an expected gap.

## Present as attachments or appendices

- Atomic/Boolean valuation handout: `exercises/exercise-05.pdf`, PDF p. 3.
- AL tableau handout: `exercises/exercise-08.pdf`, PDF pp. 2–4.
- Set-theory slides: `lectures/lecture-03.pdf`, appendix from PDF p. 20.
- Exam instructions: `lectures/lecture-11.pdf`, PDF pp. 3–4.

These do not need separate replacement files. There are no internal numbering
gaps in lectures 01–11, exercise sheets 01–11, or tutorial sessions 01–10.
Additional lectures cannot be inferred from the folder alone. Personal graded
submissions are inventoried privately, not in this public course-source report.
