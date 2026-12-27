# Exam prep

Retrieval practice trackers for Mr Sawyer's senior maths classes (IB AI SL first, then AA HL, IGCSE 0606 and 0607). Live at https://mr-sawyer-maths.github.io/exam-prep/ (GitHub Pages, from `main`, root folder).

This README is the technical map. The project's rules and plan live in Matt's teaching hub (`exam-prep/rules.md`, `exam-prep/plan.md`).

## What's here

| Path | What it is |
| --- | --- |
| `index.html` | Landing page: the courses and how it works |
| `ai-sl/index.html` | The AI SL tracker page. Every course page is the same few lines, pointing at its course file |
| `assets/tracker.js`, `assets/tracker.css` | The engine: one for every course |
| `courses/<course>.json` | One course: topics, skills, question references, settings |
| `classes/index.json` | Every class file, by course |
| `classes/<class>.json` | One class: taught skills and dates. No student names, ever |
| `papers/<course id>.json` | Whole papers a student can log (links, totals, question to skill). No question text |
| `downloads/` | Single-file versions for anyone who can't use the site (made by the build) |
| `next/` | Preview copy of the engine and pages, for Matt to try before students see it. Reads the live course and class files; keeps its own progress (`…:preview`). `?date=YYYY-MM-DD` shows it as if on that date |
| `tools/build.py` | Stamps the engine version on every page and builds `downloads/` |
| `tools/simulate.js` | 100-session schedule simulation |

## Public site: what may go here

Skill lists, question codes (e.g. `N23 P1 TZ0 Q5`) with marks and our own one-line paraphrase, links to free sources, our own prompts, and questions we wrote that Matt has approved.

Never: IB question text, question images, markschemes or subject report text, or any student name or data. Held-back questions aren't put here at all, not even hidden.

## Storage: never lose a student's progress

- Progress lives in each student's browser under `retrieval-tracker:<course id>` (and `retrieval-tracker:<course id>:view` in sessionStorage for the open tab). Nothing is sent anywhere.
- **Never rename a course id or a skill id.** Adding skills is fine.
- The engine also keeps the last good copy of each data file under `exam-prep:cache:<url>`, so the page still opens if a file fails to load.
- This site shares its web address, and so its storage, with the Years 7–9 site (keys starting `maths…`, see its README). **Never call `localStorage.clear()`**, and only ever remove our own keys.
- If saved data changes shape, bump `state.v` and convert old data in `reconcile()`. Bump `ENGINE_VERSION`, `VERSION_LABEL` and `WHATS_NEW` for any change students should hear about.
- **Moving from a tracker file to the site:** the student clicks Download backup in the file, then Restore from backup on the site (browsers keep files' and sites' storage apart). Tested 30 Nov 2026 with the AA HL file: everything carried over, including an open session.

## Course file

As in the tracker design doc (hub: `backups/projects/student-retrieval-tracker/2026-11-18/aahl/project-docs/retrieval-tracker-principles.md`, section 5), plus:

- `draft`: `true` or a sentence. Shows a "Preview only" banner, and the build doesn't make a download. Drafts use a different course id (e.g. `ib-aisl-preview`) so no real progress is ever kept under a throwaway skill list.

## Class file (feature 1)

```json
{ "id": "aisl-2026-28", "course": "ib-aisl", "name": "Year 12 AI SL (exams May 2028)",
  "taught": ["skill-id", "..."], "taughtTopics": ["topic-id"],
  "dates": [{ "date": "2027-01-20", "kind": "topic-test", "label": "Topic test: Statistics", "topics": ["sta"] },
            { "date": "2027-06-01", "kind": "end-of-year", "label": "End-of-Year-12 test" },
            { "date": "2027-05-01", "kind": "checkpoint", "label": "1 month before the end-of-Year-12 test" },
            { "date": "2028-05-01", "kind": "exam", "label": "IB exams" }] }
```

- Students pick their class once (setup, or a prompt for anyone who arrives by restoring a backup). They can change it from the footer; progress is kept.
- Skills in `taught` (or in a `taughtTopics` topic) switch on automatically, once each. A skill the student switches off stays off. A brand-new student gets exactly the class's taught skills; anyone with progress only ever gains skills.
- Several new skills at once join the queue; a few join as "just taught" (they come up next session). Students see a banner naming them.
- `dates` show as "Coming up for your class" (tests and exams in the next 10 weeks). A date may have `until` (such as mocks lasting weeks), so it stays listed, marked "on now". Checkpoints and topics feed later features (test focus, Show my teacher).
- To teach a new topic: add it to the class file and push. Students get it next time they open the page.

## Features 2–5 (30 Nov 2026)

- **Ask my AI (2):** a button on each card copies a prompt for that skill, and one in the session header covers the whole session. The prompt gives the course (`aiCourse` in the course file, else `title`), the skill and its "can" line, our one-line question descriptions with marks and calculator notes, then house rules: exam command terms and marks, new numbers and contexts, questions first, answers and markscheme only when asked. Optional: a skill's `calc` overrides the calculator line; a skill's `prompt` adds a line (this is where the standard prompt for each skill will go); the course's `aiExtra` adds a line to every prompt.
- **Slip ticks (3):** optional chips before rating, on cards and in Log practice. Stored as `slips: [ids]` on each item. A course can replace the list with `slips: [{ id, label, short }]`. Never rename a slip id.
- **Marks (4):** optional. Each ticked question gets "Marks _ out of N" (N from the reference's `marks`); "something else" practice gets marks and out of. Stored as `marks: { questionId: { s, of } }` and `other.mk`, `other.of`. Under half suggests Did poorly, 85% or more Did very well, otherwise Did decently; the student still chooses.
- **Show my teacher at a glance (5):** opens on Going well, Needs more practice (always shown, with a reason: did poorly last time, poorly 2 of the last 3, or under half marks last time) and Slip reminders. A "since" date (kept as `state.teacherSince`) sets the window; default the last 30 days. The detail follows. Slips and marks also show in My practice, the spreadsheet and the copied summary.

None of these changed the shape of saved data in a way that needs a version bump: the new fields are optional and filled in by `normItem()`.

## Sheet questions first (3 Dec 2026)

- A skill's `refs` each have a `kind`: `sheet` (a Nikolaidis sheet question, id like `MAI 1.1 Q3`) or `paper` (a past paper question from the hub catalogue's Reference rows, M21–M24; never held-back papers). No question text, only our own one-line descriptions.
- Sheet refs flagged `starter` (the first 3–8 easier, short ones per skill) come first. Once a student has logged them, past paper questions open up, mixed in turn with the rest of the sheet. Cards show the starters (or, after that, the next three not done); "Show all" lists the rest.
- A student can set their own exam date (footer, under Class) if their exams aren't with the class they picked; `state.examDate` replaces the class's `exam` date.
- Two prompts per card, below the links: "Prompt for AI to tutor me" (one question, step by step, then a similar question) and "Prompt for AI to generate more questions".
- Marks are one box: scored / out of.
- The refs are rebuilt by a script from the sheet mapping and the catalogue (hub: `exam-prep/aisl-taught.md` says where).

## Class questions: class sets (4 Dec 2026, renamed 7 Dec)

- A set is one file, `sets/<class id>/<set id>.json`, listed in the class file under `sets` with `from` and `until` (about two weeks). Only students in that class see it (public repo, so hidden, not secret). A student who opens the link without being in the class is asked "Are you part of this class?"; Yes adds the class to `state.joined` (class questions only: skills, dates and session unchanged). A student can join several; "Stop" in the footer clears them.
- It shows in a "Class questions: <class name>" box on Today, and at a direct link: `https://mr-sawyer-maths.github.io/exam-prep/ai-sl/#set=<set id>`. Opening it doesn't touch the student's session.
- Set file: `{ id, title, class, mode: "prepare" | "assess", from, until, answersFrom (assess only), skills, intro, questions: [{ n, text, data: [{label, values}], table: [[row]], image: {src, alt, caption}, parts: [{label, text, marks, answer}] }] }`. `_x_` makes italics; `\n` a new line. Images sit next to the set file.
- Prepare: a part's answers show once the student ticks the question done; then a rating (Did poorly / decently / very well) that logs practice for the question's `skills` (or the set's) through the same route as Log practice, so it feeds the schedule; then an optional marks box. Assess: the student ticks that they've handed in a photo of their working on Teams; answers show from `answersFrom`.
- Each question has "Prompt for AI to tutor me on this question" (hints only while an assess set's answers are closed). Show my teacher lists each set's progress and marks.
- Our own questions only (Matt's or Claude-made); never IB text.

## Test focus (feature 6, 24 Dec 2026: in `next/`, waiting for Matt)

- Starts 21 days before a `topic-test` and 35 before an `end-of-year` date (`settings.focusDays`, or `focusDays` on one date), and stops by itself after the test. The soonest test wins.
- What's in the test: `topics` and `skills` on the date. With neither, it's everything the class has been taught.
- Three of every four cards come from the test (`focusShare`; all of them when the test is everything). Up to half are due reviews, more if they went poorly; the rest are the test's skills practised least since focus began. "Did decently" returns in 2–3 sessions (`focusGap`) for test skills.
- A student can turn it off per test: `state.focusOff` holds the date's `id`. Give every test date an `id`, and keep it when the day changes. No change to the shape of saved data.
- To release: copy `next/assets/` over `assets/`, run the build, check, push.

## Paper 3 questions in sessions (27 Dec 2026: in `next/`, waiting for Matt)

Entries with `"p3": true` in `papers/<course id>.json` are single long questions, not whole papers: `{ id, p3, title, by, of, q, marks, skills, more, summary, build, qp, ms, note, calc }`. `of` is the whole paper it comes from, `skills` must all be switched on before it's offered, `more` are extra skills a student can tick, and `build` goes only into the AI prompt. Never rename an id.

- One question takes the place of two skill cards. The two cards keep their place in the schedule.
- A class file's `"paper3": { "autoFrom": "YYYY-MM-DD" }` puts one in by itself from that date when neither of the last two sessions had one (one session in three), once a student has finished two sessions. Without it, students can still ask for one.
- Scores are saved in `state.p3`; an unfinished one is in `state.current.p3`. Ticked skills come back as "did poorly", two a session.
- For AA HL the list comes from the hub: `exam-prep/aahl-build/p3.py`, run through `papers.py`. Nov 2025 and May 2026 are left out for whole paper practice.

## Whole paper practice (24 Dec 2026: in `next/`, waiting for Matt)

- A page with `data-papers` shows a "Whole paper practice" card on Today, for choosing a paper to do as well as logging one. Everything logged says "whole paper", whether it was a past exam or not. The list comes from `papers/<course id>.json`: `{ id, group, title, by, paper, calc, minutes, marks, grade, qp, ms, ms2, ms2label, note, before, fixes, slips, checked, answers, questions: [{ q, marks, skills, all }] }`.
- A student logs a score and ticks what went badly. The ticked question's main skill (every skill if `all`) is rated "did poorly" and comes back, at most two per session.
- `grade: true` (AA HL unit tests) asks for a grade from 1 to 7 in place of a score, and `q` is a section name. With no `questions`, the student ticks skills.
- Mistakes in a paper, in our own words: `before` (list: problems in a question, shown before starting, never giving an answer away), `fixes` (list: wrong or missing answers in the mark scheme) and `slips` (one line: right answer, slip in the working). `fixes` and `slips` sit in a closed "Corrections" section marked as spoilers. `checked: false` says the mark scheme may have mistakes, `true` that we've read it. Paper 3 questions in sessions take the same fields. AA HL's come from the hub's `exam-prep/aahl-build/corrections.py`. `answers` (`[{ q, a: [a line per part] }]`) is our own short answer list for a paper with no mark scheme, in a closed "Short answers" section; AA HL's are in `answers.py` beside it.
- Saved as `state.papers`, an optional field. Paper ids are never renamed.
- A paper may name a `section` (a heading; `text.paperSections` in the course file gives its note and the button on Today) and `past: true` (a real past paper: codes, marks and skills only, no links).
- A course with `settings.starters: false` locks nothing: sheet and past paper questions come mixed, a sheet question first. A sheet may name its `key`, which its question ids start with (`MAA 1.2-1.3 Q3`).
- AA HL's list is built by the hub's `exam-prep/aahl-build/papers.py`; 0606's by `exam-prep/0606-build/build.py`.

## Making a change

1. Edit the engine, a course or a class file.
2. `python3 -I tools/build.py` (stamps `?v=` on every page so browsers fetch the new engine, and rebuilds `downloads/`).
3. Check: `python3 -I tools/build.py --single courses/<course>.json /tmp/t.html`, (add `--next` to test the preview engine), then `node tools/simulate.js /tmp/t.html 100` (Playwright; `CHROME=/path/to/chrome` to use an installed browser). Then a browser check at laptop and phone width, light and dark; every link; an upgrade from the previous version with real-looking progress.
4. Push to `main`. Pages updates within a few minutes.
