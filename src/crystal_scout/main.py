import logging

from crystal_scout.pygame_app.app import Game

logger = logging.getLogger(__name__)


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s | %(name)s | %(message)s",
    )

    logger.info("Starting Crystal Scout")
    Game().run()
    logger.info("Crystal Scout stopped")


if __name__ == "__main__":
    main()
