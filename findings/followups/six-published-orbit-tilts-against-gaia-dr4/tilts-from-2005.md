---
parent: six-published-orbit-tilts-against-gaia-dr4
id: tilts-from-2005
title: "Follow-up: tilts from 2005"
kind: follow-up
author: "Tim Swanson (@collectrix)"
date: 2027-01-02
summary: "Gaia DR4 gives a tilt for 81 of 101 binary orbits in a 2005 list. Of those the list called reliable, 60 of 64 agree within three joint errors; of the others, 13 of 17."
evidence:
  - label: Tilts called reliable in 2005
    value: "60 of 64 agree with DR4; shuffled tilts give 14.5"
  - label: Other tilts of the list
    value: "13 of 17 agree; shuffled tilts give 5.7"
  - label: Check on visual or interferometric orbits
    value: "104 of 120 agree"
reproduce:
  command: "python3 findings/followups/six-published-orbit-tilts-against-gaia-dr4/code/tilts-from-2005/check.py"
  files:
    - path: findings/followups/six-published-orbit-tilts-against-gaia-dr4/code/tilts-from-2005/tilts.csv
      label: "The 101 orbits of 2005 with their tilts, and the Gaia DR4 tilt and table for 81"
    - path: findings/followups/six-published-orbit-tilts-against-gaia-dr4/code/tilts-from-2005/control.csv
      label: "120 visual or interferometric orbits with their ORB6 and Gaia DR4 tilts"
    - path: findings/followups/six-published-orbit-tilts-against-gaia-dr4/code/tilts-from-2005/check.py
      label: "Recomputes every count, offline (Python standard library); the check on visual orbits allows at least 2 degrees on the published tilt and 1 on Gaia's"
  data_inputs: "VizieR J/A+A/442/365; Gaia DR4 two-body and multiple-orbit tables with their supplements; the Sixth Catalog of Orbits of Visual Binary Stars (ORB6)"
---
## Findings
Jancart and others (2005, A&A 442, 365) combined velocity orbits with Hipparcos positions. They listed 70 tilts as reliable and 31 more that failed at least one consistency test. Gaia DR4, counting its multiple-orbit and supplement tables, gives a tilt at a matching period for 81 of the 101.

Of 64 reliable tilts, 60 agree with DR4 within three joint errors, allowing at least 1 degree on each (57 without that floor). Shuffled tilts give 14.5. Of the other 17, 13 agree; shuffled tilts give 5.7. Whether the two shares differ depends on such choices, so we draw no conclusion about the paper's tests.

The reliable tilts that differ are HIP 67234, 95575, 112158 and 100437, the last two only marginally. For HIP 95575 and, among the others, HIP 79358, other published orbits agree with Gaia. HIP 44946 and 116478 would agree if the direction of turning were reversed.

As a check, 104 of 120 tilts from visual or interferometric orbits agree with DR4.

*AI assistance: archive queries, coding, checks and drafting were done with substantial help from large language models (Claude, Anthropic) under the author's direction; the author takes responsibility for all claims.*
