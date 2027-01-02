---
parent: simbad-measurement-table-faults
id: proper-motions-four-papers
title: "Four more papers: proper motions of 111 objects in the wrong unit or column"
kind: follow-up
author: "Tim Swanson (@collectrix)"
date: 2027-01-02
summary: "SIMBAD's motion table holds a wrong unit or column for 111 objects from four more papers. For 28 of them the main entry shows a measurement error as the declination motion."
evidence:
  - label: Objects in SIMBAD's table of motions
    value: "111 from four papers, none of them in the entry's ten"
  - label: Main motion with an error as its Dec part
    value: "28 objects, candidate members of the cluster Blanco 1"
  - label: Gaia DR3 test of the unit (three papers)
    value: "nearer to the paper than to SIMBAD's table for 35 of 35"
  - label: Total motion and angle stored as RA and Dec
    value: "35 of 35 objects of 2017AJ....154..151B"
reproduce:
  command: "python3 findings/followups/simbad-measurement-table-faults/code/proper-motions-four-papers/check.py"
  files:
    - path: findings/followups/simbad-measurement-table-faults/code/proper-motions-four-papers/rows.csv
      label: "76 objects of three papers: paper, SIMBAD and Gaia DR3"
    - path: findings/followups/simbad-measurement-table-faults/code/proper-motions-four-papers/rows_151b.csv
      label: "35 objects of 2017AJ....154..151B: catalogue and SIMBAD"
    - path: findings/followups/simbad-measurement-table-faults/code/proper-motions-four-papers/check.py
      label: "Recomputes the counts (Python, no extra packages)"
  data_inputs: "SIMBAD mesPM, mesPLX, ident and basic tables from the IDIA mirror (compared with the CfA mirror); arXiv sources 1206.3886v1, 1404.6505v1 and 1705.01545v3; the journal versions of the four papers at the publishers; VizieR J/AJ/154/151 and Gaia DR3, from the IDIA mirror."
---
## Findings
Astronomers look up stars and other objects in the SIMBAD database. One of its tables keeps the proper motions that single papers measured: how fast an object moves across the sky, split into an east-west part (RA) and a north-south part (Dec). The unit is the milliarcsecond per year (mas/yr), and 1000 of them make 1 arcsec/yr. The entry found faults in this table for two of its ten references and in other tables for the rest. Here are four more papers. The state is as read on 2027-01-02 on the IDIA mirror; SIMBAD's mirror at Harvard (CfA) showed the same values for all 111 objects.

| Paper | Objects | What SIMBAD's table holds (fields in mas/yr) |
|---|---|---|
| 2012MNRAS.425.3112C | 44 | RA: the motion times 1000. Dec: the error of the RA motion, times 1000 |
| 2014ApJ...787..126L | 20 | the paper's numbers, which are in arcsec/yr |
| 2017AJ....153..267M | 12 | the paper's absolute motions in arcsec/yr, cut to three decimals; their errors are 10 times too large |
| 2017AJ....154..151B | 35 | RA: the total motion. Dec: the position angle in degrees |

**An example.** For bl2399-4716 the first paper gives +2.27 ± 12.96 and +20.66 ± 11.56 mas/yr. SIMBAD's table has 2270 and 12960.

**This reaches the main entry.** For 28 objects SIMBAD takes the main proper motion from the first paper. The factor of 1000 is gone there and the RA part is right. The Dec part is still the RA error. It differs from the paper's Dec motion by 8.3 mas/yr in the median and by up to 31.6.

**Parallaxes.** For the third paper, 0.0145(12) arcsec is 14.5 ± 1.2 mas. SIMBAD has 0.0145 ± 12 mas.

**Total motion and angle.** TRAPPIST-1 has 1034.8 and 118.5 in SIMBAD's table. These are its total motion and direction. Its main entry, from another source, is right (931 and −479 mas/yr). No main motion cites this paper.

**What to do:** use Gaia where it has the object. Otherwise take the numbers from the paper, converted to mas/yr. Multiplying by 1000 or dividing by it does not repair the Dec values of the first paper. For the fourth paper, compute RA = total × sin(angle) and Dec = total × cos(angle).

## How the errors were found
We wrote a rule first and then compared SIMBAD with the papers' own tables. The planned comparison missed the first three papers: its program could not read two of the tables and took the unit of the third from its agreement with SIMBAD. A comparison with the objects' main motions, mostly from Gaia, then showed them. We repaired the program afterwards, with the answer in view. A separate check then found the same rows on a SIMBAD mirror and in the arXiv versions of the papers. These 76 objects are therefore not a result of the planned comparison.

The comparison did read the table of the fourth paper. By the rule's order, 8 of its rows matched a simpler explanation by chance. That left 27 of 35 (77%), under the 80% line, and the paper was set aside.

## What was checked, and limits
- All 76 rows of the first three papers agree with the faults in the table above when set beside the arXiv sources, matched by position. The journal pages give the same values as arXiv in the rows compared: 13 of the first paper and all 20 and 12 of the other two.
- Gaia DR3 tests the unit only, for the 35 objects that have a Gaia motion in SIMBAD. It cannot tell the Dec motion of the first paper from its RA error. The column rests on the digits, which match the error in 44 of 44 rows.
- The other 41 of the 76, including all 28 with an error in their main entry, rest on the paper's own text.
- The fourth paper was compared with its VizieR tables, matched by position: 35 of 35. Nine rows seen in the journal's table agree too. The main motions, from other sources, are nearer to the components than to SIMBAD's table for 35 of 35.
- The Strasbourg site of SIMBAD was unavailable to us; both copies read are mirrors.
- We found no earlier report of these rows in Skydex, arXiv, Zenodo or Crossref. NASA ADS and the CDS correction pages were not searched.

*AI assistance: archive queries, coding, checks and drafting were done with substantial help from large language models (Claude, Anthropic) under the author's direction; the author takes responsibility for all claims.*
