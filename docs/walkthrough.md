# Live demo guide

## Five minutes

| Time | English | Hinglish |
|---|---|---|
| 0–1 | Open a training puzzle. Show the nine rows and one source. | Ek din ki verified news se aath answers nikaalte hain. Har answer ka source yahin hai. |
| 1–2 | Trace a matching letter in src/crossword.py. | Naya word purane letter par cross karta hai. Fit nahi hua toh pichhla choice badalte hain. |
| 2–3 | Show view() in src/scorer.py and guess() in src/player.py. | Sabko headlines milti hain. Apne topic ki full story milti hai. Guess check karna scorer ka kaam hai. |
| 3–4 | Run python main.py train with the cache ready. Open logs/improvement.md. | Pehle round mein entertainment ne chaar solve kiye. Agli baar Creator ne ek aur headline prefer ki. |
| 4–5 | Compare the two July 2 plays and show the fixed policy. | Baseline mein sports reader ek par ruk gaya. Adaptive mein paanch hue. Paanch din ka result hai, future guarantee nahi. |

## Fifteen minutes

1. **0–2 minutes** — Open data/dates.json and the first training manifest. Explain why retrieval time cannot stand in for publication time. *Aaj download kiya hua article purana ho sakta hai. Isliye publisher ki original date check karte hain.*
2. **2–4 minutes** — Show one masked headline and one bracketed body clue. Restore the missing term and find the original sentence locally. *Square brackets mein headline se context milta hai. Blank bharne par original sentence milna chahiye.*
3. **4–7 minutes** — Draw CAT across and HAT down through A. Try HOT at the same spot and show why O conflicts. Explain the axis mask, neighbours and flood fill. *Har naya word existing grid ko touch karke seedha nahi lag sakta. Same letter par perpendicular crossing chahiye.*
4. **7–9 minutes** — Trace the scorer and the immutable clue fields. Run python -m pytest -q -k stops. *Do misses ke baad sahi answer se streak zero. Last attempt pe bhi limit hit hui toh gave_up true.*
5. **9–12 minutes** — Show the July 3 scores. Seven is one above, four is one below, five is in range. The mean error is two thirds but the goal stays fixed. *Dono taraf ka pressure equal hai. Average error zero nahi hai, bas policy change zero hai.*
6. **12–14 minutes** — Show training-2 and baseline-2 with identical snapshot hashes in the logs. Explain that grid order also changed. *Same news aur same reader use kiye. Result mein word selection aur attempt order dono ka effect ho sakta hai.*
7. **14–15 minutes** — Run python check_puzzle.py outputs/final/final-1.json and explain the pending day. *Format pass hone se article real prove nahi hota. Uske liye metadata aur sentence bhi match karte hain.*

## Before screen sharing

- Use Python 3.12 in the project environment. Confirm the private cache and checker are present.
- Open the generated comparison, one training JSON, the scorer and the grid search. Close unrelated tabs.
- Keep the original measured logs available. Use a separate working copy for experiments with a different model or dates.
- Practise explaining a failure, an empty guess, an unchanged policy and why one publisher limits the conclusion.
- Before submission, check all three IDs, the previous-day requirement, sources, validator output and repository access.
