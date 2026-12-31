#!/usr/bin/env python
"""Restrict six template reactions to their forward direction in the Archaea, GramNeg and GramPos templates of
v5.0, v6.0 and v7.0. The Core templates hold none of them and are not rewritten.

Each was reversible. Run backwards, each lets a model skip a step that costs a cell ATP
(validation/shortcut_directions/README.md):

  rxn00606  trehalose-6-phosphate hydrolase: free sugars to UDP-glucose without UTP
  rxn09487  1-pyrroline-5-carboxylate dehydrogenase (NADP, written with glutamate 5-semialdehyde): glutamate to proline and ornithine without glutamate 5-kinase's ATP
  rxn06798, rxn02798, rxn02444, rxn00925
            sulfatases (sulfatide, estrone sulfate, dehydroepiandrosterone sulfate, aryl sulfate): with a reversed
            sulfotransferase, sulfate to PAPS without the two ATP of sulfate activation

Edited fields: direction and GapfillDirection '>', lower_bound 0, maxrevflux 0.0. Penalties, costs, upper bounds,
forward fluxes and stoichiometry stay as they are.

Each file keeps the serialization it already has, so the diff touches only the edited reactions: json.dumps() on one
line, or json.dumps(indent=4); no trailing newline. The script first checks that this reproduces the current bytes,
that every reaction is stored in the expected orientation and that its bounds are the ones on main or the edited ones,
and stops if not. It can be run again after a merge conflict: keep the other side's version of the file, then run it.

    python validation/apply_shortcut_directions.py            # edit the templates in place
    python validation/apply_shortcut_directions.py --check    # verify only; exit 1 if not applied
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TDIR = os.path.join(os.path.dirname(HERE), "templates")
# reaction: (a reactant, a product), to check that the template stores it the way round intended here
REACTIONS = {
    "rxn00606": ("cpd00523_c", "cpd00079_c"),    # trehalose 6-phosphate -> glucose-6-phosphate
    "rxn09487": ("cpd00858_c", "cpd00023_c"),    # glutamate 5-semialdehyde -> glutamate
    "rxn06798": ("cpd12830_c", "cpd01743_c"),    # sulfatide -> cerebroside
    "rxn02798": ("cpd01669_c", "cpd00362_c"),    # estrone 3-sulfate -> estrone
    "rxn02444": ("cpd02774_c", "cpd00904_c"),    # dehydroepiandrosterone sulfate -> dehydroepiandrosterone
    "rxn00925": ("cpd01471_c", "cpd00127_c"),    # aryl sulfate -> phenol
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
        print("%-36s %d of %d already forward" % (f, len(forward), len(hits)))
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
