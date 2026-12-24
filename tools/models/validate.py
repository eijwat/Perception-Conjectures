"""Run every baseline on a well-known qualitative effect and write the honest score table.

    python -m tools.models.validate      (from the repository root)

Rule: a baseline 'agrees' if its value has the human sign, is more than twice the value for the
matched control, and exceeds a floor (1 % for sizes, 0.02 otherwise) so that numerical noise does not
count. The floor was added after the first run, where it turned two spurious agreements (Ponzo with
far rails, Ouchi without a prior) into failures. Agreement in sign says nothing about magnitude.
Human directions are the commonly reported ones, not data collected in this project.
"""
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools import stimuli as S                                                   # noqa: E402
from tools import models as M                                                    # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "analysis/designer/baseline_checks.csv"


def rows():
    def row(effect, model, value, control, human="+", note=""):
        s = 1 if human == "+" else -1
        ok = value * s > 0 and abs(value) > max(2 * abs(control), 1.0 if "%" in effect else 0.02)
        return dict(effect=effect, model=model, human=human, value=round(float(value), 4),
                    control=round(float(control), 4), agrees=ok, note=note)
    out = []
    B = [("simultaneous contrast", S.simultaneous_contrast(), S.simultaneous_contrast(control="same_surround"), ""),
         ("White's effect", S.white(), S.white(control="no_grating"), ""),
         ("White's effect, tall patches", S.white(patch_h=4.0), S.white(control="no_grating"), ""),
         ("grating induction", S.grating_induction(), S.grating_induction(control="no_inducer"), ""),
         ("Hermann grid", S.hermann_scintillating(), S.hermann_scintillating(control="wavy_streets"),
          "control: wavy streets"),
         ("glare", S.glare(), S.glare(control="flat"), ""),
         ("Cornsweet edge", S.cornsweet(), S.cornsweet(control="no_edge"), "measured far from the edge"),
         ("Kanizsa brightness", S.kanizsa(), S.kanizsa(control="rotated_out"), "")]
    for name, st, ct, note in B:
        for m in ("dog", "odog"):
            out.append(row(name, m, M.brightness_effect(st, m), M.brightness_effect(ct, m), note=note))
    mk = S.munker()
    ch = [M.odog(mk.image[..., i], mk.ppd) for i in range(3)]
    v = np.array([(c[mk.geometry["mask_a"]].mean() - c[mk.geometry["mask_b"]].mean()) / c.std() for c in ch])
    d = np.array(mk.params["inducer_2"]) - np.array(mk.params["inducer_1"])
    out.append(row("Munker (shift toward flanking colour)", "odog per linear RGB channel",
                   v @ d / np.linalg.norm(d), 0, note="no cone-opponent stage"))

    cord, zol, cafe = S.morph("fraser_cord_to_zollner", 0), S.zollner(), S.cafe_wall()
    perp, chk = S.zollner(control="perpendicular"), S.cafe_wall(control="checkerboard")
    out += [row("Fraser cord (tilt toward elements)", "orientation energy", M.line_tilt(cord),
                M.line_tilt(S.zollner(hatch_angle=0, main_opacity=0, polarity_contrast=1, bg=.5)),
                note="size far too large"),
            row("Zollner (tilt away)", "orientation energy", M.line_tilt(zol), M.line_tilt(perp), "-"),
            row("Zollner (tilt away)", "orientation repulsion", M.orientation_repulsion(0, 30),
                M.orientation_repulsion(0, 90), "-"),
            row("Fraser cord (tilt toward elements)", "orientation repulsion", M.orientation_repulsion(0, 10),
                M.orientation_repulsion(0, 90)),
            row("cafe wall", "orientation energy, raw image", M.line_tilt(cafe), M.line_tilt(chk),
                note="follows coarse zigzag of tiles"),
            row("cafe wall", "orientation energy after fine DoG", M.line_tilt(cafe, dog=True),
                M.line_tilt(chk, dog=True), note="sign reverses for DoG sigma 0.15 deg and coarser"),
            row("tilt illusion, 15 deg (repulsion)", "orientation repulsion", M.orientation_repulsion(90, 105),
                M.orientation_repulsion(90, 90), "-"),
            row("tilt illusion, 75 deg (attraction)", "orientation repulsion", M.orientation_repulsion(90, 165),
                M.orientation_repulsion(90, 180)),
            row("Poggendorff (right part must be lowered)", "orientation repulsion",
                M.poggendorff_offset(S.poggendorff()), M.poggendorff_offset(S.poggendorff(angle=90.0)), "-"),
            row("Muller-Lyer, %", "blurred endpoints", M.length_effect(S.muller_lyer()),
                M.length_effect(S.muller_lyer(control="vertical_fins"))),
            row("Ponzo, %", "blurred endpoints", M.length_effect(S.ponzo()),
                M.length_effect(S.ponzo(control="parallel")), note="bar end near rail"),
            row("Ponzo, rails far from bars, %", "blurred endpoints", M.length_effect(S.ponzo(mid_gap=6.5), 0.2),
                M.length_effect(S.ponzo(mid_gap=6.5, control="parallel"), 0.2), note="sigma 0.2 deg: almost no effect"),
            row("Ebbinghaus, %", "blob scale", M.size_effect(S.ebbinghaus()),
                M.size_effect(S.ebbinghaus(control="same_inducers")), note="size far too large"),
            row("Delboeuf, %", "blob scale", M.size_effect(S.ebbinghaus(ring_morph=1.0)),
                M.size_effect(S.ebbinghaus(ring_morph=1.0, control="same_inducers")))]

    out += [row("drifting grating", "motion energy", M.net_motion(S.drifting_grating()),
                M.net_motion(S.drifting_grating(control="counterphase"))),
            row("stepping noise", "motion energy", M.net_motion(S.stepping_noise()),
                M.net_motion(S.stepping_noise(control="no_step"))),
            row("reverse phi", "motion energy", M.net_motion(S.stepping_noise(reverse_contrast=True)),
                M.net_motion(S.stepping_noise(control="no_step")), "-")]
    kw = dict(layout="strip", size=(6, 3), ppd=20, strip_h=2.0)
    st, sy = S.peripheral_drift(**kw), S.peripheral_drift(control="symmetric", **kw)
    still = S.Stimulus("still", np.repeat(st.image[None], 40, 0), 20, fps=120.0)
    out += [row("peripheral drift", "motion energy, still image", M.net_motion(still), 0),
            row("peripheral drift", "contrast-latency + motion energy", M.net_motion(M.latency_movie(st)),
                M.net_motion(M.latency_movie(sy)), note="see parameter scan in test_models_motion.py")]
    path = ((0, 0), (.02, .02))

    def slip(s, prior):
        f = [M.slow_flow(s.image[0], s.image[1], s.ppd, s.fps, s.geometry[k], prior)
             for k in ("mask_center", "mask_surround")]
        return np.linalg.norm(f[0] - f[1])
    a, b = S.ouchi(path=path), S.ouchi(path=path, control="same_orientation")
    out += [row("Ouchi (centre slides)", "gradient flow, slow prior 0.1", slip(a, .1), slip(b, .1)),
            row("Ouchi (centre slides)", "gradient flow, no prior", slip(a, 0), slip(b, 0),
                note="true slip is 0; small remainder is numerical")]
    # usual reports: lead when continuous or initiated; about none when the motion stops at the flash
    for tr, want in (("continuous", "+"), ("initiated", "+"), ("terminated", "0")):
        for m in ("latency", "extrapolation", "postdiction"):
            v = M.flash_lag_prediction(S.flash_lag(trajectory=tr), m)
            c = M.flash_lag_prediction(S.flash_lag(control="stationary"), m)
            r = row(f"flash-lag, {tr}", m, v, c, want)
            if want == "0":
                r["agrees"] = abs(v) < 0.05
            out.append(r)
    return out


def main():
    R = rows()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, R[0].keys())
        w.writeheader()
        w.writerows(R)
    for r in R:
        print(f"{'agree' if r['agrees'] else 'FAIL ':5s} {r['effect']:42s} {r['model']:34s} human {r['human']} "
              f"value {r['value']:9.3f} control {r['control']:8.3f} {r['note']}")
    print(sum(r["agrees"] for r in R), "of", len(R), "agree")


if __name__ == "__main__":
    main()
