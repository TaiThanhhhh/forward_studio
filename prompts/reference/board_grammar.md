# Evidence-Board Grammar Reference (`beat_recipe` + `board`)

Only used when `assembly` is `"board_spine"` (styles: `board-black`, `lab-notebook-black`, `chalk-case-black`, `silent-film-black`).
- `REVEAL_PHOTO` (default for picture shots): pinned card, camera pushes in to fill frame (`"board": {{"fill": false}}` keeps it as card; optional `"image": "assets/user/<file>.jpg"`).
- `DOC_FOCUS`: lab-notebook page with red circle on spoken phrase (`lines`, `circle`, `sync: "vo_word:..."`).
- `NUMBER_CARD`: big count-up number (`number`, `from`, `caption`, `sync`).
- `NAME_TAG`: tape label ≤ 18 chars + red leader (`text`, `at: [x, y]`, `sync`).
- `CONNECT`: red string cause → effect (`from`, `to`, `sync`).
- `STAMP`: `"CONFIRMED" | "MYTH" | "DON'T TRY THIS"` (≤ 2/video).
- `HIGHLIGHT_LINE`: red brush over earlier page (`on`, `phrase`).
- `THESIS` (default for twist): `old`, `new`, `strike_sync` (or `continue: true`, `new_sync`).
- `COUNTER`: digital readout (`label`, `from`, `to`, `unit`, `decimals`, `jitter`, `sync`).
- `NETWORK_REVEAL`: ~1.2 s pull-out to whole board before outro.
- `SILENT_FILM`: 3–4 s hand-drawn insert (`board.film.panels`: `tableau` / `intertitle`).
- Sync marks to an EARLY word in the sentence (≥ 0.7 s read time). Red is meaning only.
