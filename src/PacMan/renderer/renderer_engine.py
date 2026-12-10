"""
Module providing emulation for MinilibX-like graphics operations using Pygame.

This module encapsulates low-level graphical operations such as window
creation, image handling, and text rendering, simulating the behavior
of the MinilibX library commonly used in such projects.
"""

from pathlib import Path
import pygame
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from enum import IntEnum
from typing import Any, Callable, TypeAlias
from src.PacMan.app_config.console import console
from src.PacMan.renderer.game_loop import GameLoop

TLoopHookCB: TypeAlias = Callable[[Any], int]
PixelBuffer: TypeAlias = np.ndarray


class RGBA(IntEnum):
    """Enumeration for RGBA channel indices."""
    R = 0
    G = 1
    B = 2
    A = 3


class PyGMiniLibXEmulator:
    """
    Emulator class for the MinilibX graphics library.

    Provides a simplified interface for window management, image display,
    and event looping by wrapping Pygame functionalities.

    Attributes:
        width: Width of the emulator window.
        height: Height of the emulator window.
        screen: Pygame surface representing the window.
        view_w: Viewport width.
        view_h: Viewport height.
        _loop_hook: Optional callback for the main loop.
        _loop_param: Parameter passed to the loop hook.
    """

    def __init__(self,
                 width: int,
                 height: int,
                 title: str = "Pocket Pac-man") -> None:
        """
        Initialize the graphics emulator.

        Args:
            width: Width of the window.
            height: Height of the window.
            title: Title of the window (default "Pocket Pac-man").
        """
        pygame.init()
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((self.width,
                                               self.height))
        self.view_w, self.view_h = self.screen.get_size()
        pygame.display.set_caption(title)
        self._loop_hook: TLoopHookCB | None = None
        self._loop_param: Any = None

    def pygmlx_new_image(self,
                         width: int,
                         height: int) -> 'PyGMLXImageEmulator':
        """
        Create a new blank image buffer.

        Args:
            width: Width of the image.
            height: Height of the image.

        Returns:
            PyGMLXImageEmulator instance.
        """
        return PyGMLXImageEmulator(width, height)

    def pygmlx_new_png_image(self,
                             width: int,
                             height: int) -> 'PyMLXPNGEmulator':
        """
        Create a new image buffer for PNG loading.

        Args:
            width: Width of the image.
            height: Height of the image.

        Returns:
            PyMLXPNGEmulator instance.
        """
        return PyMLXPNGEmulator(width, height)

    def pygmlx_new_text_image(self,
                              width: int,
                              height: int,
                              font: int = 16,
                              color: int = 0xFFF) -> 'PyGMLXTextEmulator':
        """
        Create a new text image buffer.

        Args:
            width: Width of the text area.
            height: Height of the text area.
            font: Font size (default 16).
            color: Text color in hex (default 0xFFF).

        Returns:
            PyGMLXTextEmulator instance.
        """
        return PyGMLXTextEmulator(
            width=width,
            height=height,
            font_size=font,
            color=color)

    def pygmlx_put_image_to_window(self,
                                   img: 'PyGMLXImageEmulator',
                                   x: int,
                                   y: int) -> None:
        """
        Draw an image buffer to the window surface.

        Args:
            img: Image to draw.
            x: X-coordinate position.
            y: Y-coordinate position.
        """
        surface = pygame.image.frombuffer(img.buffer.tobytes(),
                                          (img.width, img.height),
                                          "RGBA")
        self.screen.blit(surface, (x, y))
        pygame.display.flip()

    def mlx_loop_hook(self,
                      funct_ptr: TLoopHookCB | None,
                      param: Any = None
                      ) -> None:
        """
        Set the loop hook callback.

        Args:
            funct_ptr: Callable hook function.
            param: Parameter to pass to the hook.
        """
        self._loop_hook = funct_ptr
        self._loop_param = param

    def pygmlx_loop(self, gameloop: GameLoop) -> None:
        """
        Start the game main loop.

        Args:
            gameloop: GameLoop object managing state.
        """
        clock: pygame.time.Clock = pygame.time.Clock()
        running = True
        tick = 0
        while running:
            gameloop.event_queue = pygame.event.get()
            running = gameloop.state_loop(tick)
            if self._loop_hook is not None:
                result = self._loop_hook(self._loop_param)
                if result == 0:
                    break
            clock.tick(60)
            tick += 1


class PyGMLXImageEmulator:
    """
    Emulator class for image data buffers.

    Attributes:
        width: Image width.
        height: Image height.
        buffer: NumPy array holding RGBA pixel data.
    """

    def __init__(self,
                 width: int,
                 height: int
                 ) -> None:
        """
        Initialize the image emulator.

        Args:
            width: Width of the buffer.
            height: Height of the buffer.
        """
        self.width = width
        self.height = height
        self.buffer = np.zeros((self.height,
                                self.width,
                                4), dtype=np.uint8)

    def contains(self,
                 x: int,
                 y: int,
                 start_x: int,
                 start_y: int) -> bool:
        """
        Check if coordinates are within this image area.

        Args:
            x: X-coordinate to check.
            y: Y-coordinate to check.
            start_x: X-offset of image.
            start_y: Y-offset of image.

        Returns:
            True if (x, y) is inside, False otherwise.
        """
        return (
            start_x <= x < start_x + self.width
            and start_y <= y < start_y + self.height
        )

    def pygput_pixel(self,
                     x: int,
                     y: int,
                     color: int) -> None:
        """
        Set pixel color at specific coordinates.

        Args:
            x: X-coordinate.
            y: Y-coordinate.
            color: Color value in hex format.
        """
        r: int = (color >> 16) & 0xFF
        g: int = (color >> 8) & 0xFF
        b: int = color & 0xFF
        a: int = 255
        self.buffer[y, x, RGBA.R] = r
        self.buffer[y, x, RGBA.G] = g
        self.buffer[y, x, RGBA.B] = b
        self.buffer[y, x, RGBA.A] = a

    def pygget_data_addr(self) -> tuple[PixelBuffer, int, int]:
        """
        Return the raw buffer and line size for manipulation.

        Returns:
            Tuple containing the buffer, bits per pixel, and line size.
        """
        line_size = self.width * 4
        return self.buffer, 32, line_size

    def pygll_process_pixels_loop(self) -> None:
        """
        Process all pixels in the buffer.
        """
        for y in range(self.height):
            for x in range(self.width):
                r, g, b, a = self.buffer[y, x]
                self.buffer[y, x, 0] = 255 - r

    def pygll_save_img(self, filepath: str) -> None:
        """
        Save the buffer to a file.

        Args:
            filepath: Target file path.
        """
        pil_img = Image.fromarray(self.buffer, mode="RGBA")
        pil_img.save(filepath)

    def pygll_resize(self, new_width: int, new_height: int) -> None:
        """
        Resize the buffer.

        Args:
            new_width: Target width.
            new_height: Target height.
        """
        pil_img = Image.fromarray(self.buffer, mode="RGBA")
        resized_img = pil_img.resize((new_width,
                                      new_height),
                                     Image.Resampling.LANCZOS)
        self.width = new_width
        self.height = new_height
        self.buffer = np.array(resized_img, dtype=np.uint8)


class PyMLXPNGEmulator(PyGMLXImageEmulator):
    """Emulator for PNG image loading."""
    def pygput_from_png(self,
                        file_path: str
                        ) -> None:
        """
        Load image data from a PNG file.

        Args:
            file_path: Path to PNG file.
        """
        with Image.open(file_path) as pil_img:
            rgba_img = pil_img.convert("RGBA")
            w, h = rgba_img.size
            self.width = w
            self.height = h
            self.buffer[:] = np.array(rgba_img,
                                      dtype=np.uint8)


class PyGMLXTextEmulator(PyGMLXImageEmulator):
    """
    Emulator class for text rendering.

    Attributes:
        font_path: Path to the font file.
        font_size: Size of the font.
        color: Text color.
        font: Loaded font object.
    """
    def __init__(
        self,
        width: int,
        height: int,
        font_path: str = "CONSOLA.TTF",
        font_size: int = 16,
        color: int = 0xFFFFFF
    ) -> None:
        """
        Initialize the text emulator.

        Args:
            width: Buffer width.
            height: Buffer height.
            font_path: Font filename.
            font_size: Font size.
            color: Color hex.
        """
        super().__init__(width, height)
        cwd = Path(__file__).resolve().parent.parent
        self.font_path = cwd / 'assets/fonts' / font_path
        self.font_size = font_size
        self.color = color
        self.font: ImageFont.FreeTypeFont | ImageFont.ImageFont
        self._load_font()

    def _load_font(self) -> None:
        """Load the specified font, fallback to default if failure."""
        try:
            self.font = ImageFont.truetype(
                self.font_path,
                self.font_size)
        except (IOError, OSError) as err:
            console.print("[bold yellow] font was not found at: "
                          f"{self.font_path} --- "
                          f"setting to default ({err})")
            self.font = ImageFont.load_default()

    def pygput_from_text(
            self,
            x: int,
            y: int,
            text: str) -> None:
        """
        Draw text onto the buffer.

        Args:
            x: X-coordinate for text.
            y: Y-coordinate for text.
            text: Text content to render.
        """
        r = (self.color >> 16) & 0xFF
        g = (self.color >> 8) & 0xFF
        b = self.color & 0xFF
        a = 255
        pil_img = Image.fromarray(self.buffer,
                                  mode="RGBA")
        draw = ImageDraw.Draw(pil_img)
        draw.text((x, y),
                  text,
                  fill=(r, g, b, a),
                  font=self.font)
        self.buffer[:] = np.array(pil_img,
                                  dtype=np.uint8)

    def _measure_text(self, text: str) -> tuple[int, ...]:
        """
        Measure the bounding box of the given text.

        Args:
            text: Text to measure.

        Returns:
            Tuple with bounding box values.
        """
        dummy_img = Image.new("RGBA", (1, 1))
        draw = ImageDraw.Draw(dummy_img)
        bbox = draw.textbbox((0, 0), text, font=self.font)
        return tuple(int(value) for value in bbox)

    def pygll_put_text_fitted(
            self,
            x: int,
            y: int,
            text: str) -> None:
        """
        Render text fitting into the buffer area.

        Args:
            x: X-coordinate.
            y: Y-coordinate.
            text: Text content to render.
        """
        bbox = self._measure_text(text)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]

        target_x = min(max(x, 0), self.width - text_w)
        target_y = min(max(y, 0), self.height - text_h)
        self.pygput_from_text(target_x, target_y, text)
