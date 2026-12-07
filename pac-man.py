import sys
import argparse

from src.parser import Parser
from src.window import Game




def main():
    arg_parse = argparse.ArgumentParser()
    arg_parse.add_argument("config_file", help="Path to JSON config file")
    args = arg_parse.parse_args()

    parse = Parser(args.config_file)
    config = parse.parse()
    
    game = Game(config)
    game.run()




if __name__ == "__main__":
    try:
        main()
    except ValueError as e:
        print(f"[Error] {e}", file=sys.stderr)
        sys.exit(1)



