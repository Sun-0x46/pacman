from mazegenerator import MazeGenerator

from typing import Dict

class Game:
    def __init__(self, config: Dict) -> None:
        self.config = config

        level = config["levels"][0]

        self.maze_generator = MazeGenerator(
                size=(level["width"], level["height"]),
                seed=config["seed"]
        )

        self.maze = self.maze_generator.maze
