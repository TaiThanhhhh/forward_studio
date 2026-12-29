"""Living room swivel-chair stage (C15) for `skater`: Nina holds two books out, brother gives a gentle push,
she pulls the books in and whips around faster! Skates drying by the radiator, rug rolled aside, cat darts away."""
import math

import bpy
import moves
import places
import props as Q
import rig as R
from mathutils import Matrix, Vector
from props_kit import Kit, col, empty, fabric, grain, put
from skater_kit import (
    BROTHER,
    FPS,
    NINA_HOME,
    SOCK_SOLE,
    attach_to_bone,
    ease,
    ease5,
    glow_ring,
    lerp,
    sit_pose,
    soft_energy_alpha,
)


def _radiator_and_skates(name="radiator_corner"):
    """Modern slim flat-panel wall radiator with Nina's rental skates drying beside it + rolled rug."""
    rad_m = col(f"{name}_rad", (0.86, 0.87, 0.88), rough=0.28, coat=0.45)
    pipe_m = col(f"{name}_pipe", (0.55, 0.56, 0.58), rough=0.25, metal=0.9)
    k = Kit()
    # Flat ribbed radiator along north-left wall (y = 2.26)
    rx, ry = -1.65, 2.24
    k.box((1.15, 0.08, 0.58), (rx, ry, 0.42), rad_m, 0.015)
    for i in range(9):
        k.box((0.035, 0.095, 0.50), (rx - 0.48 + i * 0.12, ry - 0.01, 0.42), rad_m, 0.008)
    k.tube([(rx - 0.54, ry, 0.16), (rx - 0.54, ry + 0.08, 0.0)], 0.014, pipe_m, n=8)
    k.tube([(rx + 0.54, ry, 0.16), (rx + 0.54, ry + 0.08, 0.0)], 0.014, pipe_m, n=8)
    # Pair of drying figure skates neatly on floor in front of radiator
    boot_m = col(f"{name}_boot", (0.22, 0.25, 0.30), rough=0.42, coat=0.25)
    blade_m = col(f"{name}_blade", (0.72, 0.74, 0.78), rough=0.18, metal=1.0)
    for s in (-1, 1):
        bx = rx + s * 0.16
        by = ry - 0.30
        k.box((0.085, 0.22, 0.11), (bx, by, 0.095), boot_m, 0.025, (0, 0, s * 0.18))
        k.box((0.080, 0.09, 0.12), (bx, by + 0.055, 0.165), boot_m, 0.020, (0, 0, s * 0.18))
        k.box((0.006, 0.24, 0.032), (bx, by, 0.016), blade_m, 0.001, (0, 0, s * 0.18))
    # Rolled-up Nordic rug pushed aside against right wall (+x = 2.05) so floor is clear for spinning!
    rug_m = fabric(f"{name}_rug", (0.48, 0.44, 0.38), 320)
    k.lathe([(0, -1.05), (0.115, -1.05), (0.115, 1.05), (0, 1.05)], rug_m, (2.10, -0.15, 0.115), axis="Y", n=22)
    return k.ob(name)


def _cat(S, f_pull, name="cat"):
    """Sleek modern stylized tabby cat sitting by sofa, then darting away fast when the chair whips around!"""
    fur_m = grain(f"{name}_fur", (0.34, 0.22, 0.13), (0.58, 0.38, 0.22), scale=18.0, bump=0.35, dist=0.004, rough=0.78)
    eye_m = col(f"{name}_eye", (0.28, 0.72, 0.34), rough=0.1, glow=0.8)
    root = empty(name)
    k = Kit()
    k.ball((0, 0, 0.16), 0.11, fur_m, 14, (0.85, 1.55, 0.85))
    k.ball((0, -0.17, 0.23), 0.072, fur_m, 14, (0.95, 1.05, 0.92))
    # Ears
    for s in (-1, 1):
        k.ball((s * 0.042, -0.17, 0.305), 0.022, fur_m, 8, (0.7, 0.5, 1.5))
        k.ball((s * 0.026, -0.232, 0.242), 0.008, eye_m, 8)
    # Tail curved up
    k.tube([(0, 0.16, 0.18), (0, 0.26, 0.28), (0.04, 0.30, 0.38), (0.02, 0.26, 0.44)], 0.017, fur_m, n=8, radii=[1.0, 0.85, 0.72, 0.5])
    # 4 slim legs
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.tube([(sx * 0.055, sy * 0.10, 0.13), (sx * 0.055, sy * 0.10, 0.01)], 0.019, fur_m, n=8)
    k.ob(f"{name}_body", root)

    def cat_mx(g):
        u = ease((g - f_pull + 2) / 18.0)
        x = lerp(-1.18, -2.55, u)
        y = lerp(-0.55, -2.25, u)
        hop = 0.06 * abs(math.sin(u * math.pi * 4.0)) if u > 0.02 else 0.0
        yaw = lerp(math.radians(-42), math.radians(-142), ease(u * 2.5))
        return Matrix.Translation((x, y, hop)) @ Matrix.Rotation(yaw, 4, "Z")

    S.move(root, cat_mx)
    return root


def c15(S):
    """Home swivel chair test: Nina holds two hardcover books out straight, brother pushes chair gently,
    then on 'pull them in' Nina hugs books to chest and chair whips round fast!"""
    f0 = S.f("C15", 0.0)
    f_hold = S.f("C15", "hold")
    f_pull = S.f("C15", "pull")
    f_end = S.f("C15", 1.0)

    def pull_u(g):
        return ease5((g - f_pull + 3) / 13.0)

    # Angular velocity: slow 0.42 rev/s with books out -> jumps to ~1.55 rev/s when books hugged in!
    n0 = int(f0) - 2
    angles = {}
    cur = math.radians(-22.0)  # faces camera at start
    for fi in range(n0, int(f_end) + 8):
        p = pull_u(fi)
        push_in = ease((fi - f0) / 16.0)
        rate = lerp(0.42, 1.55, p) * push_in
        angles[fi] = cur
        cur += math.tau * rate / FPS

    def chair_ang(g):
        i = math.floor(g)
        a0 = angles.get(i, 0.0)
        a1 = angles.get(i + 1, a0)
        return lerp(a0, a1, g - i)

    chair_pos = Vector((0.0, -0.18, 0.0))

    def nina_root(g):
        return Matrix.Translation(chair_pos) @ Matrix.Rotation(chair_ang(g), 4, "Z") @ Matrix.Scale(0.68, 4)

    # Nina seated holding two books out straight, then hugging them tightly to chest
    p_wide = sit_pose(seat_h=0.52, feet_up=True, legs_spread=0.12)
    p_wide["haR"] = (-0.64, -0.14, 1.15)
    p_wide["haL"] = (0.64, -0.14, 1.15)
    p_wide["hadR"] = (-1.0, 0.0, 0.0)
    p_wide["hadL"] = (1.0, 0.0, 0.0)
    p_wide["hapR"] = (0.0, 0.0, 1.0)
    p_wide["hapL"] = (0.0, 0.0, 1.0)
    p_wide["curlR"] = 0.85
    p_wide["curlL"] = 0.85
    p_wide["look"] = (0.0, -3.5, 1.25)

    p_tight = dict(p_wide)
    p_tight["haR"] = (-0.11, -0.25, 1.08)
    p_tight["haL"] = (0.11, -0.25, 1.08)
    p_tight["hadR"] = (0.35, -0.9, 0.2)
    p_tight["hadL"] = (-0.35, -0.9, 0.2)
    p_tight["hapR"] = (0.9, 0.2, 0.0)
    p_tight["hapL"] = (-0.9, 0.2, 0.0)

    def _lerp_ch(k, g):
        u = pull_u(g)
        val = tuple(lerp(a, b, u) for a, b in zip(p_wide[k], p_tight[k], strict=True))
        return (1.0, val)

    nina_drive = {k: (lambda g, k=k: _lerp_ch(k, g)) for k in ("haR", "haL", "hadR", "hadL", "hapR", "hapL")}

    S.person(
        "nina",
        base=p_wide,
        drive=nina_drive,
        root=nina_root,
        look=NINA_HOME,
        size=0.68,
        keys=[
            (f0, moves.mood("focus", 0.55), 5),
            (f_hold, moves.mood("curious", 0.65), 6),
            (f_pull, moves.mood("surprise", 0.90), 5),
            (f_pull + 16, moves.mood("joy", 0.95), 7),
        ],
        seed=7,
    )

    # Older brother gives the chair one gentle push and steps clearly outside the camera orbit!
    bro_m = moves.stand("relaxed", seed=41, at=(1.42, 0.38, 0.0), yaw=68.0, size=0.96, face="joy")
    bro_m = moves.gesture(bro_m, "wave", f0 + 4, 24, "L")
    S.person(
        "brother",
        base=bro_m["base"],
        drive=bro_m["drive"],
        root=bro_m["root"],
        look=BROTHER,
        size=0.96,
        keys=[(f0, moves.mood("joy", 0.55), 6)],
        seed=41,
    )

    # Track chair-mounted offset safely inside brother's distance for crisp close-up Setup 2 rotating with Nina!
    def seat_cam(g):
        return chair_pos + Matrix.Rotation(chair_ang(g), 3, "Z") @ Vector((0.06, -0.82, 0.98))

    S.track("nina_chair", lambda _g: chair_pos + Vector((0.0, 0.0, 0.88)))
    S.track("chair_cam", seat_cam)
    if S.ghost:
        return

    places.flat(S, time="day", tv=False, coffee=False)
    _radiator_and_skates("rad_corner")
    _cat(S, f_pull, "cat")

    # Modern swivel office chair
    ch = Q.office_chair((0.06, 0.08, 0.11), name="swivel")
    ch.root.location = chair_pos
    S.move(ch.seat, lambda g: Matrix.Rotation(chair_ang(g), 4, "Z"))

    # Two thick hardcover books attached precisely to Nina's hands in rest coords!
    import shoot  # noqa: PLC0415
    bk_r = Q.book((0.52, 0.12, 0.08), name="book_r")
    bk_l = Q.book((0.10, 0.28, 0.44), name="book_l")
    attach_to_bone(S, bk_r.root, "nina", "handR", Matrix.Translation(shoot.AT["handR"][1] + Vector((0.0, -0.05, 0.0))) @ Matrix.Rotation(math.radians(90), 4, "X"))
    attach_to_bone(S, bk_l.root, "nina", "handL", Matrix.Translation(shoot.AT["handL"][1] + Vector((0.0, -0.05, 0.0))) @ Matrix.Rotation(math.radians(90), 4, "X"))

    # Visual callback to C09 top-down rings: subtle crisp wide -> tight rings around the books!
    _, m_wide = glow_ring("book_ring_wide", r=0.56, thick=0.006, z=0.78, color=(0.24, 0.85, 1.0), strength=3.2, alpha=0.68)
    soft_energy_alpha(m_wide, lambda g: lerp(0.68, 0.18, pull_u(g)) * ease((g - f_hold + 6) / 10.0), S)
    _, m_tight = glow_ring("book_ring_tight", r=0.29, thick=0.0055, z=0.68, color=(1.0, 0.68, 0.22), strength=3.4, alpha=0.0)
    soft_energy_alpha(m_tight, lambda g: lerp(0.0, 0.72, pull_u(g)), S)

    # Soft warm key light on Nina's face while spinning
    li = bpy.data.lights.new("nina_home_key", "AREA")
    li.energy, li.color, li.size = 90.0, (1.0, 0.92, 0.82), 1.8
    ob_li = put("nina_home_key", li, None, (-1.8, -2.5, 2.2))
    R.aim(ob_li, (0.0, -0.18, 0.88))

    _ = SOCK_SOLE
