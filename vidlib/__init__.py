"""Thư viện lõi của forward_studio, tổ chức theo gói con: core, plan, audio, render, qa, publish, pipeline."""
import importlib
import importlib.abc
import importlib.util
import sys

_MODULE_MAP = {
    "aireview": "vidlib.qa.aireview",
    "analytics": "vidlib.publish.analytics",
    "assets3d": "vidlib.core.assets3d",
    "atlas": "vidlib.core.atlas",
    "autocaptions": "vidlib.render.autocaptions",
    "boardplan": "vidlib.plan.boardplan",
    "boardqa": "vidlib.qa.boardqa",
    "brief": "vidlib.plan.brief",
    "cinema_lint": "vidlib.plan.cinema_lint",
    "cleanup": "vidlib.core.cleanup",
    "coderender": "vidlib.render.coderender",
    "codeshot": "vidlib.render.codeshot",
    "common": "vidlib.core.common",
    "compiler": "vidlib.plan.compiler",
    "cost": "vidlib.publish.cost",
    "deliver": "vidlib.publish.deliver",
    "director_skill": "vidlib.plan.director_skill",
    "doctor": "vidlib.core.doctor",
    "encode": "vidlib.core.encode",
    "enginebench": "vidlib.core.enginebench",
    "facts": "vidlib.plan.facts",
    "fakes": "vidlib.core.fakes",
    "fx": "vidlib.render.fx",
    "ideas": "vidlib.plan.ideas",
    "identity": "vidlib.plan.identity",
    "ingest": "vidlib.render.ingest",
    "keywords": "vidlib.plan.keywords",
    "lang": "vidlib.core.lang",
    "lean": "vidlib.publish.lean",
    "lightcheck": "vidlib.qa.lightcheck",
    "linter": "vidlib.plan.linter",
    "manifest": "vidlib.publish.manifest",
    "mix": "vidlib.audio.mix",
    "motion": "vidlib.render.motion",
    "motiongate": "vidlib.qa.motiongate",
    "motionplan": "vidlib.plan.motionplan",
    "musicgen": "vidlib.audio.musicgen",
    "narratives": "vidlib.plan.narratives",
    "ocr": "vidlib.render.ocr",
    "outro": "vidlib.render.outro",
    "page": "vidlib.render.page",
    "partzoom": "vidlib.render.partzoom",
    "policy": "vidlib.qa.policy",
    "qagate": "vidlib.qa.qagate",
    "qareport": "vidlib.qa.qareport",
    "retention": "vidlib.qa.retention",
    "rights": "vidlib.publish.rights",
    "sbedit": "vidlib.plan.sbedit",
    "seo": "vidlib.publish.seo",
    "sfx": "vidlib.audio.sfx",
    "spine": "vidlib.render.spine",
    "storyboard": "vidlib.plan.storyboard",
    "styles": "vidlib.plan.styles",
    "textfx": "vidlib.render.textfx",
    "textstyle": "vidlib.render.textstyle",
    "thumbs": "vidlib.render.thumbs",
    "tiktok_api": "vidlib.publish.tiktok_api",
    "tiktok_kit": "vidlib.publish.tiktok_kit",
    "timeline": "vidlib.render.timeline",
    "timing": "vidlib.audio.timing",
    "tools": "vidlib.core.tools",
    "track": "vidlib.render.track",
    "tts": "vidlib.audio.tts",
    "userassets": "vidlib.core.userassets",
    "vcam": "vidlib.render.vcam",
    "viralscore": "vidlib.qa.viralscore",
    "visreg": "vidlib.render.visreg",
    "vo": "vidlib.audio.vo",
    "voices": "vidlib.plan.voices",
    "wordsync": "vidlib.plan.wordsync",
    "ytupload": "vidlib.publish.ytupload",
}


class _AliasLoader(importlib.abc.Loader):
    def __init__(self, target):
        self.target = target

    def create_module(self, spec):
        return importlib.import_module(self.target)

    def exec_module(self, module):
        sp = importlib.util.find_spec(self.target)
        if sp is not None:
            module.__spec__ = sp

    def get_source(self, fullname):
        sp = importlib.util.find_spec(self.target)
        return sp.loader.get_source(self.target) if sp and sp.loader and hasattr(sp.loader, "get_source") else None

    def get_code(self, fullname):
        sp = importlib.util.find_spec(self.target)
        return sp.loader.get_code(self.target) if sp and sp.loader and hasattr(sp.loader, "get_code") else None


class _CompatFinder(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path, target=None):
        if fullname.startswith("vidlib.") and fullname.count(".") == 1:
            short = fullname.split(".", 1)[1]
            dest = _MODULE_MAP.get(short)
            if dest:
                return importlib.util.spec_from_loader(fullname, _AliasLoader(dest))
        return None


if not any(isinstance(f, _CompatFinder) for f in sys.meta_path):
    sys.meta_path.insert(0, _CompatFinder())


def __getattr__(name):
    dest = _MODULE_MAP.get(name)
    if dest:
        mod = importlib.import_module(dest)
        sys.modules[f"vidlib.{name}"] = mod
        globals()[name] = mod
        return mod
    raise AttributeError(f"module 'vidlib' has no attribute {name!r}")
