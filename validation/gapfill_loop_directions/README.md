# Fourteen reactions restricted to forward: validation

**Follow-up:** twelve more reactions, among them the eight relatives named at the end of this file, are now forward-only too. See
[FOLLOW_UP.md](FOLLOW_UP.md). This file describes the first fourteen and the state before the follow-up.

`../apply_gapfill_loop_directions.py` makes these 14 reversible reactions (and the twelve of the follow-up) forward-only in the Archaea, GramNeg and GramPos templates of
v5.0, v6.0 and v7.0. The Core templates contain none of them. Bare numbers such as #11 are pull requests in this repository.

## Where the problem showed

We built 9,996 metabolic models from 10,000 BV-BRC genomes with ModelSEEDpy and the v7.0 templates (`main` plus #11), gapfilled on
glucose minimal medium. 1,840 of them made ATP from water and protons alone. The cause was a gapfiller defect: the check that should
reject such solutions did not work. cshenry/ModelSEEDpy#110 fixed it. The gapfiller could fall into these loops because the templates
offer reactions in directions that cells do not use. In 1,587 of the 1,840 models, the ATP loop runs one of these 14 backwards.

| Reaction | Enzyme | Forward (now the only direction) | Database | BiGG models | ATP loops |
|---|---|---|---|---|---|
| rxn00362 | CMP nucleosidase | H2O + CMP -> ribose-5-phosphate + Cytosine | `>` | CMPN 69/69 | 1,017 |
| rxn02154 | deamido-NAD+ pyrophosphatase | H2O + Deamido-NAD -> AMP + 2 H+ + Nicotinate ribonucleotide | `>` | DNADDP 5/7 | 258 |
| rxn05563 | glucose-6-phosphate:phosphate antiport | 2 phosphate + D-glucose-6-phosphate[e] -> 2 phosphate[e] + D-glucose-6-phosphate | `=` | G6Pt6_2 3/3, G6Pt6_2pp 68/68 | 92 |
| rxn00749 | acetaldehyde:PQQ oxidoreductase | H2O + Acetaldehyde + Pyrroloquinoline-quinone -> Acetate + H+ + PQQH2 | `>` | none found | 73 |
| rxn13647 | nitrite reductase (ubiquinol) | 2 H+ + Nitrite + 3 Ubiquinol-8 -> 2 H2O + NH4+ + 3 Ubiquinone-8 | `=` | NTRIR3pp 65/65 | 39 |
| rxn00697 | ADP-glucose pyrophosphatase | H2O + ADPglucose -> AMP + 2 H+ + Glucose-1-phosphate | `>` | ADPGLC 5/5 | 24 |
| rxn08166 | L-aspartate oxidase (ubiquinone) | L-Aspartate + Ubiquinone-8 -> H+ + Iminoaspartate + Ubiquinol-8 | `>` | ASPO3 62/62 | 21 |
| rxn00797 | uridine nucleosidase | H2O + Uridine -> Uracil + D-Ribose | `>` | URIH 69/69 | 20 |
| rxn00007 | trehalase | H2O + TRHL -> 2 D-Glucose | `>` | TREH 74/74, TREHpp 62/62, TREHe 5/5 | 20 |
| rxn13648 | nitrite reductase (menaquinol) | 2 H+ + Nitrite + 3 Menaquinol 8 -> 2 H2O + NH4+ + 3 Menaquinone 8 | `>` | NTRIR4pp 66/66 | 19 |
| rxn00940 | NMN nucleosidase | H2O + Nicotinamide ribonucleotide -> H+ + ribose-5-phosphate + Nicotinamide | `>` | NMNN 69/69 | 14 |
| rxn01375 | ADP-ribose pyrophosphatase | H2O + ADPribose -> AMP + 2 H+ + Ribose 1-phosphate | `>` | none found | 11 |
| rxn00232 | acetyl-adenylate hydrolase | H2O + Acetyl adenylate -> AMP + Acetate + 2 H+ | `>` | none found | 10 |
| rxn00131 | AMP nucleosidase | H2O + AMP -> ribose-5-phosphate + Adenine | `>` | AMPN 74/74 | 0 |

- **Database:** the direction in ModelSEEDDatabase v2.2.0.
- **BiGG models:** models in which the reaction's lower bound is 0, out of all that have it. Where the count is above 60, most are *E. coli* and *Shigella* strains.
- **ATP loops:** leaky models, of 1,840, whose ATP loop runs the reaction backwards. One loop per model was examined, the one with the least total flux. The column adds up to 1,618, not 1,587, because some loops use two of the 14.

`evidence.tsv` holds the same table.

## Why forward only

- **N-glycosidases** (rxn00362, rxn00131, rxn00940, rxn00797). Run backwards, they join a base to a sugar without the activated
  sugar (PRPP) that cells pay for. UniProt's entry for PpnN (P0ADR8), the enzyme of rxn00362, lists CMP and AMP among its substrates and
  says: "Cannot catalyze the reverse reactions."
- **Pyrophosphatases and the acyl-adenylate hydrolase** (rxn02154, rxn00697, rxn01375, rxn00232). Run backwards, they rebuild a
  high-energy bond from AMP without spending ATP.
- **Trehalase** (rxn00007). We found reversal only in vitro, at very high glucose. Cells make trehalose with other enzymes.
- **Aldehyde:PQQ oxidoreductase and quinol nitrite reductases** (rxn00749, rxn13647, rxn13648). Run backwards, PQQH2 would reduce acetate,
  or ammonium would reduce a quinone. Both are far uphill. Nitrifiers use ammonia monooxygenase, a separate reaction.
- **Aspartate oxidase with ubiquinone** (rxn08166). The energy gap is small, so the direction rests on physiology: the enzyme oxidises
  aspartate for NAD synthesis. #11 makes the same case for the menaquinone version, rxn08167.
- **Glucose-6-phosphate:phosphate antiporter** (rxn05563, UhpT). See the first point below.

## Weaker points

- **rxn05563 is a modelling convention, not a one-way enzyme.** UhpT is a reversible exchanger, and glucose-6-phosphate efflux through
  it has been shown in de-energised *E. coli*. The loop also depends on how the template writes the phosphate charge. In energised
  cells the transporter imports, and all 71 BiGG entries allow import only.
- **The database lists rxn13647 and rxn05563 as reversible.** For rxn13647, its eQuilibrator energy (+3.4 ± 4.5 kcal/mol) even favours
  the reverse. That conflicts with the redox potentials of nitrite/ammonium (+0.34 V) and ubiquinone (about +0.05 to +0.1 V).
- **rxn00131 was in no observed loop.** It is included because it is the same hydrolysis as rxn00362, with AMP instead of CMP. The
  templates assign it to a separate AMP nucleosidase.
- **rxn02154** is reversible in 2 of 7 BiGG models (iCN718 and Recon3D).
- **rxn01375 may not be a real bacterial reaction.** Characterised enzymes release ribose 5-phosphate, not ribose 1-phosphate. It is
  still the hydrolysis of a pyrophosphate bond, so forward is the right direction.
- **rxn00232, rxn00749 and rxn01375** have no BiGG entry that we could find.

## Tests

**Rebuilding models from their gene content**, with and without the 14 edits, everything else equal:

| Rebuilt models | n | Make ATP from nothing | Grow on glucose | Growth change, median (range) | Growth up / down by more than 1% |
|---|---|---|---|---|---|
| Leaky, original gapfiller | 100 | 100 -> 19 | 100 -> 100 | -64.8% (-75% to +2%) | 1 / 85 |
| Healthy, original gapfiller | 60 | 0 -> 2 | 60 -> 60 | 0.0% (-17% to +1%) | 3 / 5 |
| Bacteria, corrected gapfiller | 67 | 0 -> 0 | 67 -> 67 | 0.0% (-21% to +43%) | 3 / 7 |
| Archaea, corrected gapfiller | 30 | 0 -> 0 | 30 -> 30 | 0.0% (-3% to +1%) | 1 / 5 |

- Arrows show the result without and with the 14 edits. Both sides use the v7.0 templates with #11 applied. v5.0 and v6.0 get the same edit but were not tested.
- **Original gapfiller:** the October 2026 fork version our models were built with (freiburgermsu/ModelSEEDpy@c2e31a0), which has the defect. **Corrected gapfiller:** the same version plus the change of cshenry/ModelSEEDpy#110 and prototypes of the two fixes in cshenry/ModelSEEDpy#116.
- **Leaky** and **healthy** are random samples of the models that did and did not make ATP from nothing. **Bacteria** were drawn from the genomes with a full-length 16S gene (one of the 67 is an archaeon). **Archaea** are a random sample of all archaeal models.
- Growth of the leaky models falls because it had been fed by the free ATP. In the other groups it can move either way, because the
  gapfiller picks different reactions.

**Closing the 14 directions in the 1,840 saved models, without rebuilding.** 1,566 (85%) stop making ATP from nothing, and 1,020 of
those still grow. The others need a new gapfill, so existing models should be rebuilt, not edited.

## What this change does not do

- **It does not replace the gapfiller fixes.** With the original gapfiller, 21 rebuilt models leak after the edits: 19 of the 100 leaky
  ones still do, and 2 of the 60 healthy ones start to. With the corrected gapfiller, none of the 97 models tested leaks, with or without
  the edits.
- **Those 21 models use other loops:**
  - 14 run through reactions that #14 or #15 correct in v7.0: maltodextrin glucosidases, GAPN (rxn23850), methanol peroxidase (rxn00427)
    and the ferredoxin count of rxn05939;
  - 5 run through (R)-lactate:cytochrome c oxidoreductase (rxn00146) backwards, including both new ones. No open PR changes it;
  - 2 run through a close relative of rxn05563 (next point).
- **Close relatives of two reactions stay reversible.** Small LPs on the edited GramNeg template show that each of these eight can close
  the same loop as the reaction it resembles.
  - *Sugar-phosphate antiporters* for fructose-6-phosphate (rxn05554), glucose-1-phosphate (rxn05562) and mannose-6-phosphate
    (rxn08879). Four of the 100 leaky models had a loop through rxn05563. After the edit, two of the four made ATP through rxn05554 or
    rxn05562 instead. Closing rxn05563 without them is therefore only partly effective.
  - *Aspartate oxidases* with menaquinone-8 (rxn08167), menaquinone-7 (rxn13760), methylmenaquinone-7 (rxn13761), fumarate (rxn08168) and
    FAD (rxn05227). None was in a loop here. rxn08167 could not be, because #11 had closed it. #11 changes v7.0 only.
- The nitrite reductases with menaquinone-7 (rxn13735) and methylmenaquinone-7 (rxn13734), IMP nucleosidase (rxn00833) and other
  nucleosidases also stay reversible.
