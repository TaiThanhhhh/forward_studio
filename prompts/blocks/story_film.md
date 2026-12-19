### STORY-FILM v2 (round 2 of week 27/12 — owner review of 7 videos; the tool BLOCKS a storyboard that breaks it)
Every short is ONE little film about ONE person in ONE everyday situation, with the explanation happening inside that
film. Not a slideshow of objects that pulse, spin and cut to a new place every 4 seconds.

**Shape (~40 s, `"length_profile": "explainer"`, 11–14 shots, 95–115 spoken words, ≤ 2.7 words/s):**
1. Hook in action (0–2.5 s): the lead is doing the everyday thing (running at dusk, reheating lasagna, soaking in a tub,
   cracking knuckles at a desk) while the title question is spoken.
2. The common belief, acted out on screen (2.5–7 s).
3. Evidence = a SCENE (7–15 s): the real study as it happened — real people in the right room (an exercise-physiology lab
   with an ergometer and a breathing mask is not a gym; a clinic is not a bedroom), the key number stuck ON the object.
   Any VO with study / lab / volunteers / patients / researchers / doctor needs people in that shot.
4. Re-hook (15–17 s): "So if it's not X… what is it?"
5. Mechanism in ≤ 3 visible cause→effect steps (17–30 s). Every technical word comes AFTER an everyday comparison
   ("like two wet plastic sheets rubbing", "like a spoiler for your own touch"); name the term only once it is
   understood. Abstract steps (spectra, molecules, nerve signals) may be a short 2D motion-graphics insert entered and
   left by a match cut from the 3D object.
6. Answer as a physical event on the key word (30–34 s), accent on.
7. TAKEAWAY (34–39 s): one sourced, practical "So next time…" line ≤ 18 words the viewer can use or try
   (`question_arc.takeaway: {"shot", "text", "source"}` — the source must say it). Health: inform, don't prescribe.
8. Loop back to frame 0 (39–40 s).

**Continuity:** declare `"story": {"lead": "rig:<cast>", "world": "<main set>", "places": [≤ 3 sets]}`. The lead keeps
the same look in every everyday shot. Inside-the-body shots start FROM the lead (x-ray / dive at the organ's real place)
and return to them. At most 3 everyday places per video. Transitions: `cut`, `match` (same shape/position), `fade`
(time jump) only — no whip, flash, glitch, tape-stop or zoom-through between unrelated places.

**Motion that reads as film:** people move THROUGH space — a runner runs forward and the camera tracks them (the tool
adds real speeds from `config/locomotion.json`; write `"stationary": true` only for a bike ergometer or treadmill).
Anything named in a line DOES what the line says: a robot arm strokes, a drink is lifted to the mouth and sipped, a hand
pulls a finger until it pops, a sibling tickles the armpit and the other one squirms. Nothing pulses, wobbles, bounces
or spins to "keep it moving"; no orbiting around an object to explain it — cut into its detail instead (the brain:
cut-away to the cerebellum, then down to the cells).

**Real places, dense detail:** ≥ 12 meaningful props per place in near / mid / far layers, light with a reason, no
random dark pole or tree in the middle of the frame. Use the right preset (`exercise_lab`, `riding_arena`,
`bathroom_tub`, `home_kitchen`, `living_room`, `clinic_room`, `neuro_lab`, `city_park_path`).

**Text:** captions and the source chip move to the top band automatically when the subject fills the bottom band —
still frame the subject in the upper two thirds when you can. ≤ 2 labels, ≤ 3 words each, beside the object.

### STORY-FILM v3 (round 3, 18/12/2026 — owner review; `story_lint` BLOCKS the first three rules)
1. **ONE spoken sentence = ONE shot** (`one_line_per_shot`). "After the dishes: raisins. Most think skin soaks water."
   is two shots. Short sentences, ~2.5–4 s each — the picture changes with every sentence, never a slow camera creep
   over a long paragraph.
2. **Every new shot is a new picture** (`shot_variety`): consecutive shots must differ in place, main subject, size of
   the subject or framing (2D: a different camera `z` dolly / zoom counts; 3D: different move / distance / angle).
3. **No filler characters** (`idle_extra`): a person on screen either does what the line says (tickles, washes,
   cracks, drinks, looks at the hand…) or is named in it (`doctor`, `patient`, `volunteers`, `you`). No bystander who
   talks / points / waves "to keep it alive". Give the actor an id that matches the word in the VO.
4. **Explain in 2D, not with a 3D prop:** the mechanism, the evidence charts and anything abstract (cells, nerves,
   cones, pixels, molecules, a joint cross-section) is an `html` `scene` beat — flat vector, readable, like the
   approved weeks (crunches, ice). Keep 3D only where the 3D world IS the story (a runner on a real trail, a rider on a
   horse, inside-the-body x-ray of a runner). Ready-made 2D pieces: icons `fingertip`, `hand_up` (args.smooth),
   `knuckle`, `subpixels`, `spectrum`, `cones`, `eye_section`, `food_section`, `microwave`, `h2o`, `robot_arm`,
   `brain_cb`; backdrops `bathroom`, `kitchen`, `living_room`, `clinic`; front-view actions `tickle_self`, `tickle`
   (args.toward ±1), `squirm`, `wash`, `crack_knuckles`, `pull_finger`, `look_hand`, `stir`, `shrug`, expr `laugh`.
   Mirror a left hand into a right hand with `sx: -1`.
5. **Act the title first:** the hook shows the exact thing the title asks (title "Why can't you tickle yourself?" →
   the lead tickling their own ribs with a neutral face), then the contrast.
6. **Nothing blurry:** story_film caps 3D depth-of-field and keeps 2D backgrounds nearly sharp — do not add `aperture`
   / `focus_pull` to make a "cinematic" blur. Paper characters (`card2d`) are flat: keep the camera within ±30° of
   their front (the tool clamps it).
7. **People never stand inside furniture:** the tool moves a paper character in front of / behind dressing it would
   intersect, or hides that piece of dressing — still place people on open floor.
8. **Mark the real spot:** when a label names a place on a diagram ("COLD MIDDLE", "NERVE CUT"), anchor it with `of`
   to an actor placed on that spot (a small ring), not a free x/y guess.
