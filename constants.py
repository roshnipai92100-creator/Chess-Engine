RANK_SQUARES: int = 8
BOARD_SQUARES: int = 64
BOARD_MASK: int = (1 << BOARD_SQUARES) - 1
PROMOTION_RANKS_MASK: int = ((1 << RANK_SQUARES) - 1) | (((1 << RANK_SQUARES) - 1) << (BOARD_SQUARES - RANK_SQUARES))

# Starting FEN string and mapping
STARTING_FEN: str = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
FEN_MAPPING: dict[str, str] = {
    "P": "white_pawns",
    "N": "white_knights",
    "B": "white_bishops",
    "R": "white_rooks",
    "Q": "white_queens",
    "K": "white_king",
    "p": "black_pawns",
    "n": "black_knights",
    "r": "black_rooks",
    "b": "black_bishops",
    "q": "black_queens",
    "k": "black_king"
}
CASTLING_MAPPING: dict[str, int] = {
    "-": 0,
    "K": 1,
    "Q": 2,
    "k": 4,
    "q": 8
}