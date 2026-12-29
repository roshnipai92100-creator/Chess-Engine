# Chess-Engine
A Python chess engine and game! I'll be using PyGame to make it and will not be using AI at all (only the chess programming wiki). I plan to remake this project later in a different, more efficient programming language like C++ or Rust to make it smarter.

## Features

### Annotations
Users can highlight squares and make arrows by right-clicking. Right-clicking and letting go on the same square highlights it red, and letting go on a different square draws an arrow from the first square to the last square. This is similar to features on nearly every chess site, giving users a similar experience. Left-clicking on the board also clears all the annotations currently on screen.

### Customization
Users can customize the values in `settings.py` with the ability to customize 40 different values

### Bitboards
Represents all piece types (Black and White: Pawns, Knights, Bishops, Rooks, Queens, and Kings) using bitboards, but pieces and legal moves are not yet rendered, which I am planning to add in the next update.

### FEN String Parsing and Validation
Parses FEN strings, including all pieces, current turn color, castling, en passant, halfmove clock, and fullmove number, but there is no way to currently input it through the GUI, so you have to input it through the code. Also validates FEN strings to filter out impossible positions.

### Sprites
Uses and scales sprites based on the settings in `settings.py`

### Piece movement
Can click and move pieces, but drag-and-drop is not supported yet.

### Pseudo legal move checking
Only allows players to make pseudo-legal moves, which are moves that a piece can make while disregarding whether the king is left in check afterwards.

### (Pseudo) legal move indicators
Similar to other chess websites, there are dots on empty squares a piece can move to and rings around pieces it can capture.

### En passant and promotion
Supports the rules of en passant and promoting a pawn.

### Turn-based movement
Only allows players to move pieces based on which side's turn it is.

| File | Purpose |
|---|---|
| `main.py` | Renders background of gameboard and annotations |
| `settings.py` | Settings that the user can customize |
| `constants.py` | Stores constants used throughout the project (Do Not Change) |
| engine > `board.py` | Stores a board of all the pieces and parses FEN strings |
| gui > `board_ui.py` | Manages the GUI of the game (mainly sidebar), nothing added currently |
| gui > assets | Stores all the chess piece sprites (currently unused) |

## Installation and Requirements

**Requires:**
 - Python
 - PyGame

Clone the repository:

```bash
git clone https://github.com/roshnipai92100-creator/Chess-Engine.git
```

Navigate into the project directory:

```bash
cd Chess-Engine
```

Install the project's dependencies according to its `pyproject.toml` configuration.

### Running

Run main.py:

```bash
python main.py
```

## Releases
See the [GitHub Releases](https://github.com/roshnipai92100-creator/Chess-Engine/releases) page for updates and older releases.

## License
See the [LICENSE](https://github.com/roshnipai92100-creator/Chess-Engine/blob/main/LICENSE) for licensing information.

---

**Coding Is a Tool, Not My Ceiling.**
