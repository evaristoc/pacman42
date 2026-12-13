import logging
from types import MethodType
# from src.PacMan.app_config.config import MAZE_NR_CELLS, PLAYER_LIVES
# import src.PacMan.app_config.config as internal_config
from src.PacMan.validation_contracts.valid_game_config import (
    ValidAppEntriesConfig,
    ValidBoardConfig)
from src.PacMan.validation_contracts.parser import DataProcessor
from src.PacMan.renderer.game_loop import GameLoop
from src.PacMan.renderer.renderer_engine import PyGMiniLibXEmulator
from src.PacMan.renderer.renderer_assembler import RendererAssembler
from src.PacMan.renderer.drawer_engine import BoardDrawerEngine
from src.PacMan.renderer.assets import (
                                ImgsAsset,
                                Assets,
                                AssetRegistry)
from src.PacMan.game_logic.gamemanager.gamelogicmng import GameLogicManager
from src.PacMan.database.db_mng import DatabaseManager, create_database_mng

logger = logging.getLogger(__name__)


class PacManApp:
    """
    The main application class for the PacMan game.
    It handles configuration loading, game state initialization,
    asset registry management, and starts the game loop.
    """

    def __init__(self) -> None:
        """
        Initialize the PacManApp instance with default
        null values for its components.
        """
        self.assembler: RendererAssembler | None = None
        self.drawer: BoardDrawerEngine | None = None
        self.pygmlx: PyGMiniLibXEmulator | None = None
        self.dbm: DatabaseManager | None = None
        self.glm: GameLogicManager | None = None
        self.assetregistry: AssetRegistry | None = None

    def __str__(self) -> str:
        """
        Return a string representation of the PacManApp instance.
        """
        return "I am PacMan!"

    def get_config(self, path_to_config: str) -> ValidAppEntriesConfig:
        """
        Load and validate the game configuration from a specified file path.

        Args:
            path_to_config: The file system path to the JSON configuration
            file.

        Returns:
            A validated ValidAppEntriesConfig object.
        """
        # path_to_config: str = str(Path.cwd / 'configs' / 'configs.json')
        raw_data = DataProcessor.load_dataset(path_to_config)
        return DataProcessor.resolve_and_validate(**raw_data)
        # try:
        #     return DataProcessor.resolve_and_validate(**raw_data)
        # except Exception as err:
        #     console.print("FATAL: error when loading config json: "
        #                   f"{err}")
        #     raise SystemExit(1)

    def load_game(self, config: ValidBoardConfig) -> None:
        """
        Initialize the game world by assembling components based
        on the provided configuration.

        This method sets up the renderer assembler, database manager,
        game logic manager, and registers all game assets (images,
        text, event handlers) into an asset registry.

        Args:
            config: The validated board configuration for the current level.
        """
        from src.PacMan.validation_contracts.event_enums import (
                                            InGameEvents,
                                            MainMenuEvents,
                                            PauseMenuEvents,
                                            InstructionMenuEvents,
                                            GameOverPlayerLostEvents,
                                            GameOverPlayerWonEvents,
                                            HighScoreMenuEvents,
                                            HighScoreRegisterEvents)
        from src.PacMan.renderer.event_handlers import (
                                                pacman_eh,
                                                returns_eh,
                                                menugeneral_eh,
                                                input_eh
                                                )
        from src.PacMan.game_logic.gamemanager.game_sm import (
                                                InGameState,
                                                MainMenuState,
                                                PauseMenuState,
                                                GameOverPlayerLost,
                                                GameOverPlayerWon,
                                                InstructionsMenuState,
                                                HighScoreMenuState,
                                                HighScoreRegisterState,
                                                RegisterMenuState)
        from src.PacMan.game_logic.ingame.characters.ghosts.ghosts import (
                                                GhostName)
        try:
            # assembler is a short live object only for assembling
            self.assembler = RendererAssembler(config)
            # drawer will control all relevant metrics
            # it will also paint the canvas
            self.dbm = create_database_mng()
            self.glm = self.assembler.init_glm(self.dbm,
                                               self
                                               .assembler
                                               ._config.cheat,
                                               MainMenuState)
            # self.assembler._config = self.assembler._config.model_copy(
            #     update={"nb_cells": MAZE_NR_CELLS,
            #             "lives": PLAYER_LIVES})
            # NOTE: now assembler is also a drawer (strongly related)
            self.assembler.init_drawer()
            self.pygmlx = self.assembler.init_engine()
            # self.maze = self.glm.session.maze
            background: ImgsAsset = self.assembler\
                .img_loader_factdispatcher(
                                        "background",
                                        None)
            board: ImgsAsset = self.assembler\
                .img_loader_factdispatcher(
                                        "board",
                                        None)
            ghosts: ImgsAsset = self.assembler\
                .img_loader_factdispatcher(
                                        "ghosts",
                                        GhostName)
            pacman: ImgsAsset = self.assembler\
                .img_loader_factdispatcher(
                                        "pacman",
                                        InGameEvents)
            pacman.event_handler = MethodType(pacman_eh, pacman)
            main_menu: ImgsAsset = self.assembler\
                .img_loader_factdispatcher(
                                        "menus/main",
                                        MainMenuEvents)
            main_menu.event_handler = MethodType(menugeneral_eh, main_menu)
            pause_menu: ImgsAsset = self.assembler\
                .img_loader_factdispatcher(
                                        "menus/pause",
                                        PauseMenuEvents)
            pause_menu.event_handler = MethodType(menugeneral_eh, pause_menu)
            instructions: ImgsAsset = self.assembler\
                .text_loader_factdispatcher(
                                        "instructions_text",
                                        """
      --- INSTRUCTIONS ---

    --> right arrow == move right
    <-- left arrow == move left
    ^   up arrow == move up
    v   down arrow == move down

    'space' pause game
    'c'     cheat the level
                                        """
                                        )
            instructions_menu: ImgsAsset = self.assembler\
                .img_loader_factdispatcher(
                                        "menus/instructions",
                                        InstructionMenuEvents)
            instructions_menu.event_handler = MethodType(returns_eh,
                                                         instructions_menu)
            leaderboard_menu: ImgsAsset = self.assembler\
                .img_loader_factdispatcher(
                                        "menus/leaderboard",
                                        HighScoreMenuEvents)
            leaderboard: ImgsAsset = self.assembler\
                .text_loader_factdispatcher(
                                    "leaderboard_table",
                                    f"{'username':<10} | {'score':<5}"
                                    )
            leaderboard_menu.event_handler = MethodType(returns_eh,
                                                        leaderboard_menu)
            register_menu: ImgsAsset = self.assembler\
                .img_loader_factdispatcher(
                                        "menus/register",
                                        HighScoreRegisterEvents)
            # register_input: ImgsAsset = self.assembler\
            #     .text_loader_factdispatcher(
            #                             "reg_input",
            #                             "{}_"
            #     )
            register_menu.event_handler = MethodType(menugeneral_eh,
                                                     register_menu)
            gameoverlost_menu: ImgsAsset = self.assembler\
                .img_loader_factdispatcher(
                                        "menus/gameoverlost",
                                        GameOverPlayerLostEvents)
            gameoverwon_menu: ImgsAsset = self.assembler\
                .img_loader_factdispatcher(
                                        "menus/gameoverwon",
                                        GameOverPlayerWonEvents)
            input_entry: ImgsAsset = self.assembler\
                .text_loader_factdispatcher(
                                        "input_entry",
                                        """
      _
                                        """
                                        )
            input_msg: ImgsAsset = self.assembler\
                .text_loader_factdispatcher(
                                        "input_msg",
                                        ""
                                        )
            input_entry.event_handler = MethodType(input_eh,
                                                   input_entry)
            regsuccess: ImgsAsset = self.assembler\
                .text_loader_factdispatcher(
                                    "RegistrationSuccesState".lower(),
                                    """
      You have been successfully
                  registered.
        """)
            regfailure: ImgsAsset = self.assembler\
                .text_loader_factdispatcher(
                                        "RegistrationFailedState".lower(),
                                        """
            Your registration
                  failed.
\n
              Unfortunately
            your data is lost
                  :(.
                                        """
                                        )

            # three lives
            hub_bottom_img: ImgsAsset = self.assembler\
                .img_loader_factdispatcher(
                                    "menus/hub_bottom/live",
                                    None)
            hub_top: ImgsAsset = self.assembler\
                .text_loader_factdispatcher(
                                        "top_hub",
                                        "Score: {:>8}    Remaining {:>4}secs",
                                    )
            hub_botton_text: ImgsAsset = self.assembler\
                .text_loader_factdispatcher(
                                        "bottom_hub",
                                        "Level: {:>3}",
                                    )
            init_assets: Assets = Assets(
                state_name='init',
                img_assets={
                    background.asset_name: background
                }
            )
            ingame_assets: Assets = Assets(
                state_name=InGameState.__name__,
                img_assets={
                    ghosts.asset_name: ghosts,
                    pacman.asset_name: pacman,
                    board.asset_name: board,
                    hub_top.asset_name: hub_top,
                    hub_bottom_img.asset_name: hub_bottom_img,
                    hub_botton_text.asset_name: hub_botton_text
                },
            )
            main_assets: Assets = Assets(
                state_name=MainMenuState.__name__,
                img_assets={
                    main_menu.asset_name: main_menu
                }
            )
            pause_assets: Assets = Assets(
                state_name=PauseMenuState.__name__,
                img_assets={
                    pause_menu.asset_name: pause_menu
                }
            )
            instructions_assets: Assets = Assets(
                state_name=InstructionsMenuState.__name__,
                img_assets={
                    "text": instructions,
                    "return": instructions_menu
                }
            )
            leaderboard_assets: Assets = Assets(
                state_name=HighScoreMenuState.__name__,
                img_assets={
                    'text': leaderboard,
                    "return": leaderboard_menu
                }
            )
            gameoverlost_assets: Assets = Assets(
                state_name=GameOverPlayerLost.__name__,
                img_assets={
                    gameoverlost_menu.asset_name: gameoverlost_menu
                }
            )
            gameoverwon_assets: Assets = Assets(
                state_name=GameOverPlayerWon.__name__,
                img_assets={
                    gameoverwon_menu.asset_name: gameoverwon_menu
                }
            )
            register_assets: Assets = Assets(
                state_name=HighScoreRegisterState.__name__,
                img_assets={
                    register_menu.asset_name: register_menu
                }
            )
            inputs_assets: Assets = Assets(
                state_name=RegisterMenuState.__name__,
                img_assets={
                    "input_entry": input_entry,
                    "input_msg": input_msg
                }
            )
            regfailed_assets: Assets = Assets(
                state_name='RegistrationFailedState'.lower(),
                img_assets={
                    'RegistrationFailedState'.lower(): regfailure,
                }
            )
            regsuccess_assets: Assets = Assets(
                state_name='RegistrationSuccesState'.lower(),
                img_assets={
                    'RegistrationSuccesState'.lower(): regsuccess
                }
            )
            self.assetregistry = AssetRegistry(
               init=init_assets,
               ingamestate=ingame_assets,
               mainmenustate=main_assets,
               pausemenustate=pause_assets,
               instructionsmenustate=instructions_assets,
               highscoremenustate=leaderboard_assets,
               gameoverplayerlost=gameoverlost_assets,
               gameoverplayerwon=gameoverwon_assets,
               highscoreregisterstate=register_assets,
               registermenustate=inputs_assets,
               registrationsuccesstate=regsuccess_assets,
               registrationfailedstate=regfailed_assets
            )
        except Exception as err:
            logger.exception(err)
            raise SystemExit(1)

    def run(self) -> None:
        """
        Mount the different parts and start the game loop execution.
        """
        if (
            self.pygmlx is not None
            and self.glm is not None
            and self.assembler is not None
            and self.assetregistry is not None
        ):
            gameloop = GameLoop(self.pygmlx,
                                self.glm,
                                self.assembler,
                                self.assetregistry)
            self.pygmlx.pygmlx_loop(gameloop)
