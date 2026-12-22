# Handoff: Interview Cake trainer

Read this first when picking up the trainer in a new chat or a Claude Code session.

## Where it stands (December 22, 2026)

- All 33 Interview Cake problems are done: statement, tests, reference solution, full lesson, question-first hints, flashcards, and one to three visualization scenarios each, plus a primer for each pattern.
- `python build\build.py` passes for every problem (answers pass, empty starters fail, every highlighted line resolves). The headless-browser test (`tests/e2e.mjs`) passed for all 33 problems and 374 frames.
- The trainer lives on the `trainer/interview-cake` branch of cs-skillbuilder, in `trainer/`. It hasn't been merged into `main`.
- Not yet tried on Windows: `tools/install.ps1`, `tools/serve.ps1` and `tools/get-runtime.ps1` were written without a PowerShell to run them on. If one fails, the error message is the place to start.

## How the pieces fit

- `content/pNN_*.py` is the only place problems are written. Each file has a `MODULE` dict (id, title, folder, pattern lesson, cards, optional `primer_viz`) and a `PROBLEMS` list built with `problem()` from `build/iclib.py`.
- A visualization is a tracer function that runs the algorithm and calls `Viz.frame(caption, *panels, at="substring of a solution line")`. The build turns `at` into a line number and fails if the substring isn't in the solution.
- `build/build.py` writes `app/course/*.json` (the CS Skillbuilder module format plus extra fields) and `practice/` (git-ignored starter and answer files).
- `app/app.js` is the UI; `app/viz.js` draws the panels and the step player; `app/runner.js` and `app/cm/` are copied unchanged from the CS Skillbuilder app.

## Conventions

- Lessons follow the same sections in the same order: the problem in plain words, work an example by hand, brute force, why that's slow, the key insight, the better way step by step, `[[watch]]`, how fast is it, common mistakes, edge cases.
- Hints are `(question, answer)` pairs, four per problem, from a gentle nudge to nearly the whole approach.
- Write content in plain, flowing sentences, and state points directly instead of contrasting them with what they aren't.
- Commits carry no generated-by or co-author trailers.
- Work one piece at a time; don't run several agents in parallel.

## Good next steps

1. Run `install.ps1` on the laptop and fix anything Windows-specific.
2. Work the problems; when a lesson or hint doesn't land, edit its `content/` file and rebuild.
3. Merge into the CS Skillbuilder app (see "Merging into the CS Skillbuilder app" in `README.md`).
4. Heaps (pattern 07) has no Interview Cake problems; new problems for it would go in a `content/p07_heaps.py`.
