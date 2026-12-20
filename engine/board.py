from constants import STARTING_FEN, FEN_MAPPING, CASTLING_MAPPING

class Board:
    def __init__(self, fen: str = STARTING_FEN) -> None:
        # White pieces bitboards
        self.white_pawns: int = 0
        self.white_knights: int = 0
        self.white_bishops: int = 0
        self.white_rooks: int = 0
        self.white_queens: int = 0
        self.white_king: int = 0

        # Black pieces bitboards
        self.black_pawns: int = 0
        self.black_knights: int = 0
        self.black_bishops: int = 0
        self.black_rooks: int = 0
        self.black_queens: int = 0
        self.black_king: int = 0

        # FEN parsing
        fields: list[str] = fen.split()
        board_position: str = fields[0]
        ranks: list[str] = board_position.split("/")

        square_index: int = 56
        for rank in ranks:
            for char in rank:
                if char.isdigit():
                    square_index += int(char)
                else:
                    bitboard: int = getattr(self, FEN_MAPPING[char])
                    bitboard = self.set_bit(bitboard, square_index)
                    setattr(self, FEN_MAPPING[char], bitboard)
                    square_index += 1

            square_index -= 8

        # Active color to move
        self.white_to_move: bool = fields[1] == "w"

        # Castling rights
        self.castling_rights: int = 0
        castling_rights_field: str = fields[2]
        for char in castling_rights_field:
            self.castling_rights |= CASTLING_MAPPING[char]

        # En passant rights
        self.en_passant_square: int = -1
        en_passant_rights_field: str = fields[3]
        if en_passant_rights_field == "-":
            self.en_passant_square = -1
        else:
            self.en_passant_square = ((int(en_passant_rights_field[1]) - 1) * 8) + ord(en_passant_rights_field[0]) - ord("a")

        # Halfmove clock and fullmove number
        self.halfmove_clock: int = int(fields[4])
        self.fullmove_number: int = int(fields[5])

    def _validate_index(self, index: int) -> None:
        if type(index) is not int:
            raise TypeError("Index must be an integer")
        elif not 0 <= index <= 63:
            raise IndexError("Index out of range")

    def get_bitboard_square(self, index: int) -> int:
        self._validate_index(index)
        return 1 << index

    def is_square_occupied(self, bitboard: int, index: int) -> bool:
        self._validate_index(index)
        return bitboard & (1 << index) != 0

    def set_bit(self, bitboard: int, index: int) -> int:
        self._validate_index(index)
        bitboard |= (1 << index)
        return bitboard

    def clear_bit(self, bitboard: int, index: int) -> int:
        self._validate_index(index)
        bitboard &= ~(1 << index)
        return bitboard