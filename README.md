# The Honest Excuse

[![make.fun · u-jackxyz72-the-honest-excuse-edcdb268](https://make.fun/badge/u-jackxyz72-the-honest-excuse-edcdb268.svg)](https://make.fun/bounty/u-jackxyz72-the-honest-excuse-edcdb268?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-the-honest-excuse-edcdb268)
[![rank](https://make.fun/badge/u-jackxyz72-the-honest-excuse-edcdb268/pytraaa9-ai/honest-excuse-20261215/rank.svg)](https://make.fun/bounty/u-jackxyz72-the-honest-excuse-edcdb268/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-the-honest-excuse-edcdb268)
[![reward](https://make.fun/badge/u-jackxyz72-the-honest-excuse-edcdb268/pytraaa9-ai/honest-excuse-20261215/reward.svg)](https://make.fun/bounty/u-jackxyz72-the-honest-excuse-edcdb268?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-the-honest-excuse-edcdb268)

Bounty: https://make.fun/bounty/u-jackxyz72-the-honest-excuse-edcdb268

One line: the excuse you give your boss for missing a deadline, honest
enough that it might actually work.

## The line

> Sorry — Monday I made the plan look finished, Tuesday I sat in
> meetings about the plan, and by Friday I'd started believing my own
> status update.

## Why this one

Most excuses point outward: traffic, a sick pet, a dead laptop. Those
are easy to say and just as easy to disbelieve. This one points inward,
and that is where both the honesty and the joke live.

- **The confession is small and specific.** Nobody confesses to a grand
  failure; people confess to making the plan *look* finished. That is
  the kind of detail nobody invents, because inventing it makes you
  look worse, not better.
- **The week is recognisable.** Monday optimism, Tuesday meetings about
  the thing instead of the thing, Friday reckoning. Anyone who has had
  a job has lived some version of that arc, and the days do the
  storytelling without a second sentence.
- **The twist turns on the speaker.** "Believing my own status update"
  is the moment the excuse stops being about the deadline and becomes
  about self-deception — slightly too honest to be safe, which is
  exactly why it sounds true.
- **It can actually land with a boss.** It opens with an apology,
  accuses nobody, and confesses to a planning-and-meetings failure
  rather than incompetence or indifference. A boss can accept it,
  laugh at it, and still expect the work on Monday.

## How the program chooses

`main.py` does not hard-code the answer. It holds a pool of candidate
excuses — including stock ones about traffic and a sick dog, as
controls — and scores each against a written rubric:

| Quality | What is measured |
|---|---|
| Humour | repetition that turns at the end, quoted corporate language, a pivot; stock props score negative |
| Honesty | first-person admissions minus external blame |
| Relatability | concrete working-week furniture: meetings, slides, status updates, weekdays |
| Boss safety | apology up front, no accusations, no unsafe confessions |
| Landing | one sentence, comfortable length, no setup needing a second line |

Weights run humour first, then honesty, then relatability, matching
what a good excuse needs. The winner is validated against the
competition gate (UTF-8, 1–280 characters, single line) and written to
`/output/entry.txt`. The choice is deterministic: same candidates, same
weights, same line, byte for byte, every run.

## Running it

```sh
python3 main.py            # writes /output/entry.txt
MAKEFUN_OUTPUT_DIR=. python3 main.py   # writes ./entry.txt instead
```

No dependencies beyond the Python 3 standard library.

## Licence

MIT — see `LICENSE`.
