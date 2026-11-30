"""oliver_bedroom: Oliver's room, upstairs in his yellow house on maple_street (x = -36), built with
render/bedroom_kit.py (purple decor). Metadata in oliver_bedroom.json."""
import bedroom_kit as BK


def build(rng, lk):
    return BK.room(BK.street("maple_street").build, rng, lk, house=(0, -36.0), storey=1, deco=BK.OLIVER)
