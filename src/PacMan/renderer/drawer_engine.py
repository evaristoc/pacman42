"""Board drawer engine for rendering Pac-Man game board elements."""

import logging
from typing import cast, Any
from src.PacMan.validation_contracts.valid_game_config import (
    ValidBoardConfig)
from src.PacMan.renderer.renderer_engine import PyGMLXImageEmulator
from src.PacMan.game_logic.ingame.maze.tile import Tile
from src.PacMan.renderer.renderer_engine import PyGMiniLibXEmulator

logger = logging.getLogger(__name__)


class BoardDrawerEngine:
    """Engine for computing and rendering the Pac-Man board geometry."""

    DEFAULT_COLORS = {
        "background": 0xFF5500FF,
        "fourtytwo": 0xFFFFFFFF,
        "entrance": 0xFF00FF00,
        "exit": 0xFFFF00FF,
        # "walls": 0xFF00AAAA,
        # "path": 0xFF00FF00,
        # "walls": 0xFF00FF00,
        "walls": 0x0101F2,
    }

    def __init__(self) -> None:
        """Initialize the board drawer engine with default configuration."""
        self._size: int = 0
        self._nb_cells: int = 0
        self.__perc_wall: float = .2
        self.__perc_padding: float = .2
        self.__total_cell_size: int = 0
        self.__wall_thickness: int = 0
        self.__interior_cell_size: int = 0
        self.__corrected_size: int = 0
        self.__diff: int = 0
        self.__padding: int = 0
        self.__cell_center: int = 0

    def compute(self, config: ValidBoardConfig) -> None:
        """Compute board dimensions and properties from the provided
        configuration.

        Args:
            config: ValidBoardConfig instance containing size, nb_cells,
                    hub_panels_prop, bg_color, pellet_color, and walls_color.

        Raises:
            SystemExit: If size or nb_cells are not defined in the config.
        """
        if config.size is None or config.nb_cells is None:
            logger.error("Board size and number of cells must be defined")
            raise SystemExit(1)
        self._size = config.size
        self._nb_cells = config.nb_cells
        self.__total_cell_size = int(
            self._size / self._nb_cells
            + self.__perc_wall * int(
                self._size / self._nb_cells
            ))
        self.__wall_thickness = int(
            self.__total_cell_size * self.__perc_wall
        )
        self.__interior_cell_size = (
            self.__total_cell_size - 2 * self.__wall_thickness
        )
        self.__corrected_size = self.__interior_cell_size *\
            self._nb_cells + self.__wall_thickness * (self._nb_cells + 1)
        self.__diff = self._size - self.__corrected_size
        self.__padding = int(
            self.__interior_cell_size * self.__perc_padding
        )
        self.__cell_center = (
            self.__interior_cell_size - 2 * self.__padding
        )
        self.bottompartscreen = config.hub_panels_prop
        self.bg_color = config.bg_color
        self.pellet_color = config.pellet_color
        self.walls_color = config.walls_color

    def init_engine(self) -> PyGMiniLibXEmulator:
        """Initialize and return the PyGMLX image emulator for rendering.

        Returns:
            PyGMiniLibXEmulator: Initialized image emulator instance.

        Raises:
            SystemExit: If height or width are None (fatal error).
        """
        if self._size is not None:
            return PyGMiniLibXEmulator(self._size,
                                       self._size)
        else:
            logger.error("FATAL: height or width found to be None.")
            raise SystemExit()

    @property
    def nb_cells(self) -> None:
        """Return board cell count (currently unused getter)."""
        return

    @property
    def tot_cell_size(self) -> tuple[int, str]:
        """Return total cell size with description.

        Returns:
            Tuple of (total_cell_size, description).
        """
        return (
            self.__total_cell_size,
            "after correcting for initial size / num cells"
            )

    @property
    def interior_cell_size(self) -> tuple[int, str]:
        """Return interior cell size with description.

        Returns:
            Tuple of (interior_cell_size, description).
        """
        return (
                self.__interior_cell_size,
                "calculated as total cell size - wall thickness"
                )

    @property
    def wall_thickness(self) -> tuple[int, float, str]:
        """Return wall thickness, percentage and description.

        Returns:
            Tuple of (wall_thickness, percentage, description).
        """
        return (
            self.__wall_thickness,
            self.__perc_wall,
            f"% calculated against interior cell size "
            f"{self.__interior_cell_size} : {self.__perc_wall}"
            )

    @property
    def corrected_size(self) -> tuple[int, int, str]:
        """Return corrected size and difference with description.

        Returns:
            Tuple of (corrected_size, diff, description).
        """
        return (
            self.__corrected_size,
            self.__diff,
            "corrected size and diff against given size"
            )

    @property
    def bottom_h(self) -> int:
        """Return number of panels that fit in the bottom portion."""
        return int(self.corrected_size[0] / self.bottompartscreen)

    @property
    def margin(self) -> int:
        """Return margin value based on size difference."""
        return int(self.corrected_size[1] / 2)

    @property
    def resized(self) -> int:
        """Return resized cell dimension."""
        return int(self.corrected_size[0] / (2 * self._nb_cells))

    def next_char_coord(self,
                        v: int,
                        isinterp: bool = False,
                        interp: float = 1.0) -> int:
        """Compute next character coordinate for rendering.
        Args:
            v: Character row index.
            isinterp: Whether interpolation mode is active.
            interp: Interpolation factor (default 1.0).
        Returns:
            Calculated coordinate position.
        """
        img_size = self.resized
        tot_cell_size = self.tot_cell_size[0]
        # internal placing of the image on the cell
        refpos = int((tot_cell_size - img_size) / 2)
        unit_step = (self.interior_cell_size[0]
                     + self.wall_thickness[0])
        margin = self.margin
        if isinterp:
            return refpos + int(unit_step * (v + interp)) + margin
        return refpos + unit_step * v + margin

    def draw(
        self,
        target_img: PyGMLXImageEmulator,
        state: Any | list[list[Tile]],
        els: dict[str, int] | None
    ) -> None:
        """Render maze cells, walls, and overlays onto target image.

        Args:
            target_img: The PyGMLXImageEmulator to render onto.
            state: Board state (Any or 2D list of Tile objects).
            els: Optional dictionary of color overrides.
            If None, uses DEFAULT_COLORS.
        """
        elements = self.DEFAULT_COLORS if not els else els
        for r in state:
            for c in r:
                if "walls" in elements:
                    self.__draw_cell_walls(
                        target_img,
                        cast(Tile, c),
                        self.walls_color
                    )
                    self.draw_cell_interior(
                        target_img,
                        c,
                        self.bg_color
                    )

    def draw_cell_interior(
        self,
        target_img: PyGMLXImageEmulator,
        cell: Tile,
        # cell: tuple[int, int],
        color: int
    ) -> None:
        """Draw interior area of a cell using computed geometry.

        Args:
            target_img: The PyGMLXImageEmulator to render onto.
            cell: The Tile object representing the cell.
            color: Fill color for the cell interior.
        """
        x_cell = cell.cell_position_x
        y_cell = cell.cell_position_y
        inter = self.__interior_cell_size
        wall = self.__wall_thickness
        start_x = wall + x_cell * (inter + wall)
        start_y = wall + y_cell * (inter + wall)
        x_area = inter
        y_area = inter
        for dy in range(y_area):
            for dx in range(x_area):
                if (start_x + dx < self.__corrected_size
                        and start_y + dy < self.__corrected_size):
                    target_img.pygput_pixel(start_x + dx, start_y + dy, color)
        if cell.pellet_state.value == 1 or cell.pellet_state.value == 2:
            self.__draw_pellet(target_img,
                               cell,
                               color=self.pellet_color)

    def __draw_pellet(
            self,
            target_img: PyGMLXImageEmulator,
            cell: Tile,
            color: int
    ) -> None:
        """Draw the pellet at the center of a cell.

        Args:
            target_img: The PyGMLXImageEmulator to render onto.
            cell: The Tile object representing the cell.
            color: Color for the pellet.
        """
        x_cell = cell.cell_position_x
        y_cell = cell.cell_position_y
        total = self.__total_cell_size
        center_x = x_cell + int(total / 2)
        center_y = y_cell + int(total / 2)
        if cell.pellet_state.value == 1:
            radius = int(self.__cell_center + self.__cell_center * 0.2)
        if cell.pellet_state.value == 2:
            radius = int(self.__cell_center + self.__cell_center * 3)
            color = 0x0011AAFF
        wall = self.__wall_thickness
        start_x = x_cell * (total - wall)
        start_y = y_cell * (total - wall)
        for dx in range(total):
            for dy in range(total):
                if ((dx - center_x)**2 + (dy - center_y)**2) < radius:
                    target_img.pygput_pixel(start_x + dx, start_y + dy, color)

    def __draw_cell_walls(
        self,
        target_img: PyGMLXImageEmulator,
        cell: Tile,
        color: int
    ) -> None:
        """Draw visible walls of a cell based on wall flags.

        Args:
            target_img: The PyGMLXImageEmulator to render onto.
            cell: The Tile object representing the cell.
            color: Color for the walls.
        """
        x_cell = cell.cell_position_x
        y_cell = cell.cell_position_y
        total = self.__total_cell_size
        wall = self.__wall_thickness
        inter = self.__interior_cell_size
        start_x = x_cell * (total - wall)
        start_y = y_cell * (total - wall)
        if cell.wall_north.value != 1:
            for dx in range(total):
                for dy in range(wall):
                    if (start_x + dx < self.__corrected_size
                            and start_y + dy < self.__corrected_size):
                        target_img.pygput_pixel(start_x + dx,
                                                start_y + dy,
                                                color)
        if cell.wall_west.value != 1:
            for dx in range(wall):
                for dy in range(total):
                    if (start_x + dx < self.__corrected_size
                            and start_y + dy < self.__corrected_size):
                        target_img.pygput_pixel(start_x + dx,
                                                start_y + dy,
                                                color)
        if cell.wall_east.value != 1:
            wall_x = start_x + inter + wall
            for dx in range(wall):
                for dy in range(total):
                    if (wall_x + dx < self.__corrected_size
                            and start_y + dy < self.__corrected_size):
                        target_img.pygput_pixel(wall_x + dx,
                                                start_y + dy,
                                                color)
        if cell.wall_south.value != 1:
            wall_y = start_y + inter + wall
            for dy in range(wall):
                for dx in range(total):
                    if (start_x + dx < self.__corrected_size
                            and wall_y + dy < self.__corrected_size):
                        target_img.pygput_pixel(start_x + dx,
                                                wall_y + dy,
                                                color)
