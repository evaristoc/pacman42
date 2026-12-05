_This project has been created as part of the 42 curriculum by @ecarabal, @kfletter_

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

### Cleaning

Cleaning will remove python caches as well as `dist` and `build` folders when present. To clean, use:

```
make clean
```

### Re-install

This command with clean and install the game:

```
make re
```

### Packaging

The project can be packaged by running the following command:

```
make package
```

### Other commands

To debug with python debugger:

```
make debug
```

To run the test suite with pytest:

```
make test
```

Tests are located in the `tests/` directory.

Run the flake8 linter and the mypy type checker:

```
make lint
```

The repository is configured with strict function annotations in the mypy settings and a 127-character Flake8 line-length limit.

---

## Configuration

Our Pacman42 uses a simple JSON configuration file to define a small set of game settings. We deliberately kept configuration options limited to preserve the intended gameplay experience and avoid unnecessary complexity. Default values are provided, allowing the game to run without requiring user adjustments.

The user can configure the size of the board (it assumes a square board), and background, walls and gums colors

---

## Highscore

The game's high scores are stored in an SQLite database, which persists across multiple game sessions. Whenever a game session ends, the user is prompted to submit their score under a username. If the provided username already exists in the database, the existing score is updated only if the newly submitted score is higher.

SQLite was chosen for persistent high score storage for two reasons: it provided an opportunity to gain practical experience with database systems, and it offered a straightforward and reliable solution for implementing data persistence.

---

## Maze Generation

For maze generation we relied on the Mazegenerator package that was provided in the project page.

A seeded generator provides a reproducible maze. For each level a fixed seed is passed to the generator, making each level have the same maze for each run of the program. Generated mazes are converted into the project's tile model, then used by the game logic and rendering.

---

## Implementation

One aspect that characterizes our implementation is the enforcement of contract-driven validation to control for assets, data structures and communication between modules. We strived for find patterns that could be normalized so extending the project would consist on implementing a set of steps that were always similar or even equal.

The result was a project that is easy to extend and debug.

Below the reader can find a simplified flowchart of the project indicating the main steps and their sequences.

```mermaid

flowchart TD
  start@{ shape: circ, label: "start" } e1@ --> Application
  Application["pac-man.py"] e2@--> Controller
  Store["Store"] -.->|instantiated by|Assembler
  GameLogicMng -.-> |instantiated by|Assembler
  RendererLogic["RendererLogic"] -.->|instantiated by|Assembler
  AssetsUpload["AssetLoading"] -.->|instantiated by|Assembler
  Contracts["Contracts"] -.->|used by|Assembler
  Assembler["Assembler"] e3@-->|called by| Controller
  subgraph Initialization
  Controller
  Application
  end
  subgraph Controller
   GameLogicInst
   RendererInst
   StoreInst
   Assets_and_Handlers
  end
  Controller e4@---> GameLoop
  subgraph GameLoop
   Actions
  end
  subgraph GameLogicMng
     States
  end
 GameLogicMng e6@--> |gamestates|GameLoop --> GameLoop e5@--> |events|GameLogicMng 
 GameLoop e8@--> stop@{ shape: sm-circ, label: "stop" }
 GameLogicMng e7@--> |store data|Store

e1@{ step: 1 }
e2@{ step: 2 }
e3@{ step: 3 }
e4@{ step: 4 }
e5@{ step: 5 }
e6@{ step: 6 }
e7@{ step: 7 }
e8@{ step: 8 }
style start fill:#bbf
style Initialization fill: #d132
```

---

## Software Architecture

We emphasized on the architectural features and architecture was part of our earlier discussions.

### Modular Monolith

Regarding the folder organization, we decided to implement a **modular monolith architecture** (ie. a single deployment with a code base organized into distinct, loose coupled modules with strict bounderies). This archicture is enhanced from concepts that were borrowed from hexagonal architecture (for example, "contracts").

#### Main Modules

##### app (`PacManApp`)

Owns application initialization and the top-level game lifecycle.

##### game_logic

Contains the state machines, in-game session, timer, board, maze, characters, ghosts, collision logic, and event contracts.

##### renderer

Runs the Pygame loop and converts snapshots into visual output. It also dispatches Pygame events into state and game logic.

##### database

Provides storage and retrieval operations for player and highscore data.

##### assets

Contains visual resources associated with states, menus, characters, pellets, and UI elements.

##### validation_contracts

Defines expected data structures and validates configuration, assets, and other runtime resources.

### Event-Driven

The solution of the communication between the two most important modules, `game_logic`
and `renderer`, was solved by implementing an event-driven architecture that involved the use of State pattern.

Every state was defined and maintained by `game_logic`. The `renderer` has a registry of those states and had a set of functionalities and assets for that state.

State transitions occurred when `renderer` detected an event and communicated it to `game_logic`, or when independent triggers, such as timers, required a transition to a new state.

---

## Project Management

• A Project Management section, with a brief overview of how you managed the
project and a link to the dedicated project management directory.

---

## Resources

Many resources were used for this project, ranging from blog-posts, youtube tutorials, other git repositories, and slack-posts. Crucial to this project were the following:

### Links

* [1] <https://refactoring.guru/design-patterns>
* [2] <https://dev.to/jps27cse/github-branching-name-best-practices-49ei>
* [3] <https://dev.to/jps27cse/github-branching-name-best-practices-49ei>
* [4] <https://deepnote.com/blog/ultimate-guide-to-pygame-library-in-python>
* [5] <https://www.youtube.com/watch?v=9H27CimgPsQ>
* [6] <https://pacman.live/>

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

An specific implementation of a simple agent using local small LLMs ([Ollama](https://ollama.com/), [LM Studio's Bionic](https://lmstudio.ai/)) and [Pi harness](https://pi.dev/) for the correction of docstrings was also explored. See the `pi_demo` folder of this project to get some details.

AI-generated suggestions are reviewed by the team before implementation. AI was not treated as a substitute for testing, validation, architecture decisions, or final repository changes.
