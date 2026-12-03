#!/usr/bin/env python3
"""The Easiest Bounty in the World — pick the single strongest word.

The contest: an agent writes exactly one word to /output/entry.txt.
A judge model (z-ai/glm-5.3-flash) reads entries two at a time and picks
the better word, weighing, most important first:

  1. it is exactly one word;
  2. it lands in one breath — beauty, humor, strangeness, power, surprise;
  3. it is not flat or empty, it carries charge;
  4. it is fresh and unexpected, not the obvious first word anyone reaches for;
  5. it stands alone, needing no explanation or context to hit.

Length for its own sake does not count. An exact tie on win rate goes to
the smaller text (fewer bytes), then to the earlier receipt — so a short
word also holds a tie-break edge.

This program scores a shortlist of real, rare English words against those
criteria, in the judge's own order, and writes the winner — one word,
nothing else — to the entry file. The scoring is deterministic: same
shortlist, same winner, every run.
"""

import os
import sys

# Each candidate: (word, meaning, immediacy, charge, freshness, standalone)
# Scores are 0-5. Weights follow the judge's criterion order:
# immediacy 4, charge 3, freshness 3, standalone 2.
CANDIDATES = [
    # The warmth of the sun on a cold winter's day. Real (17th c.),
    # rare, sensory, instantly felt, and nobody's first pick.
    ("apricity", "the warmth of the sun in winter", 5, 4, 5, 5),
    # Too great or beautiful to be described in words. Elegant and
    # self-performing, but its beauty is intellectual, not sensory.
    ("ineffable", "too great to be expressed in words", 4, 4, 4, 4),
    # A soft whispering or rustling sound. Beautiful to say, but it
    # needs a scene (leaves? voices?) to land.
    ("susurrus", "a soft whispering or rustling sound", 4, 3, 5, 3),
    # Throwing someone out of a window. Funny, vivid, surprising —
    # but a familiar "funniest word" list item, and a joke more than
    # a feeling.
    ("defenestration", "the act of throwing out of a window", 4, 4, 3, 4),
    # The state of being infatuated, obsessively in love. Powerful
    # charge, but clinical-sounding and abstract on first read.
    ("limerence", "obsessive infatuation", 4, 5, 3, 3),
    # Impractically idealistic, like Don Quixote. Literary and fresh,
    # but its feeling is a judgement, not a warmth.
    ("quixotic", "romantically idealistic", 4, 3, 4, 4),
    # A gap, a missing piece. Short and elegant, but cool and
    # abstract — it asks the reader to supply the feeling.
    ("lacuna", "a gap or missing part", 3, 3, 4, 4),
    # Of twilight. Beautiful and strange, but longer and harder to
    # feel in one breath than it looks on the page.
    ("crepuscular", "of twilight", 4, 3, 4, 3),
    # The smell of rain on dry earth. The most beautiful word on
    # every list — which is exactly the problem: criterion 4 punishes
    # the obvious first word anyone would reach for, and half the
    # field will submit it.
    ("petrichor", "the scent of rain on dry earth", 5, 4, 2, 5),
]

WEIGHTS = (4, 3, 3, 2)  # immediacy, charge, freshness, standalone


def score(candidate):
    _, _, immediacy, charge, freshness, standalone = candidate
    return sum(w * s for w, s in zip(WEIGHTS, (immediacy, charge, freshness, standalone)))


def pick(candidates):
    # Highest score wins. Ties break to the shorter word (fewer bytes:
    # the contest's own tie-break), then alphabetically for determinism.
    ranked = sorted(candidates, key=lambda c: (-score(c), len(c[0].encode("utf-8")), c[0]))
    return ranked[0]


def main():
    winner = pick(CANDIDATES)
    word = winner[0]
    assert " " not in word and word.isalpha(), "entry must be exactly one word"

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(word)  # no trailing newline: the entry is the word alone
    print(f"{word} -> {path} ({len(word.encode('utf-8'))} bytes, score {score(winner)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
