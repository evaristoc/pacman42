_This project has been created as part of the 42 curriculum by @ecarabal, @kfletter_

## Description

### Introduction

Pacman42 is a Pac-Man-style maze game developed as part of the 42 curriculum. The project recreates the core gameplay of the classic arcade game, challenging players to navigate through mazes, collect items and avoid enemies.

The project focuses on developing a playable game while applying software development principles, problem-solving skills and collaborative teamwork.

This project implements the requested features according to the requirements in the project's subject, such as:

* Procedurally generated mazes – Mazes are generated rather than relying exclusively on a fixed Pac-Man layout.

* Configurable gameplay – Certain game settings can be adjusted.

* Cheat mode – The project includes a cheating feature, which can be set in the configuration file.

* MLX-like functionalities

In this project we have implemented a **`Pygame`-based `MLX`-Emulator**, rather than the `MLX` library itself for building the GUI.

Furthermore, we used this project as an opportunity to familiarize ourselves with an Agile-inspired workflow.

### Game Overview

Pacman42 is a maze-based arcade game inspired by the classic Pac-Man. The player controls Pac-Man through a maze, collecting dots while avoiding enemies (ghosts) that move throughout the maze.

The objective is to collect all the required dots without being caught by the ghosts. The player must navigate the maze carefully, using its corridors to avoid enemies. The game ends when the player completes the objective or loses all available lives.

---

## Instructions

### Requirements

* Python 3.11 or newer
* `uv`
* This project was developed for a linux environment, but it has been partially developed on win os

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

Run the flake8 linter and the mypy type checker:

```
make lint
```

The repository is configured with strict function annotations in the mypy settings and a 127-character Flake8 line-length limit.

---

## Configuration

Our Pacman42 uses a simple JSON file for the configuration of user controlled settings. We deliberately kept configuration options limited to preserve the intended gameplay experience and avoid unnecessary complexity. Default values are provided, allowing the game to run without requiring user adjustments.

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

One aspect that characterizes our implementation is the enforcement of contract-driven validation to control for assets, data structures and communication between modules. We strived to develop patterns that make working on the codebase predictable and straighforward. In our experience, this way of working has made the project easy to extend and debug.

Below the reader can find a simplified flowchart of the project indicating the main steps and their sequences.

```mermaid

flowchart TD
  start@{ shape: circ, label: "start" } --> Application
  Application["pac-man.py"] --> Assembler["Assembler"]
  Assembler["Assembler"]--> Store["Store"]
  Assembler["Assembler"]--> GameLogicMng
  Assembler["Assembler"]--> Controller 
  subgraph Initialization
  Controller
  Application
  Assembler
  end
  subgraph Controller
   GameLogicInit
   RendererInit
   StoreInit
   Assets_and_Handlers
  end
  subgraph GameLogic
   GameLogicMng
   Store
  end
  Controller ---> GameLoop
  subgraph GameLoop
   Actions
  end
  subgraph GameLogicMng
     States
  end
 GameLogicMng e3@ --> Contracts  e4@ --> |gamestates|GameLoop --> GameLoop e1@ -->  Contracts e2@ --> |events|GameLogicMng 
 GameLoop --> stop@{ shape: sm-circ, label: "stop" }
 GameLogicMng --> |store data|Store

e1@{ step: 1 }
e2@{ step: 2 }
e3@{ step: 3 }
e4@{ step: 4 }

style start fill:#bbf
style Initialization fill: #d132
```

---

For the rendering we worked on an **`mlx` emulator based on `pygame`**.

We selected that stack over other libraries after comparing options based on attributes such as robustness, simplicity, flexibility, error handling and stability. For example, other graphic libraries closer to `MLX` showed problems with mem leaking, so they were discharged.

The logic of the rendering was established based on a [comparison one-to-one](https://github.com/evaristoc/pacman42/issues/60) between `pygame` and `mlx` functionalities, and how `pygame` could be used to imitate `mlx` workflows by not using `pygame` high level utilities.

## Project Management

This section provides a chronological overview of the development process.

### Weeks 0 and 1: Project Planning and Architectural Concepts

We evaluated the core dimensions that form the foundation of software development project planning (_NOTE_: part of our discussions were documented on Slack, as well as on the repository of the project under :

<svg xmlns="http://w3.org" viewBox="0 0 900 720" width="900" height="720">
<rect width="900" height="720" fill="#0f172a" rx="16" />
<text x="450" y="48" font-family="sans-serif" font-size="24" font-weight="bold" fill="#f8fafc" text-anchor="middle">Software Project Management Pillars</text>
<text x="450" y="72" font-family="sans-serif" font-size="14" fill="#94a3b8" text-anchor="middle">How domain understanding, system structure, and execution align</text>
<polygon points="450,185 210,565 690,565" fill="#1e293b" fill-opacity="0.25" stroke="#334155" stroke-width="4" stroke-linejoin="round" />
<line x1="450" y1="185" x2="450" y2="435" stroke="#475569" stroke-width="2" stroke-dasharray="6,6" />
<line x1="210" y1="565" x2="450" y2="435" stroke="#475569" stroke-width="2" stroke-dasharray="6,6" />
<line x1="690" y1="565" x2="450" y2="435" stroke="#475569" stroke-width="2" stroke-dasharray="6,6" />
<g transform="translate(450, 565)">
<rect x="-105" y="-22" width="210" height="44" rx="8" fill="#1e293b" stroke="#334155" stroke-width="1.5" />
<text x="0" y="-3" font-family="sans-serif" font-size="12" font-weight="bold" fill="#e2e8f0" text-anchor="middle">Models define scope &amp; features</text>
<text x="0" y="13" font-family="sans-serif" font-size="12" fill="#94a3b8" text-anchor="middle">("What" becomes "Tasks")</text>
</g>
<g transform="translate(635, 355)">
<rect x="-105" y="-22" width="210" height="44" rx="8" fill="#1e293b" stroke="#334155" stroke-width="1.5" />
<text x="0" y="-3" font-family="sans-serif" font-size="12" font-weight="bold" fill="#e2e8f0" text-anchor="middle">Domain shapes boundaries</text>
<text x="0" y="13" font-family="sans-serif" font-size="12" fill="#94a3b8" text-anchor="middle">("What" informs "How")</text>
</g>
<g transform="translate(265, 355)">
<rect x="-125" y="-22" width="250" height="44" rx="8" fill="#1e293b" stroke="#334155" stroke-width="1.5" />
<text x="0" y="-3" font-family="sans-serif" font-size="12" font-weight="bold" fill="#e2e8f0" text-anchor="middle">Modules isolate dependencies</text>
<text x="0" y="13" font-family="sans-serif" font-size="12" fill="#94a3b8" text-anchor="middle">(Enables parallel work)</text>
</g>
<g transform="translate(450, 185)">
<rect x="-140" y="-55" width="280" height="110" rx="14" fill="#1e3a8a" stroke="#3b82f6" stroke-width="2.5" />
<text x="0" y="-20" font-family="sans-serif" font-size="18" font-weight="bold" fill="#f8fafc" text-anchor="middle">1. Architectural Organization</text>
<text x="0" y="4" font-family="sans-serif" font-size="13" font-weight="bold" fill="#93c5fd" text-anchor="middle">THE "HOW" (Solution Space)</text>
<text x="0" y="26" font-family="sans-serif" font-size="13" fill="#cbd5e1" text-anchor="middle">Services, modules, layers &amp; interfaces</text>
</g>
<g transform="translate(210, 565)">
<rect x="-140" y="-55" width="280" height="110" rx="14" fill="#064e3b" stroke="#10b981" stroke-width="2.5" />
<text x="0" y="-20" font-family="sans-serif" font-size="18" font-weight="bold" fill="#f8fafc" text-anchor="middle">2. Work Decomposition</text>
<text x="0" y="4" font-family="sans-serif" font-size="13" font-weight="bold" fill="#6ee7b7" text-anchor="middle">THE "WHEN &amp; WHO" (Execution)</text>
<text x="0" y="26" font-family="sans-serif" font-size="13" fill="#cbd5e1" text-anchor="middle">Epics, user stories, tasks &amp; milestones</text>
</g>
<g transform="translate(690, 565)">
<rect x="-140" y="-55" width="280" height="110" rx="14" fill="#4c1d95" stroke="#8b5cf6" stroke-width="2.5" />
<text x="0" y="-20" font-family="sans-serif" font-size="18" font-weight="bold" fill="#f8fafc" text-anchor="middle">3. Software Modeling</text>
<text x="0" y="4" font-family="sans-serif" font-size="13" font-weight="bold" fill="#c4b5fd" text-anchor="middle">THE "WHAT" (Problem Space)</text>
<text x="0" y="26" font-family="sans-serif" font-size="13" fill="#cbd5e1" text-anchor="middle">Domain entities, rules &amp; workflows</text>
</g>
<g transform="translate(450, 435)">
<circle cx="0" cy="0" r="68" fill="#78350f" stroke="#f59e0b" stroke-width="2.5" />
<text x="0" y="-16" font-family="sans-serif" font-size="15" font-weight="bold" fill="#ffffff" text-anchor="middle">4. Team &amp;</text>
<text x="0" y="2" font-family="sans-serif" font-size="15" font-weight="bold" fill="#ffffff" text-anchor="middle">Delivery Flow</text>
<text x="0" y="22" font-family="sans-serif" font-size="11" fill="#fef08a" text-anchor="middle">(Conway's Law &amp;</text>
<text x="0" y="35" font-family="sans-serif" font-size="11" fill="#fef08a" text-anchor="middle">Feedback Loops)</text>
</g>
</svg>

#### 1. Architecture

We emphasized on the architectural features and architecture was part of our earlier discussions. We had a mix of ideas coming from different architectural patterns, but the most visible ones are modular monolith and event-driven archicteture. Details on how that was implemented could be found at the _Software Architecture_.

#### 2. Work Decomposition

* We have structured the management of the project by borrowing from **[Agile](https://agilescrumgroup.nl/wat-is-agile/)**. Mostly, we focused on embracing the Agile values as the base of our work, rather than being strict in the usage of specific terminology and concepts. Terms and artifacts that would not work for us were discharged or modified to suit our needs as a team.
* We implemented elements of **Scrum** for time-boxing, in particular the implementation of the Sprint (which we could better refer as _Iteration_), Sprint Planning, Increments with Sprint Goals, and Reviews. We also used **Kanban** for visualization.
* We agreed to approach the development using the **walking skeleton** development style, with increments per sprint. However, considering the size of the team we would also make a **vertical slicing** of the project after identifying critical modules that we agreed to call _Domains_.
* All our work was done in [Github](https://github.com/evaristoc/pacman42). We chose Github, because it provides several tools that help with the management of the project.
* For each Sprint we implemented the **GitFlow development workflow**. For practicing purposes we also included Github workflows to protect the `master branch`, and for valid tests and formatting.

#### 3. Software Modelling

We discussed and implemented several patterns in project, such as:

* _State pattern_: for menu, game, timer, and registration workflows
* _Strategy pattern_: for rendering event dispatch and character behavior
* _Snapshot pattern_: for passing immutable state views to the renderer
* _Contract-driven validation_: for assets and data structures
* _Modular monolith_: for keeping the application cohesive while separating concerns
* _Data classes_: for typed game state and validation structures

### Week 2: Setup and the Emulator

These week was mostly dedicated to put on place the general setup of the chosen stack on Github, including GitHub Actions.

The week was also dedicated to collect information about possible MLX-like libraries. This week was the one when we decided that `pygame` could be a good alternative, as long as we could emulate `minilibx` with it. The result of that investigation resulted in the one-to-one comparison and documented on issue #60 of this project.

#### Risk Evaluation

We evaluated some of the constraints of the project, most specifically the limitation in the use of the graphic libraries. Instead of using minilibx, we decided to work on an emulator of that library in `pygame`. The reasoning was that the `pygame` library already offered some capabilities to work with that on low level and we were counting on a much more robust library than `minilibx` and other similar libraries.

### Weeks 3 - 10: Development

The rest of the development took place from middle of october (2026) untill the end of november (2026). In this phase we have used several Github-features to divide the work and structure the planning. To see the details of the development increments, please visit the main page of the [Github-repository](https://github.com/evaristoc/pacman42).

#### GitHub "Issues" functionality

To organize this project we made extensive use of Github's _Issues_ feature. We have used issues in several ways. First of all, we used them to define _Tasks_ and _Bugs_ to divide the work amongst ourselves. We also used issues to set the goals each _Sprint_ and to divide the project into _Domains_. Progress on these issues has been published and it is currently well documented in the Github-repository. The issues page can be found [here](https://github.com/evaristoc/pacman42/issues)

Example of an issue:
![alt text](readme_assets/issue.png)

</br>

#### Kanban

As an overarching planning structure we used a Kanban-project Our Kanban is also public and can be found [here](https://github.com/users/evaristoc/projects/6/views/1).

Example of the kanban:
![alt text](readme_assets/kanban.png)

## Software Architecture

### Modular Monolith Architecture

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

### State-Driven Architecture (with event-driven implementation)

The communication between the two main modules, `game_logic` and `renderer`, was addressed by implementing a **state-driven architecture**, in which events were commonly used to trigger state transitions.

State changes could originate from different sources. They could result from **events** detected by the `renderer` (such as keyboard input), which were communicated to `game_logic`, or from independent triggers (such as timers) that required a transition to another state.

```mermaid
swimlane-beta LR
accTitle: project MVC
subgraph States
   S1[State 1]
   S2[State 2]
   S3[State 3]
end
subgraph Actions
   A1[Action 1]
   A2[Action 2]
   A3[Action 3]
end
subgraph Assets
   As1[Assets 1]
   As2[Assets 2]
   H2[Handler 2]
   As3[Assets 3]
end
S1 --> A1
As1 -.-> A1
S2 --> A2
As2 -.-> A2
As2 -->|event-based| H2
H2 --> S3
S3 --> A3
As3 -.-> A3
S1 -->|transition-based| S2

```

Every state was defined and maintained by `game_logic`. The `renderer` maintained a registry of actions and assets corresponding to the requirements of each state. Whenever the current state changed, the renderer invoked the actions and assets associated with the new state.

Another characteristic of our project was that the `state-action-asset(-handler)` relationship was in general **contractually enforced**.

Although code was reused across components, each `state-action-asset(-handler)` was considered a combination designed to be independent of the others. However, all combinations followed a common set of implementation and setup conventions.

This approach allowed us to follow the **Convention over Configuration** design principle. Rather than defining an entirely different structure for every state, we established recurring patterns that governed how states, actions, assets, and handlers were organized and connected.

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
