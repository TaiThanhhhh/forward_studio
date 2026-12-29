"""D-057 — phim "góc ném tốt nhất không phải 45°": gom các sân khấu. Vòng ném: throwing_field · thân người: throwing_body · nơi khác: throwing_away, throwing_indoor."""
import throwing_away
import throwing_body
import throwing_field
import throwing_indoor
from throwing_kit import quick

STAGES = {k: quick(v) for k, v in {**throwing_field.STAGES, **throwing_body.STAGES, **throwing_away.STAGES, **throwing_indoor.STAGES}.items()}
