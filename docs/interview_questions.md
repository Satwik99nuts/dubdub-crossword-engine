# Interview practice

1. **Why backtracking?** A legal crossing now can block the eighth answer. Recursion lets the search undo one decision and try the next placement.
2. **Why avoid generating the grid with an LLM?** Letter equality, endpoints and coordinates have precise tests. Enumerating placements exposes the failure and keeps runs reproducible.
3. **How do you guarantee connectivity?** Begin with one entry. Every later entry shares at least one existing letter. A separate flood fill checks that every occupied cell is reachable.
4. **How do you catch accidental words?** Reject side contact at newly occupied cells, enforce empty endpoints, then compare every maximal row and column run with the submitted metadata.
5. **How does the Creator learn?** A bounded integer controls preferred headline count. Signed gaps from observed scores change it by at most one per round. The search uses the new value during ordering and layout selection.
6. **Is this reinforcement learning?** I call it feedback control. There is an explicit adjustment rule, no learned value function and no trained neural weights.
7. **How is error calculated?** For score s use max(0, 5-s, s-6), then average across readers. For 7, 4 and 5 this gives 2/3. Opposing gaps cancel in the update but remain visible in the metric.
8. **How do you prevent answer leakage?** The solver receives only a frozen clue and filtered text. The scorer holds solutions and counts matches. Construction checks for direct leaks and rejects another entry’s answer as a visible word.
9. **Can the Player access a restricted story?** Its inputs contain only the headline outside the persona topic, plus public clues. It has no network or file calls. For adversarial third-party code I would isolate the process too.
10. **How do you verify authenticity?** Check a known publisher, canonical URL, original publication timestamp and matching evidence. The snapshot hash catches later changes. This establishes provenance, not the truth of every reported claim.
11. **How do you measure fairly?** Compare against the same initial policy held fixed on the same five snapshots. Keep the reader, seed and budgets identical. Do not use baseline outcomes for updates.
12. **What happens if the LLM fails?** The measured path has no LLM dependency. The optional local editor gets two attempts to return valid indices. Failure stops the experiment explicitly.
13. **What is the complexity?** With b plausible branches per level, eight levels can cost O(b^8) before pruning, plus per-node work. Search stops after 3,500 nodes or 24 solutions. The independent scanner visits the grid in linear time.
14. **How do you reproduce a result?** Restore the same cache, install pinned packages, leave the editor off, and run train. Compare JSON and hashes. Log timestamps change. Changed live articles can prevent exact replay.
15. **How is this different from a person?** A text matcher has excellent literal recall, little semantic understanding and no ability to reconsider an earlier answer after seeing a crossing.
16. **Why does a blank count as a miss?** It is an attempted clue with no supported guess. After a reader quits, untouched clues have no outcome recorded.
17. **What is a weakness of a single global goal?** It can hide opposing difficulties. On July 3 the sports and entertainment gaps canceled. A larger experiment could test topic-specific weights using per-clue results.
18. **What would you improve next?** Run blinded human playtests, test clue paraphrases for fidelity, and evaluate more dates and publishers. Record whether different attempt orders explain part of the gain.
