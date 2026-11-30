"""pine_street: "a different neighborhood" (Episode 001's ending): the maple_street layout with other houses (other
storeys, garages, doors), muted colours and its own seed. Saved set; metadata in pine_street.json.
Same coordinates as maple_street (road along x, far houses' fronts at y = -36, the camera from +y)."""
import importlib.util
import os

PALETTE = ["#7d9c7a", "#b5543c", "#d8cfc0", "#5a6f8f", "#8c6f9e", "#c9a66b", "#6f8f8a", "#a5a5a0"]


def _maple():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "maple_street.py")
    spec = importlib.util.spec_from_file_location("setlib_maple_for_pine", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build(rng, lk, skip=()):
    return _maple().build(rng, lk, palette=PALETTE, seed=23, skip=skip, jake=None, oliver=None, vary=1)
