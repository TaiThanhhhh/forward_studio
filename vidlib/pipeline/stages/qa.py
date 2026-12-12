"""Pipeline stage group: qa."""

from ... import (qa)


class QAStages:
    def s_qa(self):
        return qa.runner.run_all(self)
