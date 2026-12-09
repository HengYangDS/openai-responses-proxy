# Design

## Context

`changelog-unreleased-form` moved `vars.renovate_image` to 45.20.4 at the
supply reading of 2026-12-09T06:17:20Z, which held every Renovate release
after 45.20.4 through 45.24.2, filelock 4.4.1 and Python 3.14.11. The reading
of 2026-12-09T08:34:27Z, taken in this lane before any edit, now admits
45.20.5: it was published 2026-12-08T07:44:04Z, so its age line is
2026-12-09T08:14:04Z, thirteen minutes before the reading. The same reading
admits nothing else and reports the same held pins, now through Renovate
45.24.4.

## Goals / Non-Goals

**Goals:** the pin names the newest release the age admits; the changelog
records the move and what the reading held back, in the declared form; the
two dependency-policy tasks pass offline against the newly pinned image.

**Non-Goals:** changing the release age or the refresh rule, moving any other
pin, or touching product code, gates, workflows or release assets.

## Decisions

### D1. Take exactly the one move the reading admits

The reading of 2026-12-09T08:34:27Z reports `moves: 1`: Renovate 45.20.4 →
45.20.5. Nothing else is admitted, so nothing else is touched; the uv and npm
lock refreshes are run to prove that they do not move, not to take a move.

Renovate 45.20.6 is still younger than the age at that reading (its age line
falls at 2026-12-09T10:25:22Z), so the Change takes 45.20.5 only. The reading
taken immediately before the archive decides whether 45.20.6 has come due in
the meantime; if it has, it is taken and recorded in the same form.

### D2. The pin carries the digest, and the tasks prove it offline

The pin is written as tag plus index digest, as every earlier supply move did,
and the image at that digest is pulled before the two dependency-policy tasks
run with `--pull=never --network none`. A passing `dependencies:check` and an
`inspect` with no error line then prove the pinned image, not whatever tag
Docker happens to resolve.

### D3. The held list is what the named reading reported

The changelog entry states the held releases as the reading of
2026-12-09T08:34:27Z reported them, in the past tense with its time, and names
the whole range it held (after 45.20.5 through 45.24.4) rather than the two
releases that differ from the earlier entry. A later entry may move such a
release; this entry stays true as a record.

## Risks / Trade-offs

The only risk is a stale held list if a release comes due between this entry
and the archive; the pre-archive reading (task 1.3) bounds it, and a move it
admits is taken before the archive rather than left for the next Change.
