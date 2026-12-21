# HTML 2D Icons, Layouts & Experimental Engines Reference

- **Find icons quickly:** run `python studio.py assets search "<term>" --svg --limit 10` or inspect `engines/html/icons.js` and `engines/html/icons_channel.js`.
- **Custom composed icon:** `{"parts": [{"k": "circle|rect|poly|line|arc", ... , "role": "hot|cold|accent|ink|dim"}]}` (coords -1..1, y down).
- **2D Backdrops:** `gym`, `bedroom`, `track`, `road`, `city`, `office`, `studio`, `lab`, `bathroom`, `kitchen`, `living_room`, `clinic`.
- **2D People (`rig:*`):** `athlete`, `marathoner`, `runnerf`, `lifter`, `lifterf`, `bigguy`, `coach`, `elder`, `student`, `office`, `cyclist`, `medic`, `trailrunner`, `casual`, `casualf`.
  - Keyable `view`: `"side" | "front" | "back"`, `outfit`, `hair`, `beard`, `glasses`, `xray` (0..1) + `organs`, `focus`, `hold`, `talk`, `look_at`.
  - Front-view actions: `tickle_self`, `tickle`, `squirm`, `wash`, `crack_knuckles`, `pull_finger`, `look_hand`, `stir`, `shrug`; `expr: "laugh"`; `sx: -1` mirrors hand.
- **Experimental engines (only when explicitly requested):**
  - `manim`: `vectors`, `equation`, `graph`, `counter`, `compare`, `title`, `fact`, `outro`.
  - `remotion`: transparent overlays / documentary lower-thirds only (`transparent: true`); NEVER standalone opaque full-screen UI cards (`lift3d`, `stat_card`, `recipe:depth_layers`).
