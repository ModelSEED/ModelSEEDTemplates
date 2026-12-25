#!/usr/bin/env python
"""Restrict 26 template reactions to their forward direction in the Archaea, GramNeg and GramPos
templates of v5.0, v6.0 and v7.0. The Core templates hold none of them and are not rewritten.

Each was reversible and can close an ATP-generating loop when it runs backwards
(validation/gapfill_loop_directions/README.md).

  hydrolases   rxn00362 CMP nucleosidase            rxn00131 AMP nucleosidase
               rxn00940 NMN nucleosidase            rxn00797 uridine nucleosidase
               rxn02154 deamido-NAD+ pyrophosphatase
               rxn00697 ADP-glucose pyrophosphatase rxn01375 ADP-ribose pyrophosphatase
               rxn00232 acetyl-adenylate hydrolase  rxn00007 trehalase
  redox        rxn00749 acetaldehyde:PQQ oxidoreductase
               rxn08166 L-aspartate oxidase (ubiquinone)
               rxn13647 nitrite reductase (ubiquinol)
               rxn13648 nitrite reductase (menaquinol)
  transport    rxn05563 glucose-6-phosphate:phosphate antiport

Twelve more: eight relatives of rxn05563 and rxn08166 that can close the same loops, and four reactions that
take electrons from cytochrome c when they run backwards (validation/gapfill_loop_directions/FOLLOW_UP.md):

  transport    rxn05554 fructose-6-phosphate:phosphate antiport
               rxn05562 glucose-1-phosphate:phosphate antiport
               rxn08879 mannose-6-phosphate:phosphate antiport
  redox        rxn08167, rxn13760, rxn13761 L-aspartate oxidase (menaquinone-8, menaquinone-7,
               methylmenaquinone-7)
               rxn08168 L-aspartate oxidase (fumarate)   rxn05227 L-aspartate oxidase (FAD)
  cytochrome c rxn00146 D-lactate dehydrogenase        rxn00145 L-lactate dehydrogenase
               rxn48583 thiosulfate oxidation to sulfate
               rxn48586 tetrathionate oxidation to sulfate

Edited fields: direction and GapfillDirection '>', lower_bound 0, maxrevflux 0.0. Penalties,
costs, upper bounds, forward fluxes and stoichiometry stay as they are.

Each file keeps the serialization it already has, so the diff touches only the edited reactions:
json.dumps() on one line, or json.dumps(indent=4); no trailing newline. The script first checks
that this reproduces the current bytes, that every reaction is stored in the expected orientation
and that its bounds are the ones on main or the edited ones, and stops if not.

    python validation/apply_gapfill_loop_directions.py            # edit the templates in place
    python validation/apply_gapfill_loop_directions.py --check    # verify only; exit 1 if not applied
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TDIR = os.path.join(os.path.dirname(HERE), "templates")
# reaction: (a reactant, a product), to check that the template stores it the way round intended here
REACTIONS = {
    "rxn00007": ("cpd00794_c", "cpd00027_c"),    # trehalose -> glucose
    "rxn00131": ("cpd00018_c", "cpd00128_c"),    # AMP -> adenine
    "rxn00232": ("cpd03566_c", "cpd00029_c"),    # acetyl-adenylate -> acetate
    "rxn00362": ("cpd00046_c", "cpd00307_c"),    # CMP -> cytosine
    "rxn00697": ("cpd00387_c", "cpd00089_c"),    # ADP-glucose -> glucose-1-phosphate
    "rxn00749": ("cpd00071_c", "cpd00029_c"),    # acetaldehyde -> acetate
    "rxn00797": ("cpd00249_c", "cpd00092_c"),    # uridine -> uracil
    "rxn00940": ("cpd00355_c", "cpd00133_c"),    # NMN -> nicotinamide
    "rxn01375": ("cpd00251_c", "cpd00475_c"),    # ADP-ribose -> ribose 1-phosphate
    "rxn02154": ("cpd00638_c", "cpd00873_c"),    # deamido-NAD+ -> nicotinate ribonucleotide
    "rxn05563": ("cpd00079_e", "cpd00079_c"),    # glucose-6-phosphate, outside -> inside
    "rxn08166": ("cpd00041_c", "cpd03470_c"),    # aspartate -> iminoaspartate
    "rxn13647": ("cpd00075_c", "cpd00013_c"),    # nitrite -> ammonium
    "rxn13648": ("cpd00075_c", "cpd00013_c"),    # nitrite -> ammonium
    # relatives of the reactions above, and four cytochrome c reactions
    "rxn05554": ("cpd00072_e", "cpd00072_c"),    # fructose-6-phosphate, outside -> inside
    "rxn05562": ("cpd00089_e", "cpd00089_c"),    # glucose-1-phosphate, outside -> inside
    "rxn08879": ("cpd00235_e", "cpd00235_c"),    # mannose-6-phosphate, outside -> inside
    "rxn08167": ("cpd00041_c", "cpd03470_c"),    # aspartate -> iminoaspartate
    "rxn13760": ("cpd00041_c", "cpd03470_c"),    # aspartate -> iminoaspartate
    "rxn13761": ("cpd00041_c", "cpd03470_c"),    # aspartate -> iminoaspartate
    "rxn08168": ("cpd00041_c", "cpd03470_c"),    # aspartate -> iminoaspartate
    "rxn05227": ("cpd00041_c", "cpd03470_c"),    # aspartate -> iminoaspartate
    "rxn00146": ("cpd00221_c", "cpd00020_c"),    # D-lactate -> pyruvate
    "rxn00145": ("cpd00159_c", "cpd00020_c"),    # L-lactate -> pyruvate
    "rxn48583": ("cpd00268_c", "cpd00048_c"),    # thiosulfate -> sulfate
    "rxn48586": ("cpd01414_c", "cpd00048_c"),    # tetrathionate -> sulfate
}
FILES = ("v5.0/ArchaeaModelTemplateV5.json", "v5.0/GramNegModelTemplateV5.json",
         "v5.0/GramPosModelTemplateV5.json",
         "v6.0/ArchaeaTemplateV6.json", "v6.0/GramNegModelTemplateV6.json",
         "v6.0/GramPosModelTemplateV6.json",
         "v7.0/ArchaeaTemplateV6.json", "v7.0/GramNegModelTemplateV7.json",
         "v7.0/GramPosModelTemplateV7.json")
UNTOUCHED = ("v5.0/CoreModelTemplateV5.json", "v6.0/Core-V5.2.json", "v7.0/Core-V6.json")
FORWARD = {"direction": ">", "GapfillDirection": ">", "lower_bound": 0, "maxrevflux": 0.0}
REVERSIBLE = {"direction": "=", "GapfillDirection": "=", "lower_bound": -1000, "maxrevflux": 1000.0}
OPEN_FORWARD = {"upper_bound": 1000, "maxforflux": 1000}                   # required, not edited
SERIALIZATIONS = ({}, {"indent": 4})


def has(r, want):
    return all(r.get(k) == v and type(r.get(k)) is type(v) for k, v in want.items())


def stored_forward(r):
    coef = {x["templatecompcompound_ref"].rsplit("/", 1)[-1]: x["coefficient"]
            for x in r["templateReactionReagents"]}
    reactant, product = REACTIONS[r["id"].rsplit("_", 1)[0]]
    return coef.get(reactant, 0) < 0 < coef.get(product, 0)


def load(path):
    with open(path, "rb") as fh:
        raw = fh.read()
    t = json.loads(raw)
    for kw in SERIALIZATIONS:
        if json.dumps(t, **kw).encode() == raw:
            return t, kw
    raise SystemExit("%s: no known serialization reproduces the current bytes; refusing to write" % path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--templates", default=TDIR, help="templates directory")
    ap.add_argument("--check", action="store_true", help="verify only, write nothing")
    args = ap.parse_args()
    ok, todo = True, []
    for f in FILES + UNTOUCHED:
        path = os.path.join(args.templates, f)
        t, kw = load(path)
        hits = [r for r in t["reactions"] if r["id"].rsplit("_", 1)[0] in REACTIONS]
        found = sorted(r["id"] for r in hits)
        expected = [] if f in UNTOUCHED else sorted(r + "_c" for r in REACTIONS)
        if found != expected:
            raise SystemExit("%s: expected %s, found %s" % (f, expected, found))
        forward = [r["id"] for r in hits if has(r, FORWARD)]
        odd = [r["id"] for r in hits if not (has(r, FORWARD) or has(r, REVERSIBLE))
               or not has(r, OPEN_FORWARD) or not stored_forward(r)]
        if odd:
            raise SystemExit("%s: unexpected bounds or orientation, nothing written: %s" % (f, odd))
        ok &= len(forward) == len(hits)
        print("%-36s %2d of %2d already forward" % (f, len(forward), len(hits)))
        todo.append((path, t, kw, [r for r in hits if r["id"] not in forward]))
    if args.check:
        sys.exit(0 if ok else 1)
    for path, t, kw, edit in todo:
        if edit:
            for r in edit:
                r.update(FORWARD)
            with open(path, "w") as fh:
                fh.write(json.dumps(t, **kw))
            print("wrote %s (%d reactions)" % (os.path.relpath(path, args.templates), len(edit)))


if __name__ == "__main__":
    main()
