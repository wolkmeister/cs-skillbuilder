# cs-skillbuilder

Computer science fundamentals, practiced by hand. It starts with data structures and algorithms, one pattern at a time, and grows into system design and machine learning. Every solution here was typed out and debugged by me, and every file keeps the record of how it got there.

## How each solution is laid out

Each file opens with three comment lines: the problem, the approach, and the time and space complexity. The code follows, and the file ends with an **attempt log**, a dated list of each checkpoint: what broke, what I changed, and any question I asked a tutor along the way. I use Claude as a tutor for hints, and every hint I asked for is in the log, so you can see exactly where I needed help.

The commit history tells the same story. Each commit is one checkpoint, and the commit message is my note on that step, so the history of any file shows the wrong turns as well as the fix.

## Layout

- `dsa/01-hashing/`, `dsa/02-two-pointers/`, and so on: data structures and algorithms, one folder per pattern, in the order I worked them
- `system-design/`: design write-ups, added when I get there
- `ml/`: machine learning and LLM work, added when I get there
- `tools/setup.ps1`: the Windows setup script for this workflow
- `trainer/`: the Interview Cake trainer, a study app with a full lesson, question-first hints and a step-by-step visualization for each of 33 Interview Cake problems (see `trainer/README.md`). Its reference solutions are lesson material written for the trainer; my own solutions stay in `dsa/`.

Each topic is worked on its own branch (for example `dsa/01-hashing`), and each study session is merged into main as a pull request.

## Using this for yourself

You're welcome to use the problems, the layout, or the workflow.

1. **Fork or copy the layout.** Start your own repo with a folder per topic and the same three-line header in each file.
2. **Set up git the same way (Windows).** `tools/setup.ps1` installs Git and the GitHub CLI, signs you in, and creates a public repo under your account:
   ```powershell
   Set-ExecutionPolicy -Scope Process Bypass -Force; .\tools\setup.ps1 -RepoName your-repo-name
   ```
3. **Keep an attempt log.** Commit your broken attempts along with the fix, with a short note on each. Reading your own wrong turns later is where most of the learning sticks.

Any editor works for writing the solutions. Try each problem yourself before reading mine.

## Progress

### Data structures and algorithms

| Pattern | Status |
|---|---|
| 01 Hashing | in progress |
| 02 Two pointers and sliding window | not started |
| 03 Stacks | not started |
| 04 Binary search | not started |
| 05 Linked lists | not started |
| 06 Trees | not started |
| 07 Heaps | not started |
| 08 Graphs | not started |
| 09 Backtracking | not started |
| 10 Dynamic programming | not started |
