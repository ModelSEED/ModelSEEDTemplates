#!/usr/bin/env python
"""gapfill_check.py -- do the eight template directions stop gapfilled methanogen models from forming ATP without
methanogenesis, and do the models still grow?

For each draft model given (hydrogenotrophic methanogens built on the Archaea template of `main`), gapfill twice on the
same medium: once against the v7.0 templates of `main`, once against this branch's (for the branch run the draft's own
copies of the eight reactions are first set to the branch directions, as a draft built from the branch template would
carry them). Gapfilling is ModelSEEDpy's MSGapfill on bio1 (minimum 0.01, prefilter on) with the ATP-correction 'empty'
test of MSATPCorrection on the Core template of the same side. Each gapfilled model is then tested:

  growth            bio1 on the medium
  sealed_atp        an ATP hydrolysis test reaction maximised with every uptake closed (exports open)
  atp_without_ch4   the same test reaction maximised with methyl-CoM reductase (rxn03127) and CH4 export closed,
                    biomass 0, and every exchange of the model open for uptake at up to 10 mmol/gDW/h, the supply that
                    partners in a community could provide (O2, H2O2, nitrate, nitrite, N2O and NO excepted: the
                    reactor is anaerobic). A hydrogenotrophic methanogen forms ATP only through methanogenesis.
  eight_reactions   flux of the eight reactions at that optimum (parsimonious), and whether any runs against the
                    branch direction

    python validation/atp_route_directions/gapfill_check.py --main-root DIR --patched-root templates/v7.0 \
        --medium validation/atp_route_directions/wolfe_h2co2_medium.json DRAFT.xml ...
    -> validation/atp_route_directions/gapfill_check.json
"""
import argparse
import json
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
DIRECTION = {"rxn00503": ">", "rxn00504": ">", "rxn00929": "<", "rxn00931": "<", "rxn00284": "<", "rxn13251": ">",
             "rxn00453": ">", "rxn00251": "<"}
NOT_SUPPLIED = {"cpd00007", "cpd00025", "cpd00209", "cpd00075", "cpd00659", "cpd00418"}


def load_template(path):
    from modelseedpy.core.mstemplate import MSTemplateBuilder
    return MSTemplateBuilder.from_dict(json.load(open(path))).build()


def medium_of(path):
    from modelseedpy import MSMedia
    comp = json.load(open(path))["compounds"]
    m = MSMedia.from_dict(comp)
    m.id = m.name = os.path.basename(path)
    return m, comp


def apply_medium(model, comp):
    for r in model.exchanges:
        r.lower_bound = -comp.get(r.id[3:].split("_")[0], 0.0)


def _atp_reaction(model):
    from cobra import Reaction
    g = lambda c: model.metabolites.get_by_id(f"{c}_c0")  # noqa: E731
    t = Reaction("ATPtest", lower_bound=0, upper_bound=1000)
    t.add_metabolites({g("cpd00002"): -1, g("cpd00001"): -1, g("cpd00008"): 1, g("cpd00009"): 1, g("cpd00067"): 1})
    model.add_reactions([t])
    model.objective = t
    return t


def _release_floors(model):
    for r in model.reactions:
        if not r.boundary and (r.lower_bound > 0 or r.upper_bound < 0):
            r.bounds = (min(r.lower_bound, 0.0), max(r.upper_bound, 0.0))


def sealed_atp(model):
    with model:
        for r in model.boundary:
            r.lower_bound = 0.0
            r.upper_bound = max(r.upper_bound, 0.0)
        _release_floors(model)
        _atp_reaction(model)
        v = model.slim_optimize(error_value=float("nan"))
    return None if v != v else round(v, 6)


def atp_without_ch4(model, comp):
    from cobra.flux_analysis import pfba
    with model:
        apply_medium(model, comp)
        _release_floors(model)
        for r in model.reactions:
            if r.id.startswith("rxn03127"):
                r.bounds = (0, 0)
        for r in model.exchanges:
            cid = r.id[3:].rsplit("_", 1)[0]
            if cid == "cpd01024":
                r.upper_bound = 0
            elif cid not in NOT_SUPPLIED:
                r.lower_bound = min(r.lower_bound, -10.0)
        model.reactions.bio1.bounds = (0, 0)
        _atp_reaction(model)
        v = model.slim_optimize(error_value=float("nan"))
        if v != v or v <= 1e-6:
            return (None if v != v else round(v, 6)), {}
        fl = pfba(model, fraction_of_optimum=0.99).fluxes
        eight = {}
        for r in model.reactions:
            base = r.id.rsplit("_", 1)[0]
            if base in DIRECTION and abs(fl[r.id]) > 1e-6:
                against = (DIRECTION[base] == ">" and fl[r.id] < 0) or (DIRECTION[base] == "<" and fl[r.id] > 0)
                eight[base] = {"flux": round(float(fl[r.id]), 4), "against_branch_direction": bool(against),
                               "genes": r.gene_reaction_rule or ""}
        return round(v, 6), eight


def run(draft, tpl_path, core_path, medium, comp, patched):
    from cobra.io import read_sbml_model
    from modelseedpy.core.msatpcorrection import MSATPCorrection
    from modelseedpy.core.msgapfill import MSGapfill
    m = read_sbml_model(draft)
    m.id = os.path.basename(draft)[:-4]
    if patched:
        for r in m.reactions:
            d = DIRECTION.get(r.id.rsplit("_", 1)[0])
            if d == ">":
                r.lower_bound = 0.0
            elif d == "<":
                r.upper_bound = 0.0
    before = {r.id for r in m.reactions}
    atp = MSATPCorrection(m, load_template(core_path))
    atp.evaluate_growth_media(no_gapfilling=True)
    atp.determine_growth_media()
    atp.expand_model_to_genome_scale()
    tests = [x for x in atp.build_tests() if x["media"].id == "empty"]
    added = atp.atp_hydrolysis.id if atp.atp_hydrolysis.id not in before else None
    t0 = time.time()
    gf = MSGapfill(m, default_gapfill_templates=[load_template(tpl_path)], test_conditions=tests)
    sol = gf.run_gapfilling(media=medium, target="bio1", minimum_obj=0.01, binary_check=False, prefilter=True)
    rec = {"gapfill_seconds": round(time.time() - t0, 1)}
    if not sol:
        rec["status"] = "no gapfill solution"
        return rec
    gf.integrate_gapfill_solution(sol, cumulative_solution=[])
    if added and added in m.reactions:
        m.remove_reactions([added])
    gfd = list(sol.get("new", {})) + list(sol.get("reversed", {}))
    rec["n_gapfilled"] = len(gfd)
    rec["gapfilled_eight"] = sorted(k for k in gfd if k.rsplit("_", 1)[0] in DIRECTION)
    with m:
        apply_medium(m, comp)
        m.objective = "bio1"
        rec["growth"] = round(m.slim_optimize(error_value=0.0), 6)
    rec["sealed_atp"] = sealed_atp(m)
    rec["atp_without_ch4"], rec["eight_reactions"] = atp_without_ch4(m, comp)
    rec["status"] = "ok"
    return rec


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--main-root", required=True)
    ap.add_argument("--patched-root", required=True)
    ap.add_argument("--medium", required=True)
    ap.add_argument("--template", default="ArchaeaTemplateV6.json")
    ap.add_argument("--core", default="Core-V6.json")
    ap.add_argument("--out", default=os.path.join(HERE, "gapfill_check.json"))
    ap.add_argument("drafts", nargs="+")
    a = ap.parse_args()
    try:            # optional: a project's shim for a ModelSEEDpy checkout whose MSModelUtil.printlp is shadowed
        import _msp_compat  # noqa: F401
    except ImportError:
        pass
    import cobra
    cobra.Configuration().solver = "gurobi"
    medium, comp = medium_of(a.medium)
    out = {"medium": os.path.basename(a.medium), "template": a.template, "models": {}}
    for d in a.drafts:
        name = os.path.basename(d)[:-4]
        out["models"][name] = {}
        for label, root, patched in (("main", a.main_root, False), ("patched", a.patched_root, True)):
            rec = run(d, os.path.join(root, a.template), os.path.join(root, a.core), medium, comp, patched)
            out["models"][name][label] = rec
            print(name, label, {k: rec.get(k) for k in ("status", "growth", "sealed_atp", "atp_without_ch4",
                                                        "eight_reactions")}, flush=True)
            json.dump(out, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
