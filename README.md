# A news crossword that learns from its readers

Satwik Sharma • Python 3.12 • dubdub engineering assignment

The Creator builds eight connected answers on a 9×9 grid from one UTC news day. Three fixed readers attempt the same puzzle. Only the Creator changes between rounds. The aim is five or six correct answers per reader.

```mermaid
flowchart TD
    A[Guardian section archives] --> B[Verify original date and cache snapshot]
    B --> C[Rank named terms and mask evidence]
    C --> D[Search connected layouts]
    D --> E[Scorer holds private key]
    B --> F[Filtered news per reader]
    E -->|public clues| G[Stateless player]
    F --> G
    G -->|guesses| E
    E --> H[Validate grid, evidence and plays]
    H --> I[JSON puzzles and logs]
    H -->|training scores only| J[Adjust headline goal]
    J --> C
```

## Setup

Run from the repository root. The original private checker and sample belong beside main.py. They are present in the working directory and intentionally excluded from Git. A fresh clone needs the two original files from the assignment for official checks. Training and offline unit tests can run without them.

PowerShell on Windows

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\Activate.ps1
```

If activation is unavailable, replace python in the following commands with .\.venv\Scripts\python.exe.

Linux or macOS

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run

```sh
python check_puzzle.py sample_puzzle.json
python -m pytest -q
python main.py train
python main.py final
```

Train runs all five paired days from the initial policy and rewrites the training outputs, logs and frozen policy. Final uses the saved policy without updating it. There is no need to retrain before completing the third final. While any day is incomplete in UTC the command validates eligible files, prints pending dates and exits with status 1. A differing existing final is never overwritten.

For a January 3, 2027 submission run final on January 3 after 05:30 IST, when January 2 UTC is complete. Allow time for the archives to populate. The last date is tied to the planned submission day. If that day changes, reassess the date reservation before using these results.

```sh
python check_puzzle.py outputs/final/final-1.json
python check_puzzle.py outputs/final/final-2.json
python check_puzzle.py outputs/final/final-3.json
```

## Source and replay requirements

The June 29, 2024 development day and all experiment days are listed in [data/dates.json](data/dates.json). The first run needs network access to The Guardian. Only articles with canonical URLs, matching original UTC publication dates, and extractable bodies are accepted. The section determines the topic. Missing pages are skipped at collection. All three specialist categories must be present. Private full text lives in the ignored data/cache folder. Keep it for offline replay. The committed data/snapshots manifests contain URLs and content hashes only.

A fresh checkout tries to refetch the exact manifest. If the publisher edits or removes an article, replay stops. Retry transient failures or restore the original private cache locally. No silent substitution is made. The tests use synthetic reports for offline runs. The official compatibility test skips if the private checker is absent.

## Decisions

- **Creator** selects named terms, masks one word in a headline or article sentence and may add bracketed title keywords. The grid builder tries intersections recursively, rejecting conflicts, touching fragments and bad endpoints. A separate validator recovers maximal runs and checks connectedness and source evidence.
- **Player** ranks words of the required length by matching nearby tokens. Everyone reads headlines. Only sports, entertainment or current affairs specialists get full bodies for their own category. The trusted scorer alone compares guesses. Consecutive miss limits are 3, 4 and 6. Play is in grid numbering order, across first.
- **Adaptation** starts with a goal of three headline answers. If total shortfall below five exceeds excess above six, increase the goal by one. Reverse the change for the opposite result. Ties hold. Only scores drive updates. The grid may force a different count.
- **Model choice** uses deterministic extraction and lexical retrieval by default. No API key or paid service is needed. Leave CROSSWORD_MODEL unset to reproduce these results. An optional local editor in src/llm.py can select existing title terms via a local chat-completions server on port 11434. Set CROSSWORD_MODEL in the shell to the installed model name for a separate experiment. No .env file is loaded. The editor retries once, validates JSON indices and caches selections. Live model calls were not used or tested here. Do not change the model during a frozen run.

## Measured results

| July 2024 | Sports | Entertainment | Current affairs | Headline goal before → after |
|---|---:|---:|---:|---|
| 1 | 5 | 4 | 5 | 3 → 4 |
| 2 | 5 | 5 | 5 | 4 → 4 |
| 3 | 7 | 4 | 5 | 4 → 4 |
| 4 | 5 | 5 | 5 | 4 → 4 |
| 5 | 4 | 4 | 6 | 4 → 5 |

| Policy | Mean solved | Mean distance | In range | Gave up |
|---|---:|---:|---:|---:|
| Initial held fixed | 4.20 | 0.87 | 6/15 | 1/15 |
| Adaptive | 4.93 | 0.33 | 10/15 | 0/15 |

The July 10 and July 14 held-out puzzles each scored 6, 5 and 6. Both passed the original validator. January 2, 2027 is pending. Five days are too few to establish generalization. These readers can recall exact wording but do not reason like humans or exploit crossings. Some clues depend on obscure names. Source coverage and HTML extraction can vary.

## Where to look

- [Architecture and validator differences](docs/architecture.md) and [one-page rationale](docs/rationale.pdf)
- [Generated comparison](logs/improvement.md), [round records](logs/improvement.jsonl), [baseline](logs/baseline.jsonl) and [frozen configuration](logs/frozen.json)
- [Training puzzles](outputs/training), [baseline puzzles](outputs/baseline) and [held-out files](outputs/final)
- [Walkthrough](docs/walkthrough.md), [interview questions](docs/interview_questions.md) and [tests](tests/test_engine.py)
