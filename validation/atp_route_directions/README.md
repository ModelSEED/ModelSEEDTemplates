# Eight reactions to their physiological directions: validation

`../apply_atp_route_directions.py` gives eight reactions a fixed direction in the Archaea, GramNeg, GramPos and Core
templates of v5.0, v6.0 and v7.0. All eight are reversible ('=') in the templates. The new direction is the database
direction where the database has one; rxn13251 is not in the database. Its docstring gives each reaction's equation and
dG'0.

| Reaction | New direction | Run the other way, it... |
|---|---|---|
| rxn00503, rxn00504 (P5C dehydrogenase, NAD/NADP) | `>` | reduces glutamate to P5C without the ATP of glutamate 5-kinase (rxn00179); +61 kJ/mol |
| rxn00929, rxn00931 (P5C reductase, NAD/NADP) | `<` | oxidises proline with NAD(P)+, so glutamate and proline interconvert without ATP; +39 kJ/mol |
| rxn00284 (fumarate reductase, NADH) | `<` | oxidises succinate with NAD+; +59 kJ/mol |
| rxn13251 (fumarate-dependent dihydroorotate dehydrogenase) | `>` | oxidises succinate with orotate; +55 kJ/mol |
| rxn00453 (O-acetylhomoserine thiol-lyase) | `>` | makes methanethiol from methionine; +60 kJ/mol |
| rxn00251 (PEP carboxylase) | `<` | makes PEP from oxaloacetate without the ATP of PEP synthase; irreversible in vivo (-46 kJ/mol) |

## Where the problem showed

The communities of a hydrogenotrophic biomethanation reactor were modelled with the codif-curated fork of these
templates. Those templates carry earlier direction fixes, gapfilling is ATP-safe, and the methanogens are curated. In
these communities the methanogen models formed ATP from organic compounds handed over by other members, without
methanogenesis. Each route ran through one of these reactions, gene-less and gapfilled, in its uphill direction:
- **Methanobacterium:** ethanol + glutamate -> acetate + proline. The glutamate was reduced by rxn00503 run backwards,
  so it cost no ATP.
- **Methanobacterium:** succinate + sulfite -> pyruvate + CO2 + H2S, through rxn00284 or rxn13251 as a succinate
  dehydrogenase. This releases 16 kJ per ATP formed, a third of what ATP synthesis needs.
- **Methanobacteriaceae:** methanethiol from H2/CO2/H2S through rxn00453 run backwards, with methyl transfer (Mtr) and
  no methyl-CoM reductase.
- **PEP carboxylase** run backwards saved the ATP of gluconeogenesis.

A hydrogenotrophic methanogen forms ATP only through methanogenesis (Thauer et al. 2008). With the eight directions,
the codif pipeline's members form none without methanogenesis. The one exception is Methanothermobacter.1, which
ferments sugars through gene-backed steps. The remaining gene-less shortcuts (rxn13734 backwards and rxn00430) are
closed per member. Growth with methanogenesis and ATP per CH4 (0.5) are unchanged (`codif_pipeline_scan.json`).

## Gapfilling against `main` and this branch (`gapfill_check.py` -> `gapfill_check.json`)

**Set-up.**
- **Drafts:** the nine hydrogenotroph drafts were built with MSBuilder on `main`'s v7.0 ArchaeaTemplateV6.json, with
  RAST functions split.
- **Gapfilling:** each draft was gapfilled on a Wolfe medium with H2/CO2 (`wolfe_h2co2_medium.json`), against `main` and
  against this branch, each time with the ATP-correction 'empty' test on the same side's Core template.
- **`atp_without_ch4`:** the ATP hydrolysis test, with methyl-CoM reductase and CH4 export closed, biomass 0, and every
  exchange open for uptake at 10 mmol/gDW/h. O2, H2O2, nitrate, nitrite, N2O and NO are left out.
- **"Uses (against)":** which of the eight reactions carry flux against the branch direction at that optimum.

| Draft | Growth, main | Growth, branch | atp_without_ch4, main | atp_without_ch4, branch | Uses (against), main | Uses (against), branch |
|---|---|---|---|---|---|---|
| Methanobacterium.1 | 1.983 | 1.979 | 73.2 | 67.5 | rxn00503 | - |
| Methanobacterium.2 | 2.428 | 2.421 | 208.6 | 208.6 | - | - |
| Methanobacterium.3 | 3.276 | 3.276 | 295.8 | 295.8 | - | - |
| Methanobacterium.4 | 0.945 | 0.940 | 75.0 | 75.0 | - | - |
| Methanobacterium.6 | 1.240 | 1.218 | 105.7 | 105.7 | - | - |
| Methanobacterium.16 | 2.509 | 2.502 | 200.6 | 200.6 | - | - |
| Methanobacteriaceae.1 | 2.774 | 2.763 | 242.5 | 235.8 | rxn00453, rxn00284 | - |
| Methanothermobacter.1 | 2.802 | 2.796 | 517.6 | 517.6 | rxn00251, rxn00931 | - |
| Methanoculleus.1 | 0.328 | 0.328 | 0.0 | 0.0 | - | - |

**What the table shows.**
- On the branch, no model uses any of the eight reactions against its new direction.
- Growth changes by at most 1.8%.
- No model forms ATP with every uptake closed, on either side (`sealed_atp` 0).

**What these directions do not fix on `main`.** Methanogen models built on `main` form 0-518 ATP without methanogenesis
through many other routes, so the totals barely move. Those routes come from three sources:
- other reversible directions;
- the missing H2-dependent heterodisulfide reductase (rxn42401 is not in the Archaea template, so these drafts do not make
  methane from H2 at all);
- the general anabolic/catabolic reversibility of the methanogens' central metabolism.

The fork removes those routes with further fixes and curation. This change only takes the eight uphill directions off
every route, as it does in the curated pipeline.
