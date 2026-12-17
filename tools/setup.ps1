# setup.ps1 - one-time setup: Git, GitHub CLI, sign-in, and the public learning repo.
# The Python pad app commits to this repo itself once installed.
# Run from the folder holding setup.ps1:
#   Set-ExecutionPolicy -Scope Process Bypass -Force; .\setup.ps1
# Optional: .\setup.ps1 -RepoName my-repo-name

param(
    [string]$RepoName = "cs-skillbuilder",
    [string]$CodeDir = (Join-Path $HOME "code")
)

$ErrorActionPreference = "Continue"   # native tools are checked by exit code below

function Step([string]$m) { Write-Host "`n== $m" -ForegroundColor Cyan }
function Ok([string]$m) { Write-Host "   $m" -ForegroundColor Green }
function Refresh-Path {
    $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")
}
function Need([string]$cmd, [string]$wingetId) {
    if (Get-Command $cmd -ErrorAction SilentlyContinue) { Ok "$cmd already installed"; return }
    Write-Host "   Installing $wingetId..."
    winget install --id $wingetId -e --source winget --accept-package-agreements --accept-source-agreements
    Refresh-Path
    if (-not (Get-Command $cmd -ErrorAction SilentlyContinue)) { throw "$cmd still not found after install. Close PowerShell, open a new one, and run setup again." }
    Ok "$cmd installed"
}

Step "1. Git and GitHub CLI"
Need "git" "Git.Git"
Need "gh" "GitHub.cli"

Step "2. Sign in to GitHub"
& gh auth status 2>$null | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Host "   A browser window will open. Sign in and approve the GitHub CLI."
    gh auth login --web --git-protocol https --hostname github.com
    if ($LASTEXITCODE -ne 0) { throw "GitHub sign-in did not finish." }
}
gh auth setup-git | Out-Null
$login = "$(gh api user --jq .login)".Trim()
$uid = "$(gh api user --jq .id)".Trim()
$name = "$(gh api user --jq '.name // empty')".Trim()
if (-not $login -or -not $uid) { throw "Could not read your GitHub account. Run setup again." }
if (-not $name) { $name = $login }
Ok "Signed in as $login"

Step "3. Git identity"
git config --global user.name $name
git config --global user.email "$uid+$login@users.noreply.github.com"
git config --global init.defaultBranch main
git config --global core.autocrlf true
Ok "Commits will show as $name, with your private GitHub no-reply email"

Step "4. Create the public repo"
& gh repo view "$login/$RepoName" 2>$null | Out-Null
if ($LASTEXITCODE -ne 0) {
    gh repo create $RepoName --public --description "Computer science practiced by hand: data structures and algorithms, system design, and machine learning, with every attempt logged."
    if ($LASTEXITCODE -ne 0) { throw "Could not create the repo." }
    Ok "Created github.com/$login/$RepoName"
} else { Ok "github.com/$login/$RepoName already exists" }
gh repo edit "$login/$RepoName" --delete-branch-on-merge=false | Out-Null
Ok "Topic branches are kept after merging"

Step "5. Clone it"
New-Item -ItemType Directory -Force -Path $CodeDir -ErrorAction Stop | Out-Null
$repo = Join-Path $CodeDir $RepoName
if (-not (Test-Path (Join-Path $repo ".git"))) {
    git clone "https://github.com/$login/$RepoName.git" $repo 2>&1 | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "Clone failed." }
}
Ok $repo

Step "6. First commit on main"
& git -C $repo rev-parse --verify HEAD 2>$null | Out-Null
$isEmpty = ($LASTEXITCODE -ne 0)
if ($isEmpty) {
@"
__pycache__/
*.pyc
.venv/
venv/
.vscode/
.idea/
.DS_Store
Thumbs.db
"@ | Set-Content -Path (Join-Path $repo ".gitignore") -Encoding UTF8

@"
# $RepoName

Computer science fundamentals, practiced by hand. It starts with data structures and algorithms, one pattern at a time, and grows into system design and machine learning. Every solution here was typed out and debugged by me, and every file keeps the record of how it got there.

## How each solution is laid out

Each file opens with three comment lines: the problem, the approach, and the time and space complexity. The code follows, and the file ends with an **attempt log**, a dated list of each checkpoint: what broke, what I changed, and any question I asked a tutor along the way. I use Claude as a tutor for hints, and every hint I asked for is in the log, so you can see exactly where I needed help.

The commit history tells the same story. Each commit is one checkpoint, and the commit message is my note on that step, so the history of any file shows the wrong turns as well as the fix.

## Layout

- ``dsa/01-hashing/``, ``dsa/02-two-pointers/``, and so on: data structures and algorithms, one folder per pattern, in the order I worked them
- ``system-design/``: design write-ups, added when I get there
- ``ml/``: machine learning and LLM work, added when I get there
- ``tools/setup.ps1``: the Windows setup script for this workflow

Each topic is worked on its own branch (for example ``dsa/01-hashing``), and each study session is merged into main as a pull request.

## Using this for yourself

You're welcome to use the problems, the layout, or the workflow.

1. **Fork or copy the layout.** Start your own repo with a folder per topic and the same three-line header in each file.
2. **Set up git the same way (Windows).** ``tools/setup.ps1`` installs Git and the GitHub CLI, signs you in, and creates a public repo under your account:
   ``````powershell
   Set-ExecutionPolicy -Scope Process Bypass -Force; .\tools\setup.ps1 -RepoName your-repo-name
   ``````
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
"@ | Set-Content -Path (Join-Path $repo "README.md") -Encoding UTF8

    $year = (Get-Date).Year
@"
MIT License

Copyright (c) $year $name

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"@ | Set-Content -Path (Join-Path $repo "LICENSE") -Encoding UTF8
    New-Item -ItemType Directory -Force -Path (Join-Path $repo "tools") | Out-Null
    Copy-Item $PSCommandPath (Join-Path $repo "tools\setup.ps1") -Force

    git -C $repo checkout -B main 2>&1 | Out-Null
    git -C $repo add -A
    git -C $repo commit -m "Set up repo: README, license, setup script" | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "First commit failed." }
    git -C $repo push -u origin main 2>&1 | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "Push to main failed." }
    Ok "Pushed README, LICENSE, .gitignore and tools/setup.ps1 to main"
} else { Ok "Repo already has commits; left it as is" }

Write-Host "`nDone. Repo: https://github.com/$login/$RepoName" -ForegroundColor Green
Write-Host "Quit the Claude desktop app completely (tray icon > Quit) and reopen it, so it can find git and gh."
if ($repo -ne (Join-Path $HOME "code\cs-skillbuilder")) { Write-Host "In the pad app, click Repo and set the folder to: $repo" -ForegroundColor Yellow }
