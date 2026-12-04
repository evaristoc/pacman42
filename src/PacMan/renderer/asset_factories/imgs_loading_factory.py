"""This module defines image loader strategies for the PacMan renderer."""

import logging
from collections import deque
from abc import ABC, abstractmethod
from pathlib import Path
from PIL import Image
from typing import Union, TypeVar, TYPE_CHECKING
from src.PacMan.validation_contracts.event_enums import (
                                            IEventEnums)
from src.PacMan.renderer.assets import (
                                Source,
                                ImgMetadata,
                                ImgsAsset
                                )
from src.PacMan.renderer.renderer_engine import (PyGMLXImageEmulator,
                                                 PyMLXPNGEmulator,)
from src.PacMan.game_logic.ingame.characters.ghosts.ghosts import GhostName
from src.PacMan.renderer.drawer_engine import BoardDrawerEngine
if TYPE_CHECKING:
    from src.PacMan.renderer.renderer_assembler import RendererAssembler


ConfiguratorT = TypeVar('ConfiguratorT', bound=Union[type[IEventEnums],
                                                     type[GhostName],
                                                     BoardDrawerEngine])

logger = logging.getLogger(__name__)


class ImageLoader(ABC):
    """The interface all specific image loaders must implement."""
    @abstractmethod
    def load(self,
             folder: str,
             assembler: 'RendererAssembler',
             configurator: ConfiguratorT | None = None
             ) -> ImgsAsset:
        """
        Load images for a specific asset category.

        Args:
            folder: The folder name where assets are located.
            assembler: The renderer assembler instance.
            configurator: An optional configuration type.

        Returns:
            The loaded ImgsAsset.
        """
        pass


class BackgroundLoader(ImageLoader):
    """Loader strategy for the background image."""
    def load(
            self,
            folder: str,
            assembler: 'RendererAssembler',
            configurator: ConfiguratorT | None = None
    ) -> ImgsAsset:
        """
        Load background assets.

        Args:
            folder: The folder name where assets are located.
            assembler: The renderer assembler instance.
            configurator: An optional configuration type.

        Returns:
            The loaded background ImgsAsset.

        Raises:
            SystemExit: If parameters are invalid.
        """
        if configurator:
            logger.error("configurator should not be accessed for this "
                         "strategy")
            raise SystemExit(1)
        if (assembler is None or
                assembler._config.hub_panels_prop is None or
                assembler._config.size is None):
            logger.error(f"Parameters of {folder} loader should have a value")
            raise SystemExit(1)
        else:
            w = assembler._config.size
            hub = int(assembler._config.size /
                      assembler._config.hub_panels_prop)
            h = w + 2 * hub
        metadata: ImgMetadata = ImgMetadata(
                x_pos_prop=0,
                y_pos_prop=0,
                bg_color=assembler._config.bg_color
            )
        source = Source(
            img=PyGMLXImageEmulator(w, h),
            metadata=metadata,
            type='computed'
        )
        for y in range(h):
            for x in range(w):
                if metadata.bg_color is not None:
                    source.img.pygput_pixel(
                        x,
                        y,
                        metadata.bg_color
                    )
        return ImgsAsset(
            asset_name=folder,
            sources={
                folder: source
            }
        )


class LivesLoader(ImageLoader):
    """Loader strategy for life icons."""
    def load(
            self,
            folder: str,
            assembler: 'RendererAssembler',
            configurator: ConfiguratorT | None = None
    ) -> ImgsAsset:
        """
        Load life icon assets.

        Args:
            folder: The folder name where assets are located.
            assembler: The renderer assembler instance.
            configurator: An optional configuration type.

        Returns:
            The loaded life icon ImgsAsset.

        Raises:
            SystemExit: If parameters are invalid or image loading fails.
        """
        if configurator:
            logger.error("configurator should not be accessed for this "
                         "strategy")
            raise SystemExit(1)
        if (assembler is None or
                assembler.drawer is None or
                assembler._config.hub_panels_prop is None or
                assembler._config.size is None):
            logger.error(f"Parameters of {folder} loader should have a value")
            raise SystemExit(1)
        _assets = assembler.cwd.parent / 'assets' / folder
        _names = [folder.split('/')[-1].upper()
                  for _ in range(assembler._config.lives)]
        imgassets: ImgsAsset = ImgsAsset(asset_name=folder.split('/')[-1])
        try:
            init_x_pos = int(assembler._config.size / 3 * 2)
            for i, stem in enumerate(_names):
                path = _assets / Path(stem + '.png')
                if not path.is_file():
                    logger.exception("FATAL: we could not load image"
                                     f" : {path}")
                    raise SystemExit(1)
                with Image.open(path) as imgf:
                    org_w, org_h = imgf.size
                metadata: ImgMetadata = ImgMetadata()
                img = PyMLXPNGEmulator(
                            org_w,
                            org_h
                        )
                img.pygput_from_png(
                            str(path)
                        )
                if (assembler is not None or
                        assembler.drawer is not None):
                    metadata.resize_w_prop = int(assembler.drawer
                                                 .interior_cell_size[0] * .4)
                    metadata.resize_h_prop = int(assembler.drawer
                                                 .interior_cell_size[0] * .4)
                    rsize_w = metadata.resize_w_prop
                    rsize_h = metadata.resize_h_prop
                    if (rsize_w > assembler._config.size
                            or rsize_h > assembler._config.size):
                        raise
                    metadata.x_pos_prop = init_x_pos +\
                        (metadata.resize_w_prop +
                         int(metadata.resize_w_prop / 2)) * i
                    metadata.y_pos_prop = (
                        assembler
                            ._config.size + int(assembler._config.size /
                                                assembler
                                                ._config.hub_panels_prop) + 5)
                img.pygll_resize(
                            rsize_w,
                            rsize_h
                        )
                source = Source(
                    path=path,
                    img=img,
                    metadata=metadata,
                    type='png'
                )
                imgassets.sources.update(
                    {
                        str(stem + '_' + str(i)): source
                    }
                )
            imgblack = PyMLXPNGEmulator(
                        int(assembler.drawer.interior_cell_size[0] * .4),
                        int(assembler.drawer.interior_cell_size[0] * .4)
                    )
            bmetadata: ImgMetadata = ImgMetadata()
            bmetadata.bg_color = 0xFF000000
            for y in range(int(assembler.drawer.interior_cell_size[0] * .4)):
                for x in range(
                        int(assembler.drawer.interior_cell_size[0] * .4)):
                    if bmetadata.bg_color is not None:
                        imgblack.pygput_pixel(
                            x,
                            y,
                            bmetadata.bg_color
                        )
            blacksource = Source(
                img=imgblack,
                metadata=bmetadata,
                type='computed'
            )
            imgassets.sources.update(
                {
                    "blacking": blacksource
                }
            )
            return imgassets
        except Exception as err:
            logger.exception(f"FATAL: we could not load images : {err}")
            raise SystemExit(1)


class BoardLoader(ImageLoader):
    """Loader strategy for the game board."""
    def load(
            self,
            folder: str,
            assembler: 'RendererAssembler',
            configurator: ConfiguratorT | None = None
    ) -> ImgsAsset:
        """
        Load game board assets.

        Args:
            folder: The folder name where assets are located.
            assembler: The renderer assembler instance.
            configurator: An optional configuration type.

        Returns:
            The loaded board ImgsAsset.

        Raises:
            SystemExit: If parameters are invalid.
        """
        # assert configurator is not None
        if (assembler is None or
                assembler.drawer is None or
                assembler._config is None or
                assembler._config.nb_cells is None and
                assembler._config.size is None or
                assembler._config.hub_panels_prop is None):
            logger.error(f"Parameters of {folder} loader should have a value")
            raise SystemExit(1)
        if assembler._config.size is not None:
            metadata: ImgMetadata = ImgMetadata(
                    x_pos_prop=int(assembler.drawer.margin / 2),
                    y_pos_prop=(int(assembler.drawer.margin / 2)
                                + int(assembler._config.size /
                                      assembler._config.hub_panels_prop)),
                    bg_color=assembler._config.bg_color
                )
            source = Source(
                img=PyGMLXImageEmulator(
                        assembler.drawer.corrected_size[0],
                        assembler.drawer.corrected_size[0]
                    ),
                metadata=metadata,
                type='computed'
            )
            for y in range(assembler.drawer.corrected_size[0]):
                for x in range(assembler.drawer.corrected_size[0]):
                    if metadata.bg_color is not None:
                        source.img.pygput_pixel(
                            x,
                            y,
                            metadata.bg_color
                        )
        return ImgsAsset(
            asset_name=folder,
            sources={
                folder: source
            }
        )


class MenuLoader(ImageLoader):
    """Loader strategy for menu assets."""
    def load(
            self,
            folder: str,
            assembler: 'RendererAssembler',
            configurator: ConfiguratorT | None = None
    ) -> ImgsAsset:
        """
        Load menu assets.

        Args:
            folder: The folder name where assets are located.
            assembler: The renderer assembler instance.
            configurator: An optional configuration type.

        Returns:
            The loaded menu ImgsAsset.

        Raises:
            SystemExit: If configurator is missing or image loading fails.
        """
        assert configurator is not None
        if (assembler is None or
                assembler._config is None or
                assembler._config.nb_cells is None and
                assembler._config.size is None or
                assembler._config.hub_panels_prop is None):
            logger.error(f"Parameters of {folder} loader should have a value")
            raise SystemExit(1)
        _assets = assembler.cwd.parent / 'assets' / folder
        try:
            _names = getattr(configurator, '_member_names_')[:]
            if folder == 'register':
                _names.remove('INPUT')
        except Exception as err:
            logger.exception("FATAL: a specific configurator type is required"
                             f" : {err}")
            raise SystemExit(1)
        imgassets: ImgsAsset = ImgsAsset(asset_name=folder.split('/')[-1])
        # max_w: float = assembler._config.size * .7
        # max_wpb: int = int(max_w / len(_names))
        max_h: int = int(assembler._config.size / (10 + len(_names)))
        try:
            for i, stem in enumerate(_names):
                path = _assets / Path(stem + '.png')
                if not path.is_file():
                    logger.exception("FATAL: we could not load image"
                                     f" : {path}")
                    raise SystemExit(1)
                with Image.open(path) as imgf:
                    org_w, org_h = imgf.size
                metadata: ImgMetadata = ImgMetadata()
                img = PyMLXPNGEmulator(
                            org_w,
                            org_h
                        )
                img.pygput_from_png(
                            str(path)
                        )
                rsize_h = int(sum([max_h, org_h]) / 2)
                wh_ratio: float = org_w / org_h
                rsize_w: int = int(wh_ratio * max_h)
                if assembler._config.size is not None:
                    metadata.x_pos_prop = (
                        int(assembler._config.size / 2) - int(rsize_w / 2))
                    metadata.y_pos_prop = (int(assembler._config.size /
                                               assembler
                                               ._config.hub_panels_prop))
                    num_slots = 2 * len(_names) + 3
                    metadata.y_pos_prop += (int((i + 1) * 2 * assembler
                                                ._config.size / num_slots))
                img.pygll_resize(
                            rsize_w,
                            rsize_h
                        )
                source = Source(
                    event_name=stem,
                    path=path,
                    img=img,
                    metadata=metadata,
                    type='png'
                )
                imgassets.sources.update(
                    {
                        stem: source
                    }
                )
            return imgassets
        except Exception as err:
            logger.exception(f"FATAL: we could not load images : {err}")
            raise SystemExit(1)


class GameOverLoader(ImageLoader):
    """Loader strategy for game over assets."""
    def load(
            self,
            folder: str,
            assembler: 'RendererAssembler',
            configurator: ConfiguratorT | None = None
    ) -> ImgsAsset:
        """
        Load game over assets.

        Args:
            folder: The folder name where assets are located.
            assembler: The renderer assembler instance.
            configurator: An optional configuration type.

        Returns:
            The loaded game over ImgsAsset.

        Raises:
            SystemExit: If configurator is missing or image loading fails.
        """
        assert configurator is not None
        if (assembler is None or
                assembler._config is None or
                assembler._config.size is None or
                assembler._config.hub_panels_prop is None):
            logger.error(f"Parameters of {folder} loader should have a value")
            raise SystemExit(1)
        _assets = assembler.cwd.parent / 'assets' / folder
        try:
            _names = getattr(configurator, '_member_names_')[:]
        except Exception as err:
            logger.exception("FATAL: a specific configurator type is required"
                             f" : {err}")
            raise SystemExit(1)
        imgassets: ImgsAsset = ImgsAsset(asset_name=folder.split('/')[-1])
        if (assembler._config.size is not None
                and assembler._config.hub_panels_prop is not None):
            max_w: float = assembler._config.size * .7
            total_h = assembler._config.size + int(
                2 * assembler._config.size / assembler._config.hub_panels_prop)
        try:
            for i, stem in enumerate(_names):
                path = _assets / Path(stem + '.png')
                if not path.is_file():
                    logger.exception("FATAL: we could not load image"
                                     f" : {path}")
                    raise SystemExit(1)
                with Image.open(path) as imgf:
                    org_w, org_h = imgf.size
                metadata: ImgMetadata = ImgMetadata()
                img = PyMLXPNGEmulator(
                            org_w,
                            org_h
                        )
                img.pygput_from_png(
                            str(path)
                        )
                rsize_w = int(max_w)
                wh_ratio: float = org_w / org_h
                rsize_h: int = int(wh_ratio * max_w * .7)
                if assembler._config.size is not None:
                    metadata.resize_w_prop = rsize_w
                    metadata.resize_h_prop = rsize_h
                    metadata.x_pos_prop = int(
                        assembler._config.size / 2 - rsize_w / 2)
                    metadata.y_pos_prop = int(
                        total_h / 2 - rsize_h / 2)
                img.pygll_resize(
                            rsize_w,
                            rsize_h
                        )
                source = Source(
                    event_name=stem,
                    path=path,
                    img=img,
                    metadata=metadata,
                    type='png'
                )
                imgassets.sources.update(
                    {
                        stem: source
                    }
                )
            return imgassets
        except Exception as err:
            logger.exception(f"FATAL: we could not load images : {err}")
            raise SystemExit(1)


class ReturnLoader(ImageLoader):
    """Loader strategy for return/back button assets."""
    def load(
            self,
            folder: str,
            assembler: 'RendererAssembler',
            configurator: ConfiguratorT | None = None
    ) -> ImgsAsset:
        """
        Load return assets.

        Args:
            folder: The folder name where assets are located.
            assembler: The renderer assembler instance.
            configurator: An optional configuration type.

        Returns:
            The loaded return ImgsAsset.

        Raises:
            SystemExit: If configurator is missing or image loading fails.
        """
        assert configurator is not None
        if (assembler is None or
                assembler._config is None or
                assembler._config.size is None):
            logger.error(f"Parameters of {folder} loader should have a value")
            raise SystemExit(1)
        _assets = assembler.cwd.parent / 'assets' / folder
        try:
            _names = getattr(configurator, '_member_names_')[:]
        except Exception as err:
            logger.exception("FATAL: a specific configurator type is required"
                             f" : {err}")
            raise SystemExit(1)
        imgassets: ImgsAsset = ImgsAsset(asset_name=folder.split('/')[-1])
        if (assembler._config.size is not None
                and assembler._config.hub_panels_prop is not None):
            max_w: float = assembler._config.size / 5
            total_h = assembler._config.size + int(
                2 * assembler._config.size / assembler._config.hub_panels_prop)
        try:
            for i, stem in enumerate(_names):
                path = _assets / Path(stem + '.png')
                if not path.is_file():
                    logger.exception("FATAL: we could not load image"
                                     f" : {path}")
                    raise SystemExit(1)
                with Image.open(path) as imgf:
                    org_w, org_h = imgf.size
                metadata: ImgMetadata = ImgMetadata()
                img = PyMLXPNGEmulator(
                            org_w,
                            org_h
                        )
                img.pygput_from_png(
                            str(path)
                        )
                rsize_w = int(max_w)
                hw_ratio: float = org_h / org_w
                rsize_h: int = int(hw_ratio * max_w)
                if assembler._config.size is not None:
                    metadata.resize_w_prop = rsize_w
                    metadata.resize_h_prop = rsize_h
                    metadata.x_pos_prop = int(
                        assembler._config.size / 10 * 7)
                    metadata.y_pos_prop = int(
                        total_h / 10 * 7)
                img.pygll_resize(
                            rsize_w,
                            rsize_h
                        )
                source = Source(
                    event_name=stem,
                    path=path,
                    img=img,
                    metadata=metadata,
                    type='png'
                )
                imgassets.sources.update(
                    {
                        stem: source
                    }
                )
            return imgassets
        except Exception as err:
            logger.exception(f"FATAL: we could not load images : {err}")
            raise SystemExit(1)


class GhostsLoader(ImageLoader):
    """Loader strategy for ghost characters."""
    def load(
            self,
            folder: str,
            assembler: 'RendererAssembler',
            configurator: ConfiguratorT | None = None
    ) -> ImgsAsset:
        """
        Load ghost character assets.

        Args:
            folder: The folder name where assets are located.
            assembler: The renderer assembler instance.
            configurator: An optional configuration type.

        Returns:
            The loaded ghost ImgsAsset.

        Raises:
            SystemExit: If parameters are invalid or image loading fails.
        """
        if (assembler is None or
                assembler.drawer is None):
            logger.error(f"Parameters of {folder} loader should have a value")
            raise SystemExit(1)
        _assets = assembler.cwd.parent / 'assets' / folder
        try:
            _names = getattr(configurator, '_member_names_')[:]
            if configurator is GhostName:
                _names = _names + ['DEAD', 'POWERUP']
            else:
                raise
        except Exception as err:
            logger.exception("FATAL: a specific configurator type is required"
                             f" : {err}")
            raise SystemExit(1)
        imgassets: ImgsAsset = ImgsAsset(asset_name=folder.split('/')[-1])
        try:
            for stem in _names:
                path = _assets / Path(stem + '.png')
                if not path.is_file():
                    logger.exception("FATAL: we could not load image"
                                     f" : {path}")
                    raise SystemExit(1)
                with Image.open(path) as imgf:
                    org_w, org_h = imgf.size
                img = PyMLXPNGEmulator(
                            org_w,
                            org_h
                        )
                img.pygput_from_png(
                            str(path)
                        )
                metadata: ImgMetadata = ImgMetadata()
                metadata.resize_w_prop = int(assembler.drawer
                                             .interior_cell_size[0] * .8)
                metadata.resize_h_prop = int(assembler.drawer
                                             .interior_cell_size[0] * .8)
                rsize_w = metadata.resize_w_prop
                rsize_h = metadata.resize_h_prop
                if (rsize_w > assembler._config.size
                        or rsize_h > assembler._config.size):
                    raise
                img.pygll_resize(
                            rsize_w,
                            rsize_h
                        )
                source = Source(
                    path=path,
                    img=img,
                    metadata=metadata,
                    type='png'
                )
                imgassets.sources.update(
                    {
                        stem: source
                    }
                )
            return imgassets
        except Exception as err:
            logger.exception(f"FATAL: we could not load images : {err}")
            raise SystemExit(1)


class PacManLoader(ImageLoader):
    """Loader strategy for Pac-Man character."""
    def load(
            self,
            folder: str,
            assembler: 'RendererAssembler',
            configurator: ConfiguratorT | None = None
    ) -> ImgsAsset:
        """
        Load Pac-Man assets.

        Args:
            folder: The folder name where assets are located.
            assembler: The renderer assembler instance.
            configurator: An optional configuration type.

        Returns:
            The loaded Pac-Man ImgsAsset.

        Raises:
            SystemExit: If parameters are invalid or image loading fails.
        """
        assert configurator is not None
        if (assembler is None or
                assembler.drawer is None):
            logger.error(f"Parameters of {folder} loader should have a value")
            raise SystemExit(1)
        _assets = assembler.cwd.parent / 'assets' / folder
        # folder, vars(configurator))
        try:
            _names = getattr(configurator, '_member_names_')[:]
            _names.remove('PAUSE')
            _names.remove('LEVEL_SKIP')
            _temp_sources: list[Source] = []
            _files = [f'{n}-{str(v)}' for v in range(1, 4, 1) for n in _names]
        except Exception as err:
            logger.exception("FATAL: a specific configurator type is required"
                             f" : {err}")
            raise SystemExit(1)
        imgassets: ImgsAsset = ImgsAsset(asset_name=folder.split('/')[-1])
        try:
            for stem in _names:
                for f in _files:
                    if stem in f:
                        path = _assets / stem / Path(f + '.png')
                    else:
                        continue
                    if not path.is_file():
                        logger.exception("FATAL: we could not load image"
                                         f" : {path}")
                        raise SystemExit(1)
                    with Image.open(path) as imgf:
                        org_w, org_h = imgf.size
                    img = PyMLXPNGEmulator(
                                org_w,
                                org_h
                            )
                    img.pygput_from_png(
                                str(path)
                            )
                    metadata: ImgMetadata = ImgMetadata()
                    metadata.resize_w_prop = int(assembler.drawer
                                                 .interior_cell_size[0] * .8)
                    metadata.resize_h_prop = int(assembler.drawer
                                                 .interior_cell_size[0] * .8)
                    rsize_w = metadata.resize_w_prop
                    rsize_h = metadata.resize_h_prop
                    if (rsize_w > assembler._config.size
                            or rsize_h > assembler._config.size):
                        raise
                    img.pygll_resize(
                                rsize_w,
                                rsize_h
                            )
                    source = Source(
                        event_name=f,
                        path=path,
                        img=img,
                        metadata=metadata,
                        type='deque_png'
                    )
                    _temp_sources.append(source)
            for e in _names:
                q = []
                for s in _temp_sources:
                    if e in s.event_name:
                        q.append(s)
                q = sorted(
                    q,
                    key=lambda iats: int(iats.event_name.split('-')[-1])
                )
                imgassets.sources[e] = deque(q)
            return imgassets
        except Exception as err:
            logger.exception(f"FATAL: we could not load images : {err}")
            raise SystemExit(1)
