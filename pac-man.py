
import sys
import logging
from pathlib import Path
from src.PacMan.app_config.console import console
# import PacMan
from src import PacMan
from src.PacMan.app_config.setup import setup
import src.PacMan.app_config.config as internal_config

logger = logging.getLogger(__name__)


class Controller:
    def load_game(self,
                  config: str) -> None:
        setup()
        project_root = Path(__file__).resolve().parent
        path_to_config = str((project_root
                              / Path('configs')
                              / Path(config)).resolve())
        pacman = PacMan.PacMan()
        if not PacMan:
            console.print("[bold red]FATAL: library was not found.[/bold red]")
            raise SystemExit()
        valconfig = pacman.get_config(path_to_config=path_to_config)
        internal_config.PLAYER_LIVES = valconfig.board.lives
        internal_config.MAZE_NR_CELLS = valconfig.board.nb_cells
        if not valconfig:
            console.print("[bold red]FATAL: library was not found.[/bold red]")
            raise SystemExit()
        pacman.load_game(config=valconfig.board)
        pacman.run()


if __name__ == "__main__":
    # python pac-man.py load_game --config configs/configs.json
    args = sys.argv
    if len(args) < 2:
        console.print("[bold red]FATAL: no path to a configuration"
                      "file was provided.[/bold red]")
        raise SystemExit(1)
    if len(args) > 2:
        console.print("[bold red]FATAL: too many arguments.[/bold red]")
        raise SystemExit(1)
    try:
        c = Controller()
        c.load_game(args[1])
    except Exception as err:
        logger.exception(err)
        console.print("[bold red]FATAL: the following error ocurred:"
                      f"{type(err)} : {err}[/bold red]")
        raise SystemExit(1)
