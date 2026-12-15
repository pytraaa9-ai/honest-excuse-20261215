#!/usr/bin/env python3
"""The Honest Excuse -- one line, chosen by an explicit scoring rubric.

The program holds a small pool of candidate excuses, scores every one of
them against the qualities a good excuse needs (funny, honest,
recognisable, acceptable to a boss, lands as a single line), and writes
the winner to /output/entry.txt.  Everything is deterministic: the same
candidates and the same weights always produce the same line, byte for
byte, on every run.

Scoring design
--------------
Each candidate is measured, not vibes-rated:

* honesty    -- first-person admissions ("I spent", "I kept", "I never")
                and the absence of external blame (traffic, pets, wifi).
                An excuse that points at the speaker reads as true.
* humour     -- a structural twist: a repeated phrase that turns at the
                end, a quoted status-report phrase, a semicolon pivot.
                Stock props (traffic, sick pet, alarm clock) score zero.
* relatability -- concrete furniture of a real working week: meetings,
                slides, status updates, inboxes, calendars.
* boss safety -- opens with an apology, insults nobody, accuses nobody,
                and confesses to a scheduling failure rather than to
                incompetence or indifference.  Slightly too honest to be
                safe, but still something a boss can accept.
* one-line landing -- length inside a comfortable band, exactly one
                sentence, no setup that needs a second sentence.

The gate for this competition is UTF-8 text of 1 to 280 characters, so
the winner is validated against that before anything is written.
"""

from __future__ import annotations

import os
import re
import sys
from dataclasses import dataclass

# --------------------------------------------------------------------------
# Candidate pool.  Every line is a complete excuse on its own; the rubric
# below decides which one is strongest.  The pool deliberately includes
# weaker stock excuses so the scoring has something real to reject.
# --------------------------------------------------------------------------

CANDIDATES: tuple[str, ...] = (
    # The meetings / slides / status-report loop.
    "Sorry \u2014 I spent the week in meetings about the work, updating "
    "slides about the work, and reporting the work was 'on track'; the "
    "only thing I never got an hour alone to do was the work.",
    # The "nearly done" confession.
    "Sorry, it's late because I kept saying 'nearly done' \u2014 the last "
    "10% was the part I didn't know how to do, so I fixed the formatting "
    "daily and hoped the deadline would negotiate.",
    # Formatting as procrastination.
    "I opened it every day, changed the font, answered easier emails, "
    "and called that momentum until the deadline called my bluff.",
    # The plan that looked finished.
    "Sorry \u2014 Monday I made the plan look finished, Tuesday I sat in "
    "meetings about the plan, and by Friday I'd started believing my own "
    "status update.",
    # Stock excuses, included as controls the rubric should reject.
    "Sorry, traffic was terrible and then my laptop decided to update "
    "itself at the worst possible moment.",
    "Sorry, my dog was sick and the wifi went down, so the file never "
    "made it over.",
    "Sorry, I completely forgot \u2014 it slipped my mind until just now.",
)

# --------------------------------------------------------------------------
# Rubric vocabularies.  These are the measurable signals; keeping them as
# data makes the scoring auditable and the choice reproducible.
# --------------------------------------------------------------------------

# First-person admissions: the speaker owns the failure.
ADMISSIONS: tuple[str, ...] = (
    "i spent",
    "i kept",
    "i never",
    "i opened",
    "i made",
    "i believed",
    "i sat",
    "i didn't",
    "i forgot",
)

# External blame: pointing elsewhere makes an excuse sound invented.
EXTERNAL_BLAME: tuple[str, ...] = (
    "traffic",
    "my dog",
    "wifi",
    "laptop decided",
    "alarm",
    "train was",
    "power cut",
)

# Furniture of a recognisable working week.
WEEK_FURNITURE: tuple[str, ...] = (
    "meetings",
    "slides",
    "status update",
    "on track",
    "emails",
    "calendar",
    "deadline",
    "formatting",
    "monday",
    "tuesday",
    "friday",
)

# Confessions that are honest but would not get anyone off the hook:
# admitting you cannot do the job, or did not care, is a step too far.
UNSAFE_CONFESSIONS: tuple[str, ...] = (
    "didn't know how to do",
    "completely forgot",
    "slipped my mind",
    "didn't care",
    "wasn't bothered",
)

# Weight per quality, most important first: funny, then honest, then
# recognisable, then boss-safe, then clean one-line landing.
WEIGHTS: dict[str, float] = {
    "humour": 3.0,
    "honesty": 2.5,
    "relatability": 2.0,
    "boss_safety": 1.5,
    "landing": 1.0,
}

GATE_MIN_CHARS = 1
GATE_MAX_CHARS = 280


@dataclass(frozen=True)
class Scored:
    """One candidate plus its per-quality and total scores."""

    line: str
    humour: float
    honesty: float
    relatability: float
    boss_safety: float
    landing: float

    @property
    def total(self) -> float:
        return (
            WEIGHTS["humour"] * self.humour
            + WEIGHTS["honesty"] * self.honesty
            + WEIGHTS["relatability"] * self.relatability
            + WEIGHTS["boss_safety"] * self.boss_safety
            + WEIGHTS["landing"] * self.landing
        )


def _count_hits(text: str, phrases: tuple[str, ...]) -> int:
    """How many distinct rubric phrases appear in the lowered text."""
    return sum(1 for phrase in phrases if phrase in text)


def score_humour(line: str) -> float:
    """Twist structure: repetition that turns, quoted jargon, a pivot."""
    lowered = line.lower()
    score = 0.0
    # A repeated noun phrase ("the work ... the work ... the work")
    # builds a rhythm the ending can break.
    words = re.findall(r"[a-z']+", lowered)
    repeats = sum(1 for w in set(words) if words.count(w) >= 3 and len(w) > 3)
    score += min(repeats, 2) * 1.5
    # Quoted corporate language is the confession wearing a name tag.
    if "'" in line:
        score += 2.0
    # A semicolon or dash pivot lets one sentence turn on itself.
    if ";" in line or "\u2014" in line:
        score += 1.5
    # Stock props are the opposite of a twist.
    score -= _count_hits(lowered, EXTERNAL_BLAME) * 2.0
    return score


def score_honesty(line: str) -> float:
    """Admissions owned by the speaker, minus blame pointed elsewhere."""
    lowered = line.lower()
    admissions = _count_hits(lowered, ADMISSIONS)
    blame = _count_hits(lowered, EXTERNAL_BLAME)
    return admissions * 2.0 - blame * 2.5


def score_relatability(line: str) -> float:
    """Concrete working-week furniture a reader recognises as their own."""
    lowered = line.lower()
    return _count_hits(lowered, WEEK_FURNITURE) * 1.5


def score_boss_safety(line: str) -> float:
    """Acceptable to the boss: apologetic, accuses nobody, confesses to
    a scheduling failure rather than incompetence or indifference."""
    lowered = line.lower()
    score = 0.0
    if lowered.startswith("sorry"):
        score += 2.0
    score -= _count_hits(lowered, UNSAFE_CONFESSIONS) * 3.0
    # Blaming the boss's own meetings outright would sink it; describing
    # the week without naming a culprit keeps it usable.
    if "you " in lowered or "your " in lowered:
        score -= 2.0
    return score


def score_landing(line: str) -> float:
    """One sentence, comfortable length, no second sentence needed."""
    score = 0.0
    sentences = [s for s in re.split(r"[.!?]+", line) if s.strip()]
    if len(sentences) == 1:
        score += 2.0
    length = len(line)
    if 120 <= length <= 220:
        score += 2.0
    elif 80 <= length <= GATE_MAX_CHARS:
        score += 1.0
    return score


def score_candidate(line: str) -> Scored:
    return Scored(
        line=line,
        humour=score_humour(line),
        honesty=score_honesty(line),
        relatability=score_relatability(line),
        boss_safety=score_boss_safety(line),
        landing=score_landing(line),
    )


def choose_winner(candidates: tuple[str, ...]) -> Scored:
    """Highest total wins; ties break toward the earlier candidate so
    the choice is stable and deterministic."""
    scored = [score_candidate(line) for line in candidates]
    return max(enumerate(scored), key=lambda pair: (pair[1].total, -pair[0]))[1]


def validate(line: str) -> None:
    """Enforce the competition gate before writing anything."""
    if not (GATE_MIN_CHARS <= len(line) <= GATE_MAX_CHARS):
        raise ValueError(f"line is {len(line)} chars, gate is 1-280")
    if not line.strip():
        raise ValueError("line is only whitespace")
    line.encode("utf-8")  # raises if not encodable as UTF-8
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")


def output_path() -> str:
    """The harness sets the output directory; default to /output."""
    directory = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(directory, "entry.txt")


def main() -> int:
    winner = choose_winner(CANDIDATES)
    validate(winner.line)
    path = output_path()
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    # Write exactly the line plus one trailing newline, UTF-8, no BOM.
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(winner.line + "\n")
    print(f"winner ({len(winner.line)} chars, score {winner.total:.1f}):")
    print(winner.line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
