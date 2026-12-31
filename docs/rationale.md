# Calibrating a news crossword
Satwik Sharma | AI Engineer Intern | dubdub

## What can the Creator control?
Every reader sees every headline. Only a specialist sees the corresponding article body. That makes the number of headline answers a useful difficulty control. I started with a preference for three of eight. After each round I summed the shortfalls below five and the excesses above six. A larger shortfall raises the preference by one, a larger excess lowers it by one and a tie leaves it alone. The bounds are zero and eight.

## Why explicit search and extractive clues?
Python, Requests and Beautiful Soup let me check the canonical URL and original UTC publication date. I mask a term in a headline or sentence, sometimes adding short headline cues. The checker can restore the term and find the evidence. I chose this over free-form model writing because invented details are hard to catch. A seeded search builds crossings, backtracks on conflicts and compares legal layouts. A separate scanner rebuilds the words and checks connectivity. Asking a language model for coordinates would still require these checks.

## What changed over five days?
The goal moved from three to four after July 1, stayed there for three rounds and rose to five after July 5. On July 2 the sports reader quit after solving one in the fixed run and solved five in the adaptive run. July 3 exposed a trade-off. Scores of seven, four and five produced equal pressure in both directions. The Creator held steady.

## How much evidence is there?
On July 1-5, 2024, fixed and adaptive runs shared snapshots, solver, seed and search bounds. Mean distance from the target fell from 0.87 to 0.33 words. In-range plays rose from 6 to 10 of 15. Give-ups fell from one to zero. Mean solves rose from 4.20 to 4.93. The final preference of five was first applied on held-out days. These are paired descriptive results from five days of one publisher. Development included reviewing training clues. A change in layout can also change attempt order.

## What a human would do differently
The solver matches nearby words in allowed text. It can recall a sentence exactly but lacks world knowledge and never revisits an answer with crossing letters. Some names are obscure. I would next compare against human solves, measure ambiguity and test whether paraphrased clues preserve the effect across publishers.
