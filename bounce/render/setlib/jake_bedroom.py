"""jake_bedroom: Jake's room, upstairs in his blue house on maple_street (the middle front window), built with
render/bedroom_kit.py: the window looks out on the real street. Metadata in jake_bedroom.json.
Outside spots in room coordinates: bedroom_kit.to_room(street x, y) (the truck at the curb: see the json)."""
import bedroom_kit as BK


def build(rng, lk):
    return BK.room(BK.street("maple_street").build, rng, lk, house=(0, 0.0), storey=1, deco=BK.JAKE)
