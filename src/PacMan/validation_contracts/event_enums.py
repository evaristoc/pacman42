"""This module defines event enumerations for the PacMan application."""

from enum import Enum, auto


class IEventEnums(Enum):
    """Base interface for all event enums."""
    pass


class MainMenuEvents(IEventEnums):
    """Events for the main menu."""
    START = auto()
    INSTRUCTIONS = auto()
    HIGHSCORES = auto()
    EXIT = auto()


class InstructionMenuEvents(IEventEnums):
    """Events for the instruction menu."""
    RETURN = auto()


class HighScoreMenuEvents(IEventEnums):
    """Events for the high score menu."""
    RETURN = auto()


class PauseMenuEvents(IEventEnums):
    """Events for the pause menu."""
    PAUSED = auto()
    CONTINUE = auto()
    EXIT = auto()


class InGameEvents(IEventEnums):
    """Events for in-game actions."""
    PACMAN_NORTH = auto()
    PACMAN_EAST = auto()
    PACMAN_SOUTH = auto()
    PACMAN_WEST = auto()
    PAUSE = auto()
    LEVEL_SKIP = auto()


class HighScoreRegisterEvents(IEventEnums):
    """Events for high score registration."""
    REGISTER = auto()
    CANCEL = auto()
    # INPUT = auto()


class GameOverPlayerLostEvents(IEventEnums):
    """Events for game over (player lost)."""
    LOST = auto()


class GameOverPlayerWonEvents(IEventEnums):
    """Events for game over (player won)."""
    WON = auto()


class RegisterMenuEvents(IEventEnums):
    """Events for registration menu."""
    REGISTER_NAME = auto()
    ENTRY = auto()


class RegistrationFailedEvents(IEventEnums):
    """Events for registration failure."""
    FAILED = auto()


class RegistrationSuccesEvents(IEventEnums):
    """Events for registration success."""
    SUCCESS = auto()
