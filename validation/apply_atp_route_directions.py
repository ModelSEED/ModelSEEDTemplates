#!/usr/bin/env python
"""Set eight reactions to their physiological (database) directions, in every template that carries them (Archaea,
GramNeg, GramPos and Core of templates/v5.0, v6.0 and v7.0; templates/legacy is not touched). All eight are reversible
('=') in the templates. Run backwards, each let gapfilled hydrogenotrophic methanogen models form ATP from organic
compounds without methanogenesis, or save the ATP of a biosynthetic step, by running an uphill step (dG'0 from
eQuilibrator as stored in the ModelSEED database, in the direction used).

  glutamate-proline node
  rxn00503 (database '>')  1-pyrroline-5-carboxylate (P5C) + NAD+ + 2 H2O -> L-glutamate + NADH + H+       (EC 1.2.1.88)
  rxn00504 (database '>')  P5C + NADP+ + 2 H2O -> L-glutamate + NADPH + H+                                 (EC 1.2.1.88)
  rxn00929 (database '<')  L-proline + NAD+ <- P5C + NADH + 2 H+                                           (EC 1.5.1.2)
  rxn00931 (database '<')  L-proline + NADP+ <- P5C + NADPH + 2 H+                                         (EC 1.5.1.2)
     The P5C dehydrogenase is a non-phosphorylating aldehyde dehydrogenase. Run backwards (+61 kJ/mol) it reduces
     glutamate to P5C without the ATP that proline biosynthesis spends in glutamate 5-kinase (rxn00179) before
     glutamyl-phosphate reductase (rxn02373). With the P5C reductase open towards oxidation as well (+39 kJ/mol with
     NADP+), glutamate and proline interconvert without ATP in both directions. In gapfilled Methanobacterium the
     reversed, gene-less rxn00503 formed ATP without methanogenesis: ethanol + glutamate -> acetate + proline, the
     substrate-level ATP of the ethanol oxidation kept because the glutamate reduction cost none. In the database
     directions proline is made from glutamate only through glutamate 5-kinase, and degraded only through the proline
     dehydrogenases (rxn13741, quinone; rxn09188, FAD) and the P5C dehydrogenase.

  succinate oxidation by NAD+
  rxn00284 (database '<')  succinate + NAD+ <- fumarate + NADH + H+                                        (EC 1.3.1.6)
  rxn13251 (not in the database; '>' here)  fumarate + (S)-dihydroorotate -> succinate + orotate        (EC 1.3.98.1)
     Both were gene-less in the methanogen models and ran as succinate dehydrogenases (+59 and +55 kJ/mol). With
     sulfite as the electron sink they formed ATP from succinate (succinate + sulfite -> pyruvate + CO2 + H2S) at
     16 kJ per ATP, a third of what ATP synthesis needs. Closing rxn00284 alone moved the route to rxn13251 with the
     NAD-linked dihydroorotate dehydrogenase rxn01361. Succinate stays oxidisable through the quinone-linked succinate
     dehydrogenases.

  methionine
  rxn00453 (database '>')  O-acetyl-L-homoserine + methanethiol -> L-methionine + acetate + H+             (EC 2.5.1.49)
     Run backwards (+60 kJ/mol, gene-less), with the methanogens' methionine synthesis from methyl-H4MPT, it formed
     methanethiol from H2, CO2 and H2S and kept the sodium pumping of methyl transfer (Mtr) without methyl-CoM
     reductase.

  phosphoenolpyruvate
  rxn00251 (database '<')  oxaloacetate + phosphate + H+ <- phosphoenolpyruvate + CO2 + H2O                (EC 4.1.1.31)
     PEP carboxylase is anaplerotic and irreversible in vivo (-46 kJ/mol). Run backwards it makes PEP from oxaloacetate
     without the ATP that PEP synthase or PEP carboxykinase spends, which raised gluconeogenic yields.

The edit follows the earlier direction fixes: '>' sets direction and GapfillDirection '>', lower_bound 0, maxrevflux 0.0;
'<' sets direction and GapfillDirection '<', upper_bound 0, maxforflux 0.0. Penalties, costs, type, reagents and
complexes are unchanged. The script stops if a stored entry is not written the way round given above, or if no known
serialization reproduces a file's current bytes.

    python validation/apply_atp_route_directions.py            # edit in place
    python validation/apply_atp_route_directions.py --check    # verify only; exit 1 if not applied
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TROOT = os.path.join(os.path.dirname(HERE), "templates")
FILES = (
    "v5.0/ArchaeaModelTemplateV5.json", "v5.0/GramNegModelTemplateV5.json", "v5.0/GramPosModelTemplateV5.json",
    "v5.0/CoreModelTemplateV5.json",
    "v6.0/ArchaeaTemplateV6.json", "v6.0/GramNegModelTemplateV6.json", "v6.0/GramPosModelTemplateV6.json",
    "v6.0/Core-V5.2.json",
    "v7.0/ArchaeaTemplateV6.json", "v7.0/GramNegModelTemplateV7.json", "v7.0/GramPosModelTemplateV7.json",
    "v7.0/Core-V6.json",
)
# reaction -> (physiological direction, compound that must be a reactant as stored, compound that must be a product)
SPEC = {
    "rxn00503_c": (">", "cpd02431_c", "cpd00023_c"),
    "rxn00504_c": (">", "cpd02431_c", "cpd00023_c"),
    "rxn00929_c": ("<", "cpd00129_c", "cpd02431_c"),
    "rxn00931_c": ("<", "cpd00129_c", "cpd02431_c"),
    "rxn00284_c": ("<", "cpd00036_c", "cpd00106_c"),
    "rxn13251_c": (">", "cpd00106_c", "cpd00036_c"),
    "rxn00453_c": (">", "cpd00790_c", "cpd00060_c"),
    "rxn00251_c": ("<", "cpd00032_c", "cpd00061_c"),
}
TARGET = {">": {"direction": ">", "GapfillDirection": ">", "lower_bound": 0, "maxrevflux": 0.0},
          "<": {"direction": "<", "GapfillDirection": "<", "upper_bound": 0, "maxforflux": 0.0}}
SERIALIZATIONS = (("default", {}, ""), ("indent4", {"indent": 4}, ""), ("indent2", {"indent": 2}, ""),
                  ("default+nl", {}, "\n"), ("indent4+nl", {"indent": 4}, "\n"), ("indent2+nl", {"indent": 2}, "\n"))


def detect_format(raw, t):
    for name, kw, tail in SERIALIZATIONS:
        if (json.dumps(t, **kw) + tail).encode() == raw:
            return name, kw, tail
    raise SystemExit("no known serialization reproduces the current bytes; refusing to write")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    bad = 0
    for rel in FILES:
        path = os.path.join(TROOT, rel)
        if not os.path.exists(path):
            print(f"{rel}: no such file")
            continue
        raw = open(path, "rb").read()
        t = json.loads(raw)
        fmt = None if a.check else detect_format(raw, json.loads(raw))
        changed = []
        for r in t["reactions"]:
            if r["id"] not in SPEC:
                continue
            d, react, prod = SPEC[r["id"]]
            st = {x["templatecompcompound_ref"].split("/")[-1]: x["coefficient"] for x in r["templateReactionReagents"]}
            if not (st.get(react, 0) < 0 and st.get(prod, 0) > 0):
                raise SystemExit(f"{rel}: {r['id']} is not stored as {react} -> {prod}: {st}")
            tgt = TARGET[d]
            if all(r.get(k) == v for k, v in tgt.items()):
                continue
            if a.check:
                print(f"{rel}: {r['id']} NOT applied ({r['direction']})")
                bad += 1
                continue
            changed.append(f"{r['id']} {r['direction']}->{d}")
            r.update(tgt)
        if a.check:
            continue
        if not changed:
            print(f"{rel}: nothing to change")
            continue
        name, kw, tail = fmt
        open(path, "wb").write((json.dumps(t, **kw) + tail).encode())
        print(f"{rel} ({name}): {', '.join(changed)}")
    if a.check:
        print("all applied" if not bad else f"{bad} entries not applied")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
