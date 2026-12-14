"""Tests for the leafy tree."""

from statistics import mean

from voxeleditor.entities.tree import TREE_PALETTES, Tree


def test_tree_has_trunk_wood_and_leaves():
    t = Tree.random(5, TREE_PALETTES["autumn"])
    model = t.build()
    colors = set(model.cells.values())
    assert t.bark_color in colors and t.leaf_color in colors
    assert model.cells[(0, 0, 0)] == t.bark_color
    assert min(z for _, _, z in model.cells) == 0


def test_same_seed_same_tree():
    assert Tree.random(11).build().cells == Tree.random(11).build().cells


def test_smaller_trees_have_fewer_branches_on_average():
    trees = [Tree.random(seed) for seed in range(200)]
    small = [len(t.tips()) for t in trees if t.height <= 15]
    large = [len(t.tips()) for t in trees if t.height >= 25]
    assert mean(small) < mean(large)
