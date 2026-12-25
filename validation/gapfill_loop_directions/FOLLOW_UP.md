# Twelve more reactions restricted to forward: validation

Follow-up to the fourteen in [README.md](README.md). `../apply_gapfill_loop_directions.py` now covers all 26, in the same nine files, with the same
four fields. Bare numbers such as #11 are pull requests in this repository.

| Reaction | Enzyme | Forward (now the only direction) | Database | BiGG models | ATP loops | Corrected models with it | Run it backwards |
|---|---|---|---|---|---|---|---|
| rxn00146 | D-lactate dehydrogenase (cytochrome c) | 2 Cytochrome c3+ + D-Lactate -> Pyruvate + 2 H+ + 2 Cytochrome c2+ | `?` | D_LACDm 2/2, D_LACDcm 1/1, D_LACDHm 1/1, HMR_3859 1/1 | 20 | 1,065 | 129 |
| rxn00145 | L-lactate dehydrogenase (cytochrome c) | 2 Cytochrome c3+ + L-Lactate -> Pyruvate + 2 H+ + 2 Cytochrome c2+ | `?` | L_LACDcm 3/3, L_LACD 2/2, L_LACDm 1/1, L_LACD2cm 1/1, LLDH_ferr_m 1/1, LLDH_ferr_x 1/1 | 14 | 1,953 | 80 |
| rxn48583 | thiosulfate oxidation (cytochrome c) | 5 H2O + H2S2O3 + 4 Cytochrome c3+ -> 2 Sulfate + H+ + 10 H+[e] + 4 Cytochrome c2+ | `?` | none found | 1 | 594 | 301 |
| rxn48586 | tetrathionate oxidation (cytochrome c) | 10 H2O + Tetrathionate + 7 Cytochrome c3+ -> 4 Sulfate + 20 H+[e] + 7 Cytochrome c2+ | `?` | none found | 0 | 2,068 | 2,068 |
| rxn05554 | fructose-6-phosphate:phosphate antiport | 2 phosphate + D-fructose-6-phosphate[e] -> 2 phosphate[e] + D-fructose-6-phosphate | `=` | F6Pt6_2 2/2, F6Pt6_2pp 67/67 | 0 | 0 | 0 |
| rxn05562 | glucose-1-phosphate:phosphate antiport | 2 phosphate + Glucose-1-phosphate[e] -> 2 phosphate[e] + Glucose-1-phosphate | `=` | G1Pt6_2 1/1 | 0 | 0 | 0 |
| rxn08879 | mannose-6-phosphate:phosphate antiport | 2 phosphate + D-mannose-6-phosphate[e] -> 2 phosphate[e] + D-mannose-6-phosphate | `=` | MAN6Pt6_2 2/2, MAN6Pt6_2pp 68/68 | 0 | 33 | 0 |
| rxn08167 | L-aspartate oxidase (menaquinone-8) | L-Aspartate + Menaquinone 8 -> H+ + Iminoaspartate + Menaquinol 8 | `>` | ASPO4 61/61, ASPO4_1 1/1 | 0 | 2 | 0 |
| rxn13760 | L-aspartate oxidase (menaquinone-7) | L-Aspartate + Menaquinone 7 -> H+ + Iminoaspartate + Menaquinol 7 | `?` | none found | 0 | 0 | 0 |
| rxn13761 | L-aspartate oxidase (methylmenaquinone-7) | L-Aspartate + methylmenaquinone 7 -> H+ + Iminoaspartate + methymenaquinol 7 | `?` | none found | 0 | 0 | 0 |
| rxn08168 | L-aspartate oxidase (fumarate) | L-Aspartate + Fumarate -> Succinate + H+ + Iminoaspartate | `?` | ASPO5 67/67, ASPO5_1 1/1 | 0 | 1,186 | 9 |
| rxn05227 | L-aspartate oxidase (FAD) | FAD + L-Aspartate -> FADH2 + Iminoaspartate | `?` | ASPOcm 1/1, ASPOcm_1 1/1 | 0 | 55 | 0 |

- **Database:** the direction in ModelSEEDDatabase v2.2.0; `?` means it gives none.
- **BiGG models:** models in which the reaction's lower bound is 0, out of all that have it, per BiGG identifier (identifiers with the same equation;
  protons may differ). Most are *E. coli* and *Shigella* strains. The entries for D-lactate, for aspartate oxidase with FAD and most of
  those for L-lactate are from eukaryotes.
- **ATP loops:** of the 1,840 leaky models described in #22, those whose ATP loop runs the reaction backwards. All were built with #11, which
  already closes rxn08167.
- **Corrected models with it / run it backwards:** of 9,995 models built from BV-BRC genomes with the corrected gapfiller on the v7.0 templates with
  #11 but without #22. None of them makes ATP from nothing; "backwards" is in the minimal-flux solution on glucose.
  Together, 2,432 of them run rxn00145, rxn48583 or rxn48586 backwards.

`evidence_follow_up.tsv` holds the same table.

Open pull request #11 makes the same edit to rxn08167, in v7.0 only. This change makes it in v5.0 and v6.0 too.

## Why these twelve

- **Eight are relatives of rxn05563 and rxn08166.** On the v7.0 templates with the fourteen applied, each of them alone closes an ATP loop when it may
  run backwards, and none does when it is forward-only (small linear programs on the Archaea, GramNeg and GramPos templates).
- **The other four take electrons from cytochrome c when they run backwards**, which makes a free electron sink, and these are the ones models really
  use. Each of them can close an ATP loop by itself too (small linear programs, those for the two sulfur reactions with #11's direction of rxn00006).
  rxn00146 and rxn00145 reduce pyruvate to D- and L-lactate; rxn48583 and rxn48586 reduce sulfate to thiosulfate and tetrathionate, which gives
  the model reduced sulfur without the ATP that sulfate activation costs.
- **rxn00146** closed the ATP loop in five of the 21 models that still leaked after #22 with the original gapfiller. Of the 9,995
  corrected models (without #22), 129 run it backwards on glucose without making free ATP. #22 does not change that: in the 97 models
  that depend on the first nine reactions (all but rxn00145, rxn48583 and rxn48586), 91 run it backwards without #22 and 90 with it.
- **rxn00145** closes the same loop as rxn00146, and one model switched to it once rxn00146 was closed. #14 needs it closed: with the cytochrome c count that
  #14 corrects in rxn14414, rxn00145 backwards, rxn08793, rxn14414 and the ATP synthase (rxn08173) make ATP from nothing.
- **rxn48586** runs backwards in 2,068 of the corrected models on glucose, and none of them has a gene for it. **rxn48583** has to go with it, and it
  closed the ATP loop of one leaky model: with rxn48586 (and rxn00145) closed but rxn48583 left open, on top of #11, #22 and the nine, 81 of 100 rebuilt
  models ran rxn48583 backwards, against 0 before.

## Why forward only

- **D-lactate:cytochrome c** (rxn00146). The reverse is about 86 kJ/mol uphill at pH 7 (pyruvate/lactate -0.19 V, cytochrome c +0.254 V). Fermenting
  bacteria make D-lactate with the NAD enzyme (rxn00500), which stays reversible.
- **L-lactate:cytochrome c** (rxn00145). The same energy as for D-lactate, and the same way out: the NAD enzyme (rxn00499) stays reversible.
- **Tetrathionate and thiosulfate oxidation** (rxn48586, rxn48583). With the electrons balanced (14 and 8 cytochrome c), the reverse is about 710 to
  760 and 380 kJ/mol uphill at pH 7. We found no organism or enzyme that reduces sulfate with cytochrome c, and KEGG, Rhea and BiGG have no such
  reaction for tetrathionate. The curated source of rxn48586 in ModelSEEDDatabase is written forward only (`=>`, 14 cytochrome c); `=` came with the import.
- **Sugar-phosphate:phosphate antiporters** (rxn05554, rxn05562, rxn08879). UhpT imports glucose-, fructose- and mannose-6-phosphate in exchange for internal
  phosphate (UniProt P0AGC0). *E. coli* made to express it did not lose sugar phosphates "unless protonophoric uncouplers were added" (PubMed 7557306).
  P0AGC0 does not name glucose-1-phosphate; rxn05562 rests on the one BiGG model that has it and on the same exchange mechanism.
- **L-aspartate oxidase** (rxn08167, rxn13760, rxn13761, rxn08168, rxn05227). The enzyme oxidises aspartate for NAD synthesis and is "unable to use
  succinate as the electron donor" (PubMed 9405056). *B. subtilis*, which has the enzyme and menaquinone-7, cannot grow without aspartate once its
  aspartate transaminase is gone (PubMed 29995990), so any backward flux is too small to live on.

## Weaker points

- **The antiporters are reversible proteins.** Import-only is physiology and modelling convention, as for rxn05563. A *Lactococcus lactis* mutant
  releases beta-glucose 1-phosphate (PubMed 11571154). That is the other anomer, not the compound in rxn05562, and no transporter is proven.
- **For aspartate oxidase the direction rests on physiology, not energetics.** With free FAD (rxn05227) the forward reaction is about 50 kJ/mol uphill
  (eQuilibrator). FAD stays bound to the real enzyme, so this reaction is an artefact either way; removing it would also be reasonable.
  With methylmenaquinone (rxn13761) we found no assay in either direction.
- **rxn00146:** we found no report of the reverse, but three cases come close.
  - *Rhodopseudomonas palustris* has the enzyme: its purified D-lactate dehydrogenase reduces the cell's own cytochrome c2 (PubMed 15056881). Another strain
    forms lactate when it ferments pyruvate in the dark, with little or no growth (PubMed 12621); that abstract names neither enzyme nor isomer.
  - Some *Desulfovibrio* cytochromes may have a much lower potential than the template's cytochrome c; published values disagree.
  - *Shewanella* does reduce pyruvate to D-lactate, with an enzyme reported as quinone-dependent. Its RAST role is not linked to rxn00146.
- **rxn48583 rests on energetics alone:** its curated source is written reversible. For both sulfur reactions the reverse is ruled out for the cytochrome c
  of the templates (+0.254 V), not for a donor of very low potential such as cytochrome c3.
- **Some of the lost growth on thiosulfate may be real** (see the tests).
- **Seven of the twelve never ran backwards** in the corrected models (rxn08167 could not, because #11 had closed it), and four of those are in none
  of them. They are included because they close the same loops.

## Tests

**The first nine** (all but rxn00145, rxn48583 and rxn48586). Models rebuilt from their gene content with the v7.0 templates, #11 and #22, without and with
the nine:

| Rebuilt models | n | Make ATP from nothing | Grow on glucose | Glucose growth, median change (range) | Complete-medium growth, median change (range) |
|---|---|---|---|---|---|
| Corrected gapfiller: all 97 models that depended on the nine | 97 | 0 -> 0 | 97 -> 97 | 0.0% (-34% to +17%) | -3.5% (-33% to +18%) |
| Corrected gapfiller: 40 random of the 189 that only grew slower without them | 40 | 0 -> 0 | 40 -> 40 | 0.0% (-2% to +1%) | -0.6% (-42% to +21%) |
| Corrected gapfiller: 60 random others | 60 | 0 -> 0 | 60 -> 60 | 0.0% (-1% to +11%) | 0.0% (-18% to +19%) |
| Corrected gapfiller: bacteria of #22 | 67 | 0 -> 0 | 67 -> 67 | 0.0% (-2% to +1%) | 0.0% (-3% to +11%) |
| Corrected gapfiller: archaea of #22 | 30 | 0 -> 0 | 30 -> 30 | 0.0% (-3% to 0.0%) | 0.0% (-16% to 0.0%) |
| Original gapfiller: leaky | 100 | 19 -> 15 | 100 -> 100 | 0.0% (-58% to 0.0%) | 0.0% (-45% to +11%) |
| Original gapfiller: healthy | 60 | 2 -> 1 | 60 -> 60 | 0.0% (-58% to +1%) | 0.0% (-18% to +3%) |

- **Corrected gapfiller:** ModelSEEDpy with cshenry/ModelSEEDpy#110 and the two fixes of cshenry/ModelSEEDpy#116; the "#22" rows use our prototypes of those
  two fixes, as in [README.md](README.md). **Original gapfiller:** the October 2026 version without them.
- **Models that depended on the nine:** closing the nine in the 9,995 saved models, without rebuilding, stops growth on at least one medium in 97. All 97 were rebuilt and
  all grow on glucose. Growth on the complete medium falls, because the free electron sink is gone.
- **Carbon, nitrogen, phosphorus and sulfur sources (329 Biolog media), first three groups:** 19 growth calls are lost and 17 gained, in 197 models.

**rxn00145, rxn48583 and rxn48586.** Models rebuilt with the corrected gapfiller and all open pull requests here (#9, #11 to #22) plus the nine, without and with
the three:

| Rebuilt models | n | Run one of the three backwards on glucose | Make ATP from nothing | Grow on glucose | Glucose growth, median change (range) | Complete-medium growth, median change (range) |
|---|---|---|---|---|---|---|
| Random models that ran rxn48586 backwards | 100 | 33 -> 0 | 0 -> 0 | 100 -> 100 | 0.0% (-27% to +46%) | 0.0% (-75% to +46%) |
| Random sample: 200 of all models, 60 more archaea | 260 | 32 -> 0 | 0 -> 0 | 260 -> 260 | 0.0% (-72% to +21%) | 0.0% (-80% to +15%) |

- **All 357 models grow and none makes ATP from nothing.** Of the 29 drops in growth of more than 5% (either medium), 25 are in
  models that had used one of the three backwards.
- **Sulfur sources:** growth on tetrathionate as the only sulfur source is lost in 25 of the 100 and 22 of the 260 models, and on thiosulfate in 20 and 17.
  None of the 25 has a gene for a tetrathionate reaction. 14 of the 20 have one for rxn05733, which makes cysteine from thiosulfate, so some of them may really grow on it.
- **Part of the flux moves to rxn48579** (sulfite reduction with cytochrome c), which 10 of the 100 and 12 of the 260 models use on glucose with the three closed, against
  0 and 6 without. None of the new users has a gene for it. Its real donor is the low-potential cytochrome c3; with the cytochrome c of the templates
  the step is about 210 kJ/mol uphill. The error there is the donor, not the direction, so it is left for a separate change.
- **Not tested:** #22 plus this change alone. These builds had the cytochrome c counts of #14, and all tests here include #11.
- Over all 329 Biolog media, 48 growth calls are lost and 3 gained in the 100 models, 55 and 10 in the 260.

v5.0 and v6.0 get the same edits but were not tested.

## What this change does not do

- **It does not replace the gapfiller fixes.** With the original gapfiller and the nine, 16 of the 160 models still leak: 15 through reactions that #14 or #15
  corrects, and one through rxn00145. Rebuilt with rxn00145 closed too, that one no longer leaks.
- **It does not correct the cytochrome c counts.** rxn48583 and rxn48586 carry 4 and 7 where the electron balance needs 8 and 14; #14 corrects them, and
  rxn48585 and rxn48579, in v7.0. With the counts of today, at least three cycles reduce cytochrome c with electrons from nowhere. This change closes
  one (rxn48586 and rxn00023 forward, rxn48583 backwards). The others need #14: rxn00023 forward with rxn48585 backwards, and rxn48579 with
  the nitrite and sulfite reductases (rxn13746, rxn13734, rxn03978).
- **It leaves other sinks for electrons from cytochrome c as they are**, rxn48579 above all (see the tests). rxn00023 and rxn48585 run backwards in none of
  the 260 models on glucose; two use rxn00267 and one rxn07494.
