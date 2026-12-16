# Test 4: CLPD Chinese landscape-painting masks, pair integrity and class-mapping go/no-go

Written 2026-12-12 20:28 Eastern (run 2026-12-12x job c57), before any image or annotation file was opened. Read
before writing: the dataset card, the 14-label key `clp2k/autosave_label.txt`, `clp2k/style.txt`, the split
lists and the repository file list (metadata only). Committed before the data are read.

## Source, pinned

Hugging Face dataset `Rane7/CLP_dataset`, commit `54cba6131985352b643d11394663a214dc008c51` (last modified
2025-12-14). Card licence CC BY-NC 4.0. Paper: Yang, R., Yang, H., Zhao, M., Jia, R., Wu, X., & Zhang, Y. (2024).
Special perceptual parsing for Chinese landscape painting scene understanding: a semantic segmentation approach.
*Neural Computing and Applications*, 36(10), 5231-5249. https://doi.org/10.1007/s00521-023-09343-w. Card says
"human-machine collaborative annotation and expert feedback", 2,206 samples at 512 x 512, Song to Qing.
File list at the pinned commit: 2,000 training and 207 validation image-annotation pairs (2,207, one more than
the card). Facts already visible in the metadata, recorded before the test:

- Samples are tiles, not artworks. Named-painting samples end in `_<n>` (for example
  `bai-xueshi_contending-greenery-among-thousands-of-peaks_1` to `_9`); museum-sourced samples are numbered by
  institution only (`smithsonian_`, `met_`, `Princeton_`, `harvard_`: 1,883 of 2,207) with no object identifier.
  So the sample count is not an artwork count, and the museum tiles cannot be grouped into works.
- `style.txt` gives the same code (sm 0, ql 1, None 0) for all 2,207 rows, so it does not stratify anything.

## Sample

Pairs = basenames present in both `images/<split>` and `annotations/<split>`. Sorted list of `split/basename`,
`random.Random(57).sample(pairs, 12)`. Only these 12 images and 12 annotations are downloaded for the go/no-go.

## Class mapping, declared now from the key and the P57 definitions (Section 3 of the manuscript)

P57's LAND is "visibly depicted terrestrial ground", never inferred from sky, mist, water or unmarked paper.
H is low herbaceous cover within LAND.

| CLPD class | P57 group | reason |
|---|---|---|
| grass (14) | H, and so LAND | low herbaceous cover on ground |
| mountain (2) | AMBIGUOUS for LAND | depicted terrain, but in this convention the class covers distant peaks and cliff faces as well as walkable slopes; nothing in the label separates them |
| rock (13) | AMBIGUOUS for LAND | terrain surface or a discrete object; the label does not say |
| river (1), waterfall (12) | not LAND (water) | Section 3 excludes water |
| clouds (4) | not LAND (mist) | Section 3 excludes mist |
| sky (10) | not LAND (sky) | |
| trees (3) | crown, C | woody crowns; not ground |
| building (5), bridge (11), boat (8), person (9), animals (6), birds (7) | not LAND (objects and occluders) | |
| unlabelled (value 0 or any colour outside the key) | not LAND (unmarked support or unannotated) | Section 3: not inferred from unmarked paper; its share is reported |

The mapping set K has four members: LAND = grass, grass + rock, grass + mountain, grass + mountain + rock.
H = grass in all four.

## Per-image quantities

F = 512 x 512 (or the annotation size), L, H, G = H/L (undefined if L = 0), q = L/F, A = H/F, C = trees/F,
unlabelled share, share of mountain and rock. The identity A = Gq is checked in exact fractions.

## Pair integrity (per pair, all three required for "clean")

1. Same basename, image decodes, annotation decodes, both 512 x 512 (or equal sizes).
2. Annotation decodes either to one index channel with values in {0, ..., 14} or to RGB whose every colour is
   a key colour or black (0, 0, 0).
3. Alignment: the mean image gradient magnitude on annotation boundary pixels, divided by the mean over the
   whole image, is higher for the matched image than the median of the same score computed against the 11
   other sampled images (the stricter "higher than all 11" is also reported).

## Mapping-defensible (per image, both required)

- R1, ground component: across the four members of K, the status "L > 0" agrees, and where L > 0 in all four,
  the component verdict G >= 0.50 agrees.
- R2, ground share: max q - min q across K is at most 0.10 (one tenth of the picture).

## Go/no-go rule (fixed now)

GO to the 48-image stage (two coders map the classes, stratified sample, Proposition 3 and patch-openness
analyses) if and only if at least 10 of 12 pairs are clean AND at least 10 of 12 images are mapping-defensible.
Otherwise NO-GO: the masks cannot carry the P57 ground quantities without a coder decision on the ambiguous
classes, and no "empirical P57 classification" may be reported from them.

Prediction written before the data: mountain dominates Chinese landscape masks and grass is rare, so R2 fails
in most images and the result is NO-GO for P57 ground measures, while pair integrity passes.

## Controls (each must fire)

- Known answer: a synthetic 8 x 8 annotation with fixed class counts reproduces L, H, G, q, A exactly for all
  four members of K, and A - Gq = 0 in fractions.
- Wrong variant (must differ): A computed with the wrong denominator, G times (1 - q), must not equal H/F on the
  synthetic map; a planted out-of-key pixel value must make check 2 fail; a mismatched image must lower the
  alignment score of check 3 for at least 10 of 12 annotations.
- Mapping control: a synthetic map with no mountain or rock must be mapping-defensible; one with half mountain
  and no grass must fail R2.

## Descriptive extensions (any outcome, labelled descriptive)

- If the 2,207 annotations download in under ten minutes at one stream, the R1 and R2 rates on all of them,
  with the 12-image result as the pre-stated test.
- The same R2 rule on run 10zi test 3's 20 Met European landscapes (machine masks, ADE20K, whose LAND strict
  versus inclusive split is the same mountain, hill and rock question), from the committed per-painting file.
  Different mask sources (human-assisted versus machine) confound the comparison; it is a contrast, not a test.

No image or annotation file is committed. Scratch: /private/tmp/claude-501/run1212x-c57, deleted at the end.
