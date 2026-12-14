# BRIEF — 10 video ideas for {channel_name}

Channel: {format_label}. Audience: native {language_name} speakers ({locale}). Black-background 2D science shorts,
{min_sec}–{max_sec}s. Theme / seed from the creator: **{theme}**
Channel universes:
{universes}

{identity_block}

{performance_block}

Give exactly **10** ideas. What makes an idea great for this format:
- One surprising cause and effect you can SHOW: prioritize an **overlooked everyday detail** people see on their body, clothing, food, or household objects every day without ever questioning (`noticed_detail`: one concrete sentence describing the visible detail). Add `date_peg` (`YYYY-MM-DD` or short dated event if timely in the next 3 weeks, else `""`).
- Stakes that escalate in three steps, and a twist in the last line (ironic, set up earlier).
- **A violated expectation you can SHOW in the first 2 seconds** (round 27 research: demo first, explain after).
  Start from a belief most viewers hold, then let the picture break it. If the surprise only exists in words,
  drop the idea. The cover word is the topic noun the viewer would type (RAIN, CATS, GPS) plus ≤ 3 more words.
- **Every idea MUST include `question` (the specific visual question), `answer` (the real mechanism/reveal), and `wrong_guess` (the intuitive belief most viewers hold that the video overturns).** Drop any idea that has no natural `wrong_guess`.
- Can be drawn as flat 2D on black (code engine: realistic people, detailed props, night backdrops) — glasses, balls,
  scales, gauges, organs, muscle fibers, blood cells, chips, screens.
- Follow the topic mix in the identity block across the 10 ideas, and aim each idea at about 30 seconds: one belief,
  one visible test, one reveal.
- Vary the narrative shape across the 10 ideas (at least 5 different shapes) and name it in `narrative`:
{narratives}
- **Give every idea a role** (a month needs both):
  - `"search"` — the topic is a question people already type into YouTube, with steady demand all year (evergreen,
    not news). `search_phrase` = the exact phrase they type, lowercase, as a question when natural ("why do muscles
    get sore after a workout"). The video's title starts with it and the hook says it. At least **4** of the 10.
  - `"viral"` — entertainment first: a surprising experiment or reversal that spreads by sharing, not search.
    `search_phrase` may be empty.
  The tool checks every `search_phrase` against real YouTube search suggestions — prefer the plain words people type
  over clever wording. Never invent search volumes.
- Put each idea in the recurring series it fits (`series` id from the identity block) or `""`.
- For anything presented as true, verify the key fact with a web search first. Never present a viral myth as fact:
  label it honestly.
- No real living people as the butt of a joke, nothing graphic, nothing political.
- Avoid repeating the creator's recent topics: {recent}

Return ONLY valid JSON (no prose, no ```):
{{"theme": "{theme}", "ideas": [
  {{"title": "5–8 word curiosity title",
    "question": "Specific visual question (<= 12 words)",
    "noticed_detail": "One sentence naming the everyday visible detail on a body/object people overlook",
    "date_peg": "YYYY-MM-DD event peg if timely, or empty string",
    "wrong_guess": "Intuitive belief most viewers guess first",
    "answer": "Real mechanism/answer revealed at 65-85%",
    "hook": "First spoken sentence: a paradox stated as fact (no question)",
    "twist": "The ironic payoff that ends the video, one line",
    "visual": ["2–3 big visual moments (a collapse, a reveal, a chase)"],
    "truth": "True | Disputed | Hypothetical",
    "narrative": "one shape id from the list above (the title should match it: countdown → '5 things…')",
    "universe": "one universe letter from the list above",
    "role": "search | viral",
    "search_phrase": "the exact phrase people type (search role), or empty",
    "series": "series id from the identity block, or empty",
    "truth_note": "one line: what is documented / disputed / imagined",
    "sources": ["https://…"],
    "code_shots": "which moments suit the code engine (scale, thermometer, gauge, diagram…), or none",
    "score": 0-10,
    "why": "one line: why it will retain viewers"}}
]}}
