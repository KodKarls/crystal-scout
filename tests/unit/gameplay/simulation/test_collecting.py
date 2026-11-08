"""Crystal collection and scoring in the gameplay simulation."""

from crystal_scout.gameplay.config import POINTS_PER_CRYSTAL
from crystal_scout.gameplay.crystal import Crystal
from crystal_scout.gameplay.player import PlayerInput
from tests.unit.gameplay.simulation._factories import make_simulation


def test_update_collects_colliding_crystal_and_adds_points() -> None:
    # Arrange
    crystal = Crystal((1.4, 1.4))
    simulation = make_simulation(crystals=[crystal])

    # Act
    simulation.update(0.0, PlayerInput())

    # Assert
    assert simulation.state.crystals == []
    assert simulation.state.score == POINTS_PER_CRYSTAL


def test_update_keeps_non_colliding_crystal_and_score() -> None:
    # Arrange
    crystal = Crystal((4.0, 4.0))
    simulation = make_simulation(crystals=[crystal])

    # Act
    simulation.update(0.0, PlayerInput())

    # Assert
    assert simulation.state.crystals == [crystal]
    assert simulation.state.score == 0


def test_update_collects_multiple_colliding_crystals_in_one_frame() -> None:
    # Arrange
    crystals = [Crystal((1.2, 1.2)), Crystal((1.6, 1.6))]
    simulation = make_simulation(crystals=crystals)

    # Act
    simulation.update(0.0, PlayerInput())

    # Assert
    assert simulation.state.crystals == []
    assert simulation.state.score == 2 * POINTS_PER_CRYSTAL
