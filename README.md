_This project has been created as part of the 42 curriculum by <login1>[, <login2>[, <login3>[...]]]_

## Description

### Introduction

Pacman42 is a Pac-Man-style maze game developed as part of the 42 curriculum. The project recreates the core gameplay of the classic arcade game, challenging players to navigate through mazes, collect items and avoid enemies.

The project focuses on developing a playable game while applying software development principles, problem-solving skills and collaborative teamwork.

This repository contains the game implementation and the supporting resources developed by the team throughout the project.

### Game Overview

Pacman42 is a maze-based arcade game inspired by the classic Pac-Man. The player controls Pac-Man through a maze, collecting dots while avoiding enemies (ghosts) that move throughout the maze.

The objective is to collect all the required dots without being caught by the ghosts. The player must navigate the maze carefully, using its corridors to avoid enemies. The game ends when the player completes the objective or loses all available lives.

This project implements the requested features according to the requirements that read on the subject, such as:

* Procedurally generated mazes – Mazes are generated rather than relying exclusively on a fixed Pac-Man layout.

* Configurable gameplay – Certain game settings can be adjusted.

* Cheat mode – The project includes a cheat-related feature, also configurable

* MLX-like functionalities

More specific to this project is the implementation of a MLX-Emulator rather than the MLX library itself on the rendering side.

We took the opportunity to also emphasize non-functional activities such as architecture, development life cycle and collaborative work.

---

## Instructions

### Requirements

* Python 3.11 or newer
* `uv`
* A graphical desktop environment
* This project is thought for linux os but it has been partially developed on win os

The project dependencies are declared in `pyproject.toml`.

### Installation

Clone the repository and install the game:

```
make install
```

### Running the Game

Run the application from the repository root:

```
make run
```

The entry point loads `configs/configs.json` by default.

### Controls????

The project uses keyboard events for navigation and gameplay:

* **Arrow keys:** Move Pac-Man or navigate menus
* **Space:** Pause the game where implemented
* **Close window:** Exit the application

Exact controls may vary between menus and states.

### Tests

Run the test suite with pytest:

```
make test
```

Tests are located in the `tests/` directory.

### Linters and Type Checking

Run the flake8 linter and the mypy type checker:

```
make lint
```

The repository is configured with strict function annotations in the mypy settings and a 127-character Flake8 line-length limit.

---

## Configuration

Our Pacman42 uses a simple configuration file to define a small set of game settings. We deliberately kept configuration options limited to preserve the intended gameplay experience and avoid unnecessary complexity. Default values are provided, allowing the game to run without requiring user adjustments.

In this project users have limited access to the configuration file where parameters are of the size of the board (it assumes a square board), and background, walls and gums colors. The file was a JSON one with a simple, high level key / value structure.

---

## Highscore

The higshcores for this game are stored in an SQLite-database that persists in between gameruns. Everytime a game comes to an end, the user is prompted to register the score with a username. When the given username is already in the database, and the score is higher than the score in the database, the score for that name is updated.

We have used a database for persistent storage of the highscore, because we wanted to practice with databases, and because it allows for a smooth way of implementing persistent storage.

---

## Maze Generation

For maze generation we relied on the Mazegenerator package that was provided in the project page.

A seeded generator provides a reproducible maze. For each level a fixed seed is passed to the generator, making each level have the same maze for each run of the program.Generated mazes are converted into the project's tile model, then used by the game logic and rendering.

---

## Implementation

• an Implementation section with a technical summary of your implementation.

---

## Software Architecture

• A General Software Architecture section, with high-level overview of the software architecture (modules, classes, and their relationships).'

---

## Project Management

• A Project Management section, with a brief overview of how you managed the
project and a link to the dedicated project management directory.

---

## Resources

Many resources were used for this project, ranging from blog-posts, youtube tutorials, other git repositories, and slack-posts. Crucial to this project were the following:

### Links

[1] <https://refactoring.guru/design-patterns>
[2] <https://dev.to/jps27cse/github-branching-name-best-practices-49ei>
[3] <https://dev.to/jps27cse/github-branching-name-best-practices-49ei>
[4] <https://deepnote.com/blog/ultimate-guide-to-pygame-library-in-python>
[5] <https://www.youtube.com/watch?v=9H27CimgPsQ>
[6] <https://pacman.live/>

### AI Usage

AI tools may be used to support development and documentation, but implementation decisions and final code remain the responsibility of the contributors.

During this project, AI assistance was used or may be used for:

* Reviewing repository structure and implementation summaries
* Exploring test and edge-case ideas
* Drafting documentation and README structure
* Summarizing issues and project-management workflows
* Reviewing configuration and dependency behavior
* Suggesting improvements to type annotations, formatting, and error handling
* Generating alternatives for explanations and technical sections

AI-generated suggestions are reviewed by the team before implementation. AI was not treated as a substitute for testing, validation, architecture decisions, or final repository changes.
