"""
Renderer assembler module that integrates and orchestrates rendering
components.

This module provides the RendererAssembler class which acts as a central hub
for assembling game renderer components including drawer engines, image assets,
and text loaders. It initializes game logic managers and sets up the rendering
engine for the Pac-Man game.
"""

import logging
from pathlib import Path
from src.PacMan.validation_contracts.valid_game_config import ValidBoardConfig
from src.PacMan.renderer.assets import ImgsAsset
from src.PacMan.database.db_mng import DatabaseManager
from src.PacMan.game_logic.gamemanager.gamelogicmng import GameLogicManager
from src.PacMan.renderer.renderer_engine import PyGMiniLibXEmulator
from src.PacMan.game_logic.gamemanager.game_sm import IGameState, InGameState
from src.PacMan.renderer.asset_factories.imgs_loading_factory import (
                                            ConfiguratorT,
                                            BackgroundLoader,
                                            BoardLoader,
                                            ImageLoader,
                                            ReturnLoader,
                                            LivesLoader,
                                            MenuLoader,
                                            GameOverLoader,
                                            GhostsLoader,
                                            PacManLoader)
from src.PacMan.renderer.asset_factories.text_loading_factory import (
                                            TextLoader,
                                            HubTextLoader,
                                            InfoTextLoader,
                                            MsgTextLoader,
                                            InputTextLoader)
from src.PacMan.renderer.drawer_engine import BoardDrawerEngine


logger = logging.getLogger(__name__)


class RendererAssembler:
    """
    Assembles and orchestrates renderer components for the Pac-Man game.

    This class integrates image assets, text loaders, and drawer engines to
    provide a complete rendering pipeline for the game. It handles
    initialization of game logic managers and sets up the rendering engine
    with appropriate configurations.

    Args:
        config: ValidBoardConfig instance containing game board configuration.
    """

    def __init__(self, config: ValidBoardConfig) -> None:
        """
        Initialize the RendererAssembler with given configuration.

        Sets up internal mappings for image and text assets based on the
        provided configuration. Creates a drawer engine and establishes the
        working directory context.

        Args:
            config: Configuration object containing board size, panels
                    properties, and other game parameters.

        Attributes:
            _config: The configuration instance stored for later use.
            drawer: BoardDrawerEngine instance for drawing operations.
            cwd: Working directory path resolved from the file's location.
            _imgasset_map: Dictionary mapping asset types to their loader
                           instances.
            _textasset_map: Dictionary mapping text types to their loader
                            instances.
        """
        self._config = config
        self.drawer: BoardDrawerEngine = BoardDrawerEngine()
        self.cwd = Path(__file__).resolve().parent
        self._imgasset_map: dict[str, ImageLoader] = {
            "background": BackgroundLoader(),
            "board": BoardLoader(),
            "lives": LivesLoader(),
            "info": ReturnLoader(),
            "menus": MenuLoader(),
            "ghosts": GhostsLoader(),
            "pacman": PacManLoader(),
            "gameover": GameOverLoader()
        }
        self._textasset_map: dict[str, TextLoader] = {
            'hub': HubTextLoader(),
            'info': InfoTextLoader(),
            'input_entry': InputTextLoader(),
            'input_msg': MsgTextLoader(),
        }

    def init_glm(
            self,
            databasemng: DatabaseManager,
            cheat: bool = False,
            state: type[IGameState] = InGameState) -> GameLogicManager:
        """
        Initialize the game logic manager with database and configuration.

        Creates a GameLogicManager instance with the provided database manager,
        cheating flag, and initial game state. Handles potential initialization
        failures by logging errors and exiting gracefully.

        Args:
            databasemng: DatabaseManager instance for persistence operations.
            cheat: Flag indicating whether to enable cheating mode
                   (default False).
            state: Initial game state type, defaults to InGameState.

        Returns:
            GameLogicManager instance ready for gameplay.

        Raises:
            SystemExit: If initialization fails with a fatal error.
        """
        try:
            return GameLogicManager(databasemng=databasemng,
                                    cheating=cheat,
                                    start_state=state)
        except Exception:
            logger.error("FATAL: maze couldnot be made with following params: "
                         f"perfect True, seed 42, config: {self._config}")
            raise SystemExit(1)

    def init_drawer(self) -> None:
        """
        Initialize the drawer engine with configuration.

        Computes and sets up the drawer component using the stored
        configuration.
        This prepares the drawer for rendering game elements on the board.
        """
        self.drawer.compute(self._config)

    def init_engine(self) -> PyGMiniLibXEmulator:
        """
        Initialize the rendering engine with computed dimensions.

        Creates a PyGMiniLibXEmulator instance based on the configuration's
        size properties.
        Calculates display dimensions accounting for hub panels.
        Logs fatal error and exits if size cannot be determined.

        Returns:
            PyGMiniLibXEmulator instance configured for game rendering.

        Raises:
            SystemExit: If board size cannot be retrieved from configuration.
        """
        if self._config and self._config.size and self._config.hub_panels_prop:
            return PyGMiniLibXEmulator(self._config.size,
                                       self._config.size + 2 * int(
                                        self._config.size /
                                        self._config.hub_panels_prop
                                        ))
        else:
            logger.error("FATAL: we could not get the size to build "
                         "the emulator (init_engine)")
            raise SystemExit(1)

    def img_loader_factdispatcher(
            self,
            folder: str,
            event: ConfiguratorT | None = None
    ) -> ImgsAsset:
        """
        Factory dispatcher for image asset loading based on folder context.

        Routes image loading requests to appropriate loaders based on the
        folder path or content keywords. Handles various asset types including
        lives, instructions, menus, game over screens, background, board,
        ghosts, and pacman sprites.

        Args:
            folder: Folder path or identifier determining asset type.
            event: Optional configurator event containing additional context.

        Returns:
            ImgsAsset instance loaded by the appropriate loader for the
            context.
        """
        if 'live' in folder:
            return self._imgasset_map['lives'].load(folder, self)
        if 'instructions' in folder or 'leader' in folder:
            return self._imgasset_map['info'].load(folder, self, event)
        # above the ones that ALSO might contain 'menus' word in folder
        if 'menus' in folder:
            return self._imgasset_map['menus'].load(folder, self, event)
        if 'gameover' in folder:
            return self._imgasset_map['gameover'].load(folder, self, event)
        if 'background' in folder:
            return self._imgasset_map['background'].load(folder, self)
        if 'board' in folder:
            return self._imgasset_map['board'].load(folder, self)
        if 'ghosts' in folder:
            return self._imgasset_map['ghosts'].load(folder, self, event)
        if 'pacman' in folder:
            return self._imgasset_map['pacman'].load(folder, self, event)
        return ImgsAsset()

    def text_loader_factdispatcher(
            self,
            folder: str,
            msg: str
            ) -> ImgsAsset:
        """
        Factory dispatcher for text asset loading based on folder context.

        Routes text rendering requests to appropriate loaders based on the
        folder path or content keywords. Handles various text types including
        hub screens, info messages, and input fields.

        Args:
            folder: Folder path or identifier determining text type.
            msg: Message string to be rendered.

        Returns:
            ImgsAsset instance containing the loaded/rendered text asset.
        """
        if 'hub' in folder:
            return self._textasset_map['hub'].upload_text(
                folder,
                msg,
                self
            )
        if ('instructions' in folder
                or 'leaderboard' in folder
                or 'registration' in folder):
            return self._textasset_map['info'].upload_text(
                folder,
                msg,
                self
            )
        if ('input_msg' in folder):
            return self._textasset_map['input_msg'].upload_text(
                folder,
                msg,
                self
            )
        if ('input_entry' in folder):
            return self._textasset_map['input_entry'].upload_text(
                folder,
                msg,
                self
            )
        return ImgsAsset()
