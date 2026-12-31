# From an article to a scored attempt

## Evidence
The Guardian section archive supplies up to four unique article links per section. Sport and football map to sports, film and music to entertainment, business, politics and technology to current affairs, and science to other. This is a section heuristic. Cross-topic stories can be ambiguous. A canonical URL match and an offset-aware article:published_time converted to UTC are required. Redirects and unverified pages are skipped. Four workers use connection and read timeouts with one retry for transient failures.

The title is the headline. Each local article carries the body, ID, topic, timestamp and retrieval time. URL manifests store hashes over the article excluding retrieval time. Their aggregate hash is in the run log. These detect drift against a trusted manifest. They cannot independently authenticate a replaced manifest. The live publishing site is the trust source. HTML extraction can omit paragraphs or retain boilerplate.

## Search
Candidate records retain source, evidence, title visibility and quality. Capitalized terms of 3-9 ASCII letters are filtered for common words, repeated mentions for body details, and answer leakage. The best occurrence wins per spelling. The first word is horizontal on one of four rows. Each subsequent word must match an occupied letter in the unused direction. A two-bit axis mask rejects overwrites. Free cells must have empty perpendicular neighbours and both endpoints need space. This protects maximal runs.

At each depth, the proportional headline goal determines which visibility class comes first. Less represented topics win within a class, then quality and seeded tie order. Eight different URLs are required. A solution is ranked by deviation from goal, topic diversity, crossings, quality and bounding area, in that order. The search stops at 3,500 recursive nodes or 24 solutions. With branching factor b, exhaustive work grows as O(b^8) plus per-node ranking and placement checks. The cap and restricted first placements can miss valid grids. An exhausted search raises an error. No validity test is relaxed.

## Information boundary
The trusted scorer creates a fresh tuple of strings and frozen public clue objects per play. Only id, direction, length, clue and permitted news strings reach guess(). The function has no retrieval, memory, answer mapping or completed grid. This is an in-process data boundary, not an OS security sandbox. A clue may quote one masked sentence as part of the public question. The reader cannot retrieve the rest of an off-topic story.

Matching counts overlap within five tokens on either side of a gap, requiring two context matches. Correct relative positions add 5, 4, 3, 2 or 1 points by distance. First maximum wins. No qualifying word means an empty guess. The scorer works in row-major start order, across before down on ties. Exact uppercase matches reset the streak. Other guesses increment it. Reaching 3, 4 or 6 ends play even on attempt eight. Missing attempts are absent from per-word outcomes.

## Independent checks
The original sample passes despite example.com URLs. The PDF explicitly describes fictional news. The checker requires 9 rows of 9 uppercase letters or blocks, exactly eight distinct IDs and answers, maximal runs matching direction, one-based starts and numbering, orthogonal connectivity, and at least three letters. A shared start gets one number. It checks a parseable date, nonempty ID, four allowed topics, normalized clue leakage, http prefix, matching dates, one play per persona, known word IDs, streaks, give-up state and distinct solved count.

It does not enforce the final ID pattern, real sources, reader isolation, unseen dates, one attempt per word or complete play before the limit. The pipeline names final files, verifies article provenance, checks the split, scans runs independently by row and column, restores clue evidence, and replays scores. The JSON contains no internal features. See the separate logs for those.

## Feedback
Only observed scores enter the bounded update. Outcomes and streaks are diagnostic. Skipped clues never receive a wrong label. Signed gaps can cancel even when one persona struggles. Baseline scores never enter the update. More detail is in the [one-page rationale](rationale.md).
