# Six reactions restricted to forward: validation

`../apply_shortcut_directions.py` sets six reactions from reversible to forward in the Archaea, GramNeg and GramPos templates of v5.0, v6.0 and
v7.0 (four fields each: `direction` and `GapfillDirection` `>`, `lower_bound` 0, `maxrevflux` 0.0). The Core templates hold none of them. Bare numbers such
as #22 are pull requests in this repository.

None of the six makes ATP from nothing by itself, which is what #15, #22 and #23 are about. Run backwards, each lets a model skip a step that costs a
cell ATP, and gapfilling, which looks for the cheapest route to growth, finds it.

| Reaction | Enzyme | Forward (now the only direction) | Backwards it lets a model skip |
|---|---|---|---|
| rxn00606 | trehalose-6-phosphate hydrolase | H2O + trehalose 6-phosphate -> D-glucose + D-glucose-6-phosphate | phosphorylating glucose and spending UTP to make UDP-glucose: with rxn00605 backwards, glucose + UDP -> UDP-glucose + H2O |
| rxn09487 | 1-pyrroline-5-carboxylate (P5C) dehydrogenase, NADP, written with glutamate 5-semialdehyde (as EC 1.2.1.88; not ProA, EC 1.2.1.41) | H2O + NADP + L-glutamate 5-semialdehyde -> NADPH + L-glutamate + 2 H+ | the ATP of glutamate 5-kinase (rxn00179), on the way to proline |
| rxn06798 | sulfatide sulfatase | H2O + sulfatide -> sulfate + H+ + cerebroside | the two ATP of sulfate activation: with rxn06558 backwards, sulfate + PAP -> PAPS + H2O |
| rxn02798 | estrone sulfatase | H2O + estrone 3-sulfate -> sulfate + H+ + estrone | the same, with rxn01690 backwards |
| rxn02444 | dehydroepiandrosterone (DHEA) sulfatase | H2O + DHEA sulfate -> sulfate + H+ + DHEA | the same, with rxn02445 backwards |
| rxn00925 | aryl sulfatase | H2O + aryl sulfate -> sulfate + H+ + phenol | the same, with rxn05946 backwards |

| Reaction | Database | BiGG, forward only of all with it | Models with it | of these, with a gene | Run it backwards on glucose | of these, with a gene |
|---|---|---|---|---|---|---|
| rxn00606 | `?` | TRE6PH 75/75 | 2,792 | 1,128 | 1,966 | 304 |
| rxn09487 | `>` | PYR5CDm 6/6; with NAD and P5C, P5CD 80/80 and P5CDm 12/12 | 737 | 0 | 735 | 0 |
| rxn06798 | `?` | ARSA 3/3, ARSA_cho 2/2 | 0 | 0 | 0 | 0 |
| rxn02798 | `?` | STS2 5/5, STS2r 3/3 | 2,381 | 2,381 | 0 | 0 |
| rxn02444 | `>` | STS1 4/4, STS1r 3/3 | 0 | 0 | 0 | 0 |
| rxn00925 | `?` | none found | 0 | 0 | 0 | 0 |

- **Database:** the direction in ModelSEEDDatabase v2.2.0; `?` means it gives none. Later commits give `=` for rxn00606.
- **BiGG:** models in which the lower bound is 0, out of all that have the reaction (BiGG API, 2026-12-30). 65 of the 75 with TRE6PH are *E. coli* or *Shigella*;
  the entries for the sulfatases (human, mouse, hamster), PYR5CDm and P5CDm are from eukaryotes.
- **Models:** 9,995 models built from BV-BRC genomes with the corrected gapfiller (cshenry/ModelSEEDpy#110 and #116) on the v7.0 templates with #11. "Backwards"
  is in the minimal-flux solution on glucose. Together 2,448 of them run rxn00606 or rxn09487 backwards. `evidence.tsv` holds the table.

## Why forward only

**rxn00606.** The hydrolase of trehalose uptake (*E. coli* TreC, PubMed 8083158 [1]).
- Of the 1,966 models that run it backwards, 1,965 turn the product into UDP-glucose through a trehalose-6-phosphate synthase that also runs backwards (rxn00605 in 1,947, rxn12303 in 18).
- That route, glucose + UDP -> UDP-glucose + H2O, is 20 to 25 kJ/mol uphill (eQuilibrator [2]: 25 in ModelSEEDDatabase v2.2.0, 20 in its commit 326bd9dd). At 10 mM glucose and the
  1.8 mM UDP measured in *E. coli*, equilibrium allows about 1 to 7 nM UDP-glucose; the cell holds 2.5 mM [3].
- We found no organism that runs it. Glycosidases can be pushed backwards at molar sugar and low water activity, which is not a condition in cells.

**rxn09487.** An aldehyde dehydrogenase: it oxidizes the semialdehyde from proline breakdown to glutamate. IUBMB calls EC 1.2.1.88 irreversible. It is not ProA, the reductase of proline synthesis, which works on
glutamyl phosphate (rxn02373) and stays as it is.
- The reverse is about 51 kJ/mol uphill (eQuilibrator, v2.2.0). With the glutamate, NADPH and NADP of *E. coli* on glucose [3] it runs only while free
  semialdehyde stays under about 10 nM.
- Aldehyde dehydrogenases reduce activated acids only [4]. The rat liver enzyme, tested with NADH, runs this reverse, "if the reverse reaction occurs", at 1/15,000 of the forward rate [5].
- *Salmonella* mutants without the kinase route need proline [6], although *Salmonella* has a P5C dehydrogenase (PutA).
- The reaction has no gene association in the templates, so every model that has it got it from gapfilling. Its NAD twin rxn00183 is already forward (`direction` `>`; its
  `GapfillDirection` is still `=`, which this change leaves alone).
- The database gives `>`. Its source reaction is yeast's PYR5CDm, which is forward only in BiGG.

**rxn06798, rxn02798, rxn02444, rxn00925.** Sulfate esters do not form from free sulfate.
- Hydrolysis of methyl sulfate releases 37 kJ/mol at pH 7; its authors say this helps to explain why cells spend two ATP to activate sulfate [7]. We extend the value to these four.
- Coupled to a reversed sulfotransferase, each one turns sulfate and PAP into PAPS, about 90 kJ/mol uphill (rxn00359 reversed, eQuilibrator, v2.2.0). Cells spend two ATP on that
  (rxn00379 and rxn00361).
- **They belong together.** #14 closes the direct shortcut, rxn00359. In an earlier test 5 of 260 models then ran rxn06798 backwards, and with that one closed too the same 5 ran rxn02798 (4) or
  rxn02444 (1). With all four closed they activate sulfate with ATP. No model has used rxn00925; it is closed on the same chemistry.

## Tests

360 of those 9,995 genomes' models were built again from their gene content on the v7.0 templates, with the corrected gapfiller, without and with the six: once on
`main` as it is (2294299) and once on `main` with all open pull requests (#9, #11 to #23, at their heads of 2026-12-30). 260 were drawn before, for another test: 200 at random and
60 more archaea. The other 100 were drawn at random from the models that had run one of the six backwards.

| Templates | Rebuilt models | n | Run one of the six backwards on glucose | Make ATP from nothing | Grow on glucose | Glucose growth, median change (range) | Complete-medium growth, median change (range) | Biolog media with growth, mean |
|---|---|---|---|---|---|---|---|---|
| `main` | random | 260 | 83 -> 0 | 0 -> 0 | 260 -> 260 | 0.0% (-7% to +4%) | 0.0% (-8% to +12%) | 13.7 -> 13.9 |
| `main` | ran one backwards | 100 | 92 -> 0 | 0 -> 0 | 100 -> 100 | 0.0% (-2% to +59%) | 0.0% (-18% to +22%) | 10.9 -> 11.6 |
| `main` and all open pull requests | random | 260 | 98 -> 0 | 0 -> 0 | 260 -> 260 | 0.0% (-67% to +3%) | 0.0% (-5% to +11%) | 13.4 -> 13.6 |
| `main` and all open pull requests | ran one backwards | 100 | 89 -> 0 | 0 -> 0 | 100 -> 100 | -0.2% (-2% to +2%) | -0.2% (-44% to +11%) | 10.5 -> 11.3 |

- **All 720 models with the six closed grow, and none makes ATP from nothing.** The zeros in the backwards column follow from the edit; growth is what is tested.
- **The gapfiller now adds the enzymes that the shortcuts had replaced.** Of the 150 models on `main` that had run rxn00606 backwards, those with phosphoglucomutase (rxn00704) go from 26 to 106 and those
  with UTP-glucose-1-phosphate uridylyltransferase (rxn00213) from 74 to 113; with all pull requests, 24 to 142 and 80 to 118 of 161. With all pull requests, ATP sulfurylase (rxn00379) carries flux in all 9 that had used rxn06798.
- **For glutamate to proline the change works best together with #21.** Glutamate 5-kinase (rxn00179) carries flux in 23 of the 40 models on `main` that had used rxn09487 (0 before). Of the other 17, 16 run its P5C sibling rxn00503
  backwards, which skips the same ATP and which #21 closes; over all 360 models, rxn00503 backwards goes from 126 to 132. With all pull requests the kinase carries flux in 31 of 46 and the other 15 make proline from ornithine.
- **Growth on other media rises.** Over 329 Biolog media, 5 growth calls are lost and 113 gained on `main`, 18 and 147 with all pull requests, 253 of the 260 gains in models that had used a shortcut. rxn00606
  backwards needs free glucose, and a model without the UTP route has no other source of UDP-glucose. Of the models that had run it, those that grow on pyruvate go from 43 to 58 of 150 on `main` and from 52 to 75 of 161 with all pull requests.
- **The two largest drops in glucose growth (-67% and -17%) are in models that had run none of the six.** Closing a reaction also changes the list that the gapfiller searches, and it can settle on another
  solution. Growth on glucose changes by more than 1% in 25 of the 720 pairs.

## Weaker points

- **rxn00606 is close to equilibrium by itself** (about 9 kJ/mol), and the database gives it no direction. The case rests on what the models do with it, not on the single step.
- **rxn09487:** we found no assay of the reverse on a bacterial or archaeal enzyme. Glutamate to proline with two NADPH is near equilibrium under standard conditions and favorable at the NADPH/NADP
  ratio of *E. coli*, so energetics alone do not exclude the route, if the intermediate stays at nanomolar level. The rat enzyme and the *Salmonella* mutants argue against it.
- **The four sulfatases:** the energy is extrapolated from methyl sulfate. eQuilibrator has no usable value for them (an uncertainty of 70,000 kJ/mol, or a compound it lacks). For three of the four
  every BiGG model with the exact reaction is forward only, but Recon3D and two CHO models leave some other steroid sulfatases reversible (STS4r, RE0908C, RE0918C).
- **Three of the four sulfatases are in none of the 9,995 models.** They matter once #14 closes rxn00359.
- **Other reactions of the same kind stay open:** the trehalose-6-phosphate synthases and phosphorylase (rxn00605, rxn12303, rxn01561, rxn04020), the P5C dehydrogenases rxn00503 and rxn00504 (closed by #21), and ten more reactions that release sulfate
  (rxn00846, rxn02301, rxn02511, rxn02512, rxn01170, rxn00384, rxn01441, rxn01415, rxn01055, rxn01866). In the tests with all open pull requests one model each runs rxn12303 and
  rxn04020 backwards, the same number as without the six. On `main` 5 of the 360 rebuilt models still run rxn00605 backwards and 6 rxn04020 (none before), and trehalase (rxn00007, which #22 closes) goes from 5 to 12. None of the ten runs backwards in any model, and in the
  GramNeg template none of them shares its ester with a reaction that makes PAPS.
- **Existing models should be rebuilt, not edited.** Closing rxn00606 in a saved model usually stops growth on glucose: 78 of the 100 models that we could test (of 300 reloaded, those that reproduced their recorded growth). The model lacks the UTP route that
  the shortcut had replaced; adding phosphoglucomutase and UTP-glucose-1-phosphate uridylyltransferase brings back at least 95% of growth in 77 of the 78.
- **v5.0 and v6.0** get the same edits but were not tested.

## Provenance

- **Where it comes from:** a validation of 10,000 genome-scale models, https://github.com/freiburgermsu/prFBA/tree/hardware-aware-alignment-dispatch/gem_flux_validation (branch `hardware-aware-alignment-dispatch`). `PANEL10K_DESIGN.md` ("Corrected templates") tells how the
  reactions were found and what was decided when.
- **Review:** `data/tpl_review/review_results.json` there holds three independent attempts to refute the case for rxn00606, rxn06798 and rxn09487, with sources, searches that found nothing
  and gaps. None refuted it.
- **Test:** `scripts/p10k_templates.py` (sets base, basesix, open, opensix), `scripts/p10k_six_compare.py`, `data/tpl_review/six_directions_test.json`, `six_counts.json` and `six_units.txt` (the 360 models), and `data/panel10k_release` for the function sets of all test models. ModelSEEDpy
  601c1ce (branch `p10k-gapfill-fixes` of freiburgermsu/ModelSEEDpy), ModelSEEDDatabase e8446e3e, Gurobi 13.0.1.
- **Already in use:** the finished panel (52,523 models) was built with these limits, together with the pull requests open on 2026-12-23, except for parts of #14 and #20 that `PANEL10K_DESIGN.md` names.

## References

1. Rimmele M, Boos W (1994) Trehalose-6-phosphate hydrolase of *Escherichia coli*. J Bacteriol 176:5654-5664. doi:10.1128/jb.176.18.5654-5664.1994
2. Beber ME et al. (2022) eQuilibrator 3.0: a database solution for thermodynamic constant estimation. Nucleic Acids Res 50:D603. doi:10.1093/nar/gkab1106
3. Bennett BD et al. (2009) Absolute metabolite concentrations and implied enzyme active site occupancy in *Escherichia coli*. Nat Chem Biol 5:593. doi:10.1038/nchembio.186
4. Heider J, Hege D (2025) The aldehyde dehydrogenase superfamilies: correlations and deviations in structure and function. Appl Microbiol Biotechnol 109:106. doi:10.1007/s00253-025-13467-5
5. Small WC, Jones ME (1990) Pyrroline 5-carboxylate dehydrogenase of the mitochondrial matrix of rat liver. Purification, physical and kinetic characteristics. J Biol Chem 265:18668. doi:10.1016/S0021-9258(17)44804-6
6. Kuo TT, Stocker BAD (1969) Suppression of proline requirement of *proA* and *proAB* deletion mutants in *Salmonella typhimurium* by mutation to arginine requirement. J Bacteriol 98:593. doi:10.1128/jb.98.2.593-598.1969
7. Wolfenden R, Yuan Y (2007) Monoalkyl sulfates as alkylating agents in water, alkylsulfatase rate enhancements, and the "energy-rich" nature of sulfate half-esters. PNAS 104:83. doi:10.1073/pnas.0609644104
