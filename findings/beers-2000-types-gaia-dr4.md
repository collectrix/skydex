---
id: beers-2000-types-gaia-dr4
name: "Gaia DR4: 88 Metal-Poor Stars Typed Giant, Turnoff or Dwarf in 2000 Do Not Have That Brightness"
short_description: "46 stars typed giant are main-sequence stars; 42 typed turnoff or dwarf are brighter than that"
claim: "Beers and others (2000) gave 2,106 metal-poor stars a type (giant, subgiant, turnoff, dwarf and others), and the type set each distance. With Gaia DR4 parallaxes, 46 of 802 testable stars typed giant are main-sequence stars, and 42 of 562 typed turnoff or dwarf are brighter than absolute magnitude 3.2."
claim_type: audit
kind: catalogue-test
batch_count: 88
uat:
  - "Population II stars"
  - "Galaxy stellar halos"
moving: false
discoverer: "Tim Swanson (@collectrix)"
discovered_date: "2027-01-02"
identifiers:
  - "BPS CS 29512-0037"
  - "BPS CS 29529-0040"
  - "BPS CS 30493-0071"
  - "BPS CS 22948-0079"
  - "Weis 62013"
summary_rows:
  - label: "Typed giant"
    value: "46 of 802 on the main sequence"
    dim: "listed distance typically 3.1 times Gaia's"
  - label: "Typed turnoff or dwarf"
    value: "42 of 562 luminous"
    dim: "listed distance typically 0.16 of Gaia's"
  - label: "Initial control, 128 dwarfs"
    value: "4 luminous: missed"
    dim: "3.1 per cent, where 3 was allowed"
  - label: "Second control, 494 dwarfs"
    value: "0 luminous: met"
    dim: "designed after the miss, on cleaner stars"
reproduce:
  command: "python3 findings/code/beers-2000-types-gaia-dr4/check.py"
  files:
    - path: findings/code/beers-2000-types-gaia-dr4/check.py
      label: "Matches the list to the saved Gaia rows, repeats the test and every count, offline (Python standard library)"
    - path: findings/code/beers-2000-types-gaia-dr4/stars.csv
      label: "Result: 1,845 testable stars with Gaia values and verdicts"
    - path: findings/code/beers-2000-types-gaia-dr4/list_2000.csv
      label: "The 2,106 rows of the 2000 list, columns used here"
    - path: findings/code/beers-2000-types-gaia-dr4/gaia_near.csv
      label: "Gaia DR4 stars within 40 arcsec of each listed place and 1.2 mag of its V"
    - path: findings/code/beers-2000-types-gaia-dr4/gaia_near_shifted.csv
      label: "The same with every place moved by 0.1 degree"
    - path: findings/code/beers-2000-types-gaia-dr4/name_match.csv
      label: "Gaia DR4 values for stars matched mainly through their SIMBAD names"
    - path: findings/code/beers-2000-types-gaia-dr4/initial_control.csv
      label: "Gaia DR4 values of 128 PASTEL dwarfs, known variables marked"
    - path: findings/code/beers-2000-types-gaia-dr4/second_control.csv
      label: "Gaia DR4 values of 600 APOGEE and LAMOST dwarfs"
    - path: findings/code/beers-2000-types-gaia-dr4/galah_control.csv
      label: "Gaia DR4 values of 706 dwarfs and 1,000 giants from GALAH DR3"
  data_inputs: "VizieR J/AJ/119/2866, III/286 (APOGEE DR17), V/156 (LAMOST DR7) and J/MNRAS/506/150 (GALAH DR3) at the IDIA mirror; PASTEL; the AAVSO variable star index; SIMBAD; Gaia DR4 source table. Read 2027-01-01 and 2027-01-02"
credit:
  observed_by: "ESA Gaia"
  measured_by: "ESA Gaia DPAC"
  found_by: "The stars and types are by Beers, Chiba, Yoshii, Platais, Hanson, Fuchs and Rossi (2000, AJ 119, 2866). Test by Tim Swanson (@collectrix)."
data:
  survey: "Gaia DR4"
  release: "Gaia DR4"
  usage_rules: "Public catalogues. Gaia data ESA/Gaia/DPAC. This research has made use of the SIMBAD database and the VizieR catalogue service (CDS, Strasbourg) and of the International Variable Star Index (AAVSO)."
known_check:
  date: "2027-01-02"
  sources:
    - "arXiv, Zenodo, DataCite, Crossref, three web searches and the Skydex index"
    - "Semantic Scholar: titles of 167 papers citing the 2000 paper"
    - "NASA ADS, 2027-01-02, judged mostly from titles and abstracts"
  result: "We found no Gaia test of the types in this table. Many of its stars have Gaia distances in later papers. The full texts of the papers ADS listed were not read."
reported_to: "not yet"
---

## Plain-language summary
To find how far away a star is from its colour and brightness, one must know whether it is a large giant or a small dwarf. A list of 2000 made that call for some two thousand old stars. Gaia has since measured their distances directly. Most of the giant calls hold, but some stars are the other kind. Their listed distances are then several times too large or too small.

## Methods
Each listed place was matched to Gaia DR4: one star only, within 20 arcsec and 0.5 mag in V (1.0 where the listed V is an estimate). V was computed from Gaia colours. A star is testable if its parallax error is small enough to separate the two kinds. "Luminous" means brighter than absolute magnitude 3.2 with no dust correction, at the largest parallax allowed (3 errors plus 0.03 mas). "Main sequence" means fainter than 4.0 after removing the listed dust, at the smallest parallax allowed. Errors were multiplied by RUWE where above 1. Stars the paper marks uncertain are left out.

## Controls
The test and its limits were fixed before the parallaxes were opened. The initial control, 128 dwarfs from the PASTEL catalogue, **missed its line**: 4 came out luminous (3.1 per cent) where 3 per cent was allowed.

After looking at those four stars, we fixed a second, cleaner control before its stars were drawn: 600 dwarfs typed from APOGEE or LAMOST spectra, without known variables or doubles. Of 494 testable, none is luminous and 487 are main sequence. So this was a second try. Leaving out the known variables alone would have let the initial control pass (3 of 124).

A separate run used GALAH DR3 and removed no variables or doubles. It gave 0 luminous of 651 dwarfs, and 0 main sequence of 990 giants.

## Results

| Type in 2000 | Tested | Luminous | Between | Main sequence |
|---|---|---|---|---|
| Giant | 802 | 718 | 38 | 46 |
| Turnoff or dwarf | 562 | 42 | 334 | 186 |

The 46 "giants" have a median absolute magnitude of 5.1; examples are BPS CS 29512-0037 and CS 29529-0040. Of the 42 luminous stars, 41 were typed turnoff. Their median is 0.28, and 30 are brighter than 2.

The original run matched most stars by SIMBAD name and found the same 46, of 808, and 43 of 562. The match by place was set afterwards. We use its counts because it needs no names and drops doubtful places. The 43rd star, BPS CS 22943-0078, has two Gaia stars that fit its place.

## Limits
- Brightness says nothing about temperature or metal content.
- Stars between 3.2 and 4.0, among them many true turnoff stars, are not judged.
- Moving both limits by 0.3 mag gives 40 to 52 for the giants and 36 to 73 for the others.
- With RUWE below 1.4 the counts are 41 of 737 and 40 of 498.
- An unresolved pair looks brighter than a single star.
- With every place moved by 0.1 degree, 24 of 2,106 still find a star. A few matches may be wrong: of 308 RR Lyrae stars in the list, 305 are luminous, and the other three were matched to a neighbour.
- The controls say little about stars with poor spectra.

*AI assistance: archive queries, coding, checks and drafting were done with substantial help from large language models (Claude, Anthropic) under the author's direction; the author takes responsibility for all claims.*
