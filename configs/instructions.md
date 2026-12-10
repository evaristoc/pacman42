# Pocket PacMan

## Introduction

Our "pocket pac-man" ("Pacman42") is a Pac-Man-style maze game developed as part of the 42 curriculum. The project recreates the core gameplay of the classic arcade game, challenging players to navigate through mazes, collect items and avoid enemies.

## Use

At this point you have downloaded and unzipped the project folder. Now you can access the `PacMan` executable on `dist/PacMan` and start the game by clicking on that file. The game should start on your screen.

To play this game you could use the following keys:

| Key | Action |
| :--- | :--- |
| → (Right arrow) | Move right |
| ← (Left arrow) | Move left |
| ↑ (Up arrow) | Move up |
| ↓ (Down arrow) | Move down |
| `Space` | Pause game |
| `C` | Cheat the level |

## Configuration

In this dist you can find a configuration file at

```
dist/PacMan/_internal/configs/configs.json
```

You can configure the following game attributes:

| Parameter | Description |
| :--- | :--- |
| **`size`** | The size of the game board in pixels; represents a square, so only one value is given. |
| **`hub_panels_prop`** | The proportional height of the hub panels; the resulting size would be calculated as the *inverse* of the size. |
| **`cheat`** | A boolean (`True`/`False`) value to toggle the cheat state (`True` if on). |
| **`bg_color`** | Background color, given as a string representing an hexadecimal number. |
| **`walls_color`** | Color of the walls, given as a string representing an hexadecimal number. |
| **`pellet_color`** | Color of the pellets, given as a string representing an hexadecimal number. |
