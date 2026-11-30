"""window_room: a ground-floor kid's room in a house on pine_street (the ending: "Maybe yours" ... "Don't look
outside"): the window looks out on the front yard and the street, so something standing outside fills the window.
Built with render/bedroom_kit.py. Metadata in window_room.json."""
import bedroom_kit as BK


def build(rng, lk):
    return BK.room(BK.street("pine_street").build, rng, lk, house=(0, 0.0), storey=0, deco=BK.GUEST)
