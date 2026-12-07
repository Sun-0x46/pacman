import json
import logging

from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

DEFAULT_CONFIG = {
    "highscore_filename": "highscores.json",
    "levels": [
        {"width": 15, "height": 15}
    ],
    "lives": 3,
    "pacgum": 42,
    "points_per_pacgum": 10,
    "points_per_super_pacgum": 50,
    "points_per_ghost": 200,
    "seed": 42,
    "level_max_time": 90,
}


class Parser:
    def __init__(self, filename: str = "config.json") -> None:
        self.filename = Path(filename)

    def parse(self) -> dict[str, Any]:
        config = DEFAULT_CONFIG

        try:
            content = self.filename.read_text(encoding="utf-8")
            content = self.remove_comments(content)
            raw_config = json.loads(content)

            if not isinstance(raw_config, dict):
                logger.warning("Config must be a Json object: using defaults.")
                return config
                

            return self.validate(raw_config, config)

        except FileNotFoundError:
            logging.warning("Config file not found: using defaults.")
        except json.JSONDecodeError as e:
            logging.warning("Invalid JSON format: using defaults.")
        except OSError as e:
            logging.warning("Could not read the config file: usin defaults.")
        return config


    def remove_comments(self, content: str) -> str:
        return "\n".join(
                line 
                for line in content.splitlines()
                if not line.lstrip().startswith(("#", "//"))
        )


    def validate(self, raw: dict[str, Any], config: dict[str, Any]) -> dict[str, Any]:
        config["highscore_filename"] = self.string_value(
                raw, "highscore_filename", config["highscore_filename"]
        )
        #unknow params are ignored!

        for key in (
                "lives",
                "pacgum",
                "points_per_pacgum",
                "points_per_ghost",
                "points_per_super_pacgum",
                "level_max_time"
        ):
            config[key] = self.int_value(raw, key, config[key], minimum=1)

        #seed can be anything, it just needs to be in int!
        config["seed"] = self.int_value(raw, "seed", config["seed"])
        config["levels"] = self.levels_value(raw, "levels", config["levels"])
        
        return config


    def string_value(self, raw: dict, key: str, default_config: str) -> str:
        value = raw.get(key, default_config)

        if isinstance(value, str) and value.strip():
            return value

        logger.warning("Invalid '%s': using defaults '%r'", key, default_config)
        return default_config


    def int_value(self, raw: dict, key: str, default_config: int, minimum: int | None = None, ) -> int:
        value = raw.get(key, default_config)

        valid = isinstance(value, int) and not isinstance(value, bool)

        if valid and (minimum is None or value >= minimum):
            return value

        logger.warning("Invalid '%s': using defaults '%r'", key, default_config)
        return default_config 

            

    def levels_value(self, raw: dict, key: str, default_config: list[dict[str, Any]]) -> list[dict[str, Any]]:
        value = raw.get(key, default_config)

        if not isinstance(value, list) or not value:
            logging.warning("invalid 'levels': using default levels.")
            return default_config.copy()

        validated_levels = []

        for index, level in enumerate(value):
            if not isinstance(level, dict):
                logger.warning("Invalid level '%d': using defaults level", index)
                validated_levels.append(default_config[0].copy())
                continue

            width = self.dimension_value(level, "width", index)
            height = self.dimension_value(level, "height", index)

            validated_levels.append({
                "width": width,
                "height": height,
            })

            return validated_levels

        
    def dimension_value(self, level: dict[str, Any], key: str, index: int) -> int:
        value = level.get(key)

        if isinstance(value, int) and not isinstance(value, bool) and value > 0:
            return value

        default = DEFAULT_CONFIG["levels"][0][key]
        logger.warning("Invalid '%s' in level %d: using default %d.", key, index, default)
        return default

