"""Tests for the building base and the bot building style."""

from voxeleditor.entities.bot_building import BotBuilding
from voxeleditor.entities.building import Building


def test_building_has_door_and_chimney():
    b = Building(width=12, depth=10, floors=2, chimney=True)
    model = b.build()
    door0, door1 = b.door_span()
    for x in (door0, door1):
        for z in (1, 2, 3):
            assert model.cells[(x, 0, z)] == b.door_color
    assert b.chimney_color in model.cells.values()
    assert max(z for _, _, z in model.cells) == b.roof_top() + 2


def test_same_seed_same_building():
    assert Building.random(7).build().cells == Building.random(7).build().cells


def test_bot_building_has_antenna_not_chimney():
    b = BotBuilding.random(3)
    model = b.build()
    assert not b.chimney
    x, y = b.width // 2, b.depth // 2
    assert model.cells[(x, y, b.height + 5)] == b.beacon_color
    assert b.window_color in model.cells.values()
