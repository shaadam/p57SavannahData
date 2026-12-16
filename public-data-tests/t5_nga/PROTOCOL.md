# Test 5: National Gallery of Art open-data accession frame, objects against published-image rows

Written 2026-12-12 20:29 Eastern (run 2026-12-12x job c57), before any data CSV was opened. Read before
writing: the repository file list, README, LICENSE and `documentation/Data Dictionary.txt` (field definitions
only). Committed before the data are read.

## Source, pinned

GitHub `NationalGalleryOfArt/opendata`, commit `940b8eefcb1adc7cc23ee383a5843599017412ff` ("2026-12-12 data
export", committed 2026-12-12 11:00:44 UTC). CC0 1.0 for the CSVs; the dictionary says linked images are not
all open (`published_images.openaccess`). Files used: `objects.csv`, `published_images.csv`,
`object_associations.csv`, `objects_terms.csv`, `objects_constituents.csv`, `constituents.csv`. SHA-256 of each
goes to `t5_provenance.tsv`.

## Unit and frame (P57 Section 5 and Proposition 4)

- Unit: one physical artwork. An `objects` row with `accessioned = 1` and `isVirtual = 0`. A row that is the
  child in an `inseparable` association (a verso, a bound page) is merged into its parent and is not a unit.
  Separable children stay separate units, and their virtual cover records are dropped.
- Painting: `classification = 'Painting'`.
- Strata, from metadata only (no image field):
  - S1 Dutch landscape oils 1640 to 1680: painting; some artist (`objects_constituents.roleType = 'artist'`)
    with `constituents.nationality` containing "Dutch"; `objects_terms` row with `termType = 'Theme'` and term
    containing "landscape" (case-insensitive); eligible when `beginYear >= 1640` and `endYear <= 1680`;
    eligibility-unresolved when the date span overlaps 1640 to 1680 without lying inside it.
  - S2 Chinese landscapes 1700 to 1750: any classification; artist nationality containing "Chinese"; Theme
    landscape; same date rule.
  - S3 Japanese landscape prints 1830 to 1860: `classification = 'Print'`; artist nationality containing
    "Japanese"; Theme landscape; same date rule.
  - S0 all painting units (collection-wide frame).
- Per stratum: J (eligible units), units with eligibility unresolved, units with at least one published-image
  row (`depictstmsobjectid`), with at least one `openaccess = 1` row, with more than one image row, and image
  rows divided by units.

## Go/no-go rule (fixed now)

GO (the NGA frame can supply Proposition 4's exactly enumerated J) if and only if
(a) the painting frame S0 is enumerated without any image field and contains at least one unit with zero
published-image rows, which shows that `objects` is not already filtered by image availability, and
(b) S1 can be enumerated from metadata alone with J >= 12 (the size of the paper's synthetic illustrative frame).
NO-GO if (b) fails, or if every enumeration route needs an image field. If (a) finds no painting without an
image, the verdict is "GO, image independence unconfirmed".
S2 and S3 are reported descriptively; their J decides whether NGA can serve the cross-convention strata.

Prediction written before the data: S1 passes with a few dozen units; S2 is near zero at NGA; more than one
image row exists for a minority of paintings; open-access images cover most pre-1900 paintings.

## Controls (each must fire)

- Known answer: toy tables (4 objects: one with two images, one with none, one inseparable child of another,
  one virtual cover) reproduce units = 2, units with image = 1, image rows per unit = 1.0 and so on, exactly.
- Wrong variant (must differ): counting image rows as artworks must give a number different from the unit count
  in S0; an image-first frame (units with at least one image) must differ from J in S0 when (a) holds.
- Positive record: Johannes Vermeer, *Woman Holding a Balance*, accession 1942.9.97, must be a painting unit
  with a Dutch artist dated inside 1640 to 1680, and must NOT be in S1 (it is a genre interior, not a
  landscape), which tests that the Theme filter discriminates. A planted accession number `9999.99.999` must
  not be found.

No data file is committed; the CSVs stay under /private/tmp/claude-501/run1212x-c57 and are deleted at the end.
