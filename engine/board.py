from constants import STARTING_FEN, FEN_MAPPING, CASTLING_MAPPING, PROMOTION_RANKS_MASK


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
        if len(fields) != 6:
            raise ValueError("FEN must contain exactly 6 fields")

        board_position: str = fields[0]
        ranks: list[str] = board_position.split("/")
        if len(ranks) != 8:
            raise ValueError("FEN must contain exactly 8 ranks")

        square_index: int = 56
        for rank in ranks:
            rank_count: int = 0
            for char in rank:
                if char.isdigit():
                    if char not in "12345678":
                        raise ValueError("Numbers must be between 1 and 8")

                    square_index += int(char)
                    rank_count += int(char)
                else:
                    if char not in FEN_MAPPING:
                        raise ValueError("Piece characters must be a mix of (upper/lowercase) P, N, B, R, Q, or K")

                    bitboard: int = getattr(self, FEN_MAPPING[char])
                    bitboard = self.set_bit(bitboard, square_index)
                    setattr(self, FEN_MAPPING[char], bitboard)
                    square_index += 1
                    rank_count += 1

            if rank_count != 8:
                raise ValueError("Ranks must contain exactly 8 squares each")

            square_index -= 16

        self._update_occupancy_bitboards()

        # Filter out impossible positions
        if self.white_pawns.bit_count() > 8 or self.black_pawns.bit_count() > 8:
            raise ValueError("There can only be a max of 8 white pawns and 8 black pawns")
        if self.white_knights.bit_count() > 10 or self.black_knights.bit_count() > 10:
            raise ValueError("There can only be a max of 10 white knights and 10 black knights")
        if self.white_bishops.bit_count() > 10 or self.black_bishops.bit_count() > 10:
            raise ValueError("There can only be a max of 10 white bishops and 10 black bishops")
        if self.white_rooks.bit_count() > 10 or self.black_rooks.bit_count() > 10:
            raise ValueError("There can only be a max of 10 white rooks and 10 black rooks")
        if self.white_queens.bit_count() > 9 or self.black_queens.bit_count() > 9:
            raise ValueError("There can only be a max of 9 white queens and 9 black queens")
        if self.white_king.bit_count() != 1 or self.black_king.bit_count() != 1:
            raise ValueError("There must be exactly 1 white king and exactly 1 black king")
        if (self.white_pieces & ~self.white_king).bit_count() > 15 or (self.black_pieces & ~self.black_king).bit_count() > 15:
            raise ValueError("There can only be a max of 15 non-king pieces per side")
        if self.white_pawns & PROMOTION_RANKS_MASK != 0 or self.black_pawns & PROMOTION_RANKS_MASK != 0:
            raise ValueError("Pawns cannot be on the first or last rank")

        self._validate_extra_pieces()
        self._validate_king_adjacency()

        # Active color to move
        if fields[1] not in ("w", "b"):
            raise ValueError("Active color must be 'w' or 'b'")

        self.white_to_move: bool = fields[1] == "w"

        # Castling rights
        if len(fields[2]) != len(set(fields[2])):
            raise ValueError("Castling rights cannot be duplicate")
        if fields[2] != "-" and not all(char in "KQkq" for char in fields[2]):
            raise ValueError("Castling rights must be a mix of K, Q, k, q or just -")
        if (("K" in fields[2] and not self.is_square_occupied(self.white_king, 4))
            or ("k" in fields[2] and not self.is_square_occupied(self.black_king, 60))):
            raise ValueError("Castling rights require the king to be on its original square")
        if (("K" in fields[2] and not self.is_square_occupied(self.white_rooks, 7))
            or ("Q" in fields[2] and not self.is_square_occupied(self.white_rooks, 0))
            or ("k" in fields[2] and not self.is_square_occupied(self.black_rooks, 63))
            or ("q" in fields[2] and not self.is_square_occupied(self.black_rooks, 56))):
            raise ValueError("Castling rights require the rook to be on its original square")

        self.castling_rights: int = 0
        castling_rights_field: str = fields[2]
        for char in castling_rights_field:
            self.castling_rights |= CASTLING_MAPPING[char]

        # En passant rights
        if fields[3] != "-":
            if len(fields[3]) != 2:
                raise ValueError("Coordinates must be exactly 2 characters")
            if fields[3][0] not in "abcdefgh" or fields[3][1] not in "36":
                raise ValueError("Coordinates are invalid")
            if (fields[3][1] == "3" and self.white_to_move) or (fields[3][1] == "6" and not self.white_to_move):
                raise ValueError("En passant rank must be 6 for white and 3 for black")

        self.en_passant_square: int = -1
        en_passant_rights_field: str = fields[3]
        if en_passant_rights_field == "-":
            self.en_passant_square = -1
        else:
            self.en_passant_square = ((int(en_passant_rights_field[1]) - 1) * 8) + ord(en_passant_rights_field[0]) - ord("a")

        if self.en_passant_square != -1:
            if self.is_square_occupied(self.pieces, self.en_passant_square):
                raise ValueError("En passant square cannot be occupied")
            if (self.white_to_move and not self.is_square_occupied(self.black_pawns, self.en_passant_square - 8)
                or not self.white_to_move and not self.is_square_occupied(self.white_pawns, self.en_passant_square + 8)):
                raise ValueError("En passant square must have a pawn on its next rank")


        # Halfmove clock and fullmove number
        if not fields[4].isdigit():
            raise ValueError("Halfmove clock must be a valid non-negative integer")
        if not fields[5].isdigit():
            raise ValueError("Fullmove number must be a valid positive integer")

        self.halfmove_clock: int = int(fields[4])
        self.fullmove_number: int = int(fields[5])

        if self.fullmove_number < 1:
            raise ValueError("Fullmove number must be at least 1")

    def _count_bishop_colors(self, bishop_bitboard: int) -> tuple[int, int]:
        light_bishop_count: int = 0
        dark_bishop_count: int = 0

        while bishop_bitboard:
            index: int = bishop_bitboard & -bishop_bitboard
            index = index.bit_length() - 1

            file, rank = self._get_file_and_rank(index)

            light_color: bool = (file + rank) % 2 == 1
            if light_color:
                light_bishop_count += 1
            else:
                dark_bishop_count += 1

            bishop_bitboard &= bishop_bitboard - 1

        return light_bishop_count, dark_bishop_count


    def _validate_extra_pieces(self) -> None:
        extra_white_knights: int = max(0, self.white_knights.bit_count() - 2)
        light_white_bishops, dark_white_bishops = self._count_bishop_colors(self.white_bishops)
        extra_white_bishops: int = max(0, light_white_bishops - 1) + max(0, dark_white_bishops - 1)
        extra_white_rooks: int = max(0, self.white_rooks.bit_count() - 2)
        extra_white_queens: int = max(0, self.white_queens.bit_count() - 1)

        white_pawns_missing: int = 8 - self.white_pawns.bit_count()
        extra_white_pieces: int = extra_white_knights + extra_white_bishops + extra_white_rooks + extra_white_queens

        extra_black_knights: int = max(0, self.black_knights.bit_count() - 2)
        light_black_bishops, dark_black_bishops = self._count_bishop_colors(self.black_bishops)
        extra_black_bishops: int = max(0, light_black_bishops - 1) + max(0, dark_black_bishops - 1)
        extra_black_rooks: int = max(0, self.black_rooks.bit_count() - 2)
        extra_black_queens: int = max(0, self.black_queens.bit_count() - 1)

        black_pawns_missing: int = 8 - self.black_pawns.bit_count()
        extra_black_pieces: int = extra_black_knights + extra_black_bishops + extra_black_rooks + extra_black_queens

        if white_pawns_missing < extra_white_pieces or black_pawns_missing < extra_black_pieces:
            raise ValueError("Too many extra pieces compared to the number of pawns")

    def _validate_king_adjacency(self) -> None:
        white_king_index: int = self.white_king.bit_length() - 1
        black_king_index: int = self.black_king.bit_length() - 1

        white_king_file, white_king_rank = self._get_file_and_rank(white_king_index)
        black_king_file, black_king_rank = self._get_file_and_rank(black_king_index)

        if abs(white_king_file - black_king_file) <= 1 and abs(white_king_rank - black_king_rank) <= 1:
            raise ValueError("Kings cannot be touching")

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

    def _get_file_and_rank(self, index: int) -> tuple[int, int]:
        file = index % 8
        rank = index // 8
        return file, rank

    def _get_piece_attributes(self) -> list[str]:
        return ["white_pawns", "white_knights", "white_bishops", "white_rooks", "white_queens", "white_king",
        "black_pawns", "black_knights", "black_bishops", "black_rooks", "black_queens", "black_king"]

    def _get_move_info(self, start_index: int, end_index: int) -> tuple[str, str | None] | None:
        self._validate_index(start_index)
        self._validate_index(end_index)

        if start_index == end_index:
            return None

        attributes: list[str] = self._get_piece_attributes()
        for attribute in attributes:
            if self.is_square_occupied(getattr(self, attribute), start_index):
                break
        else:
            return None

        piece_name: str = attribute
        is_white: bool = piece_name.startswith("white")

        if (self.white_to_move and not is_white) or (not self.white_to_move and is_white):
            return None

        captured_piece_name: str | None = None
        for attribute in attributes:
            if self.is_square_occupied(getattr(self, attribute), end_index):
                if (is_white and attribute.startswith("white")) or (not is_white and attribute.startswith("black")):
                    return None
                else:
                    captured_piece_name = attribute
                    break

        return piece_name, captured_piece_name

    def _get_pseudo_legal_move_info(self, start_index: int, end_index: int) -> tuple[str, str | None] | None:
        self._validate_index(start_index)
        self._validate_index(end_index)

        move_info: tuple[str, str | None] | None = self._get_move_info(start_index, end_index)
        if move_info is None:
            return None

        piece_name, captured_piece_name = move_info
        is_pseudo_legal: bool = self._is_pseudo_legal_move(piece_name, captured_piece_name, start_index, end_index)
        if not is_pseudo_legal:
            return None

        return piece_name, captured_piece_name

    def _update_occupancy_bitboards(self) -> None:
        self.white_pieces: int = self.white_pawns | self.white_knights | self.white_bishops | self.white_rooks | self.white_queens | self.white_king
        self.black_pieces: int = self.black_pawns | self.black_knights | self.black_bishops | self.black_rooks | self.black_queens | self.black_king
        self.pieces: int = self.white_pieces | self.black_pieces

    def _is_pseudo_legal_move(self, piece_name: str, captured_piece_name: str | None, start_index: int, end_index: int) -> bool:
        self._validate_index(start_index)
        self._validate_index(end_index)

        if "knight" in piece_name:
            knight_moves: int = self.get_knight_moves(start_index)
            return self.is_square_occupied(knight_moves, end_index)
        elif "bishop" in piece_name:
            file_difference, rank_difference = self._get_file_and_rank_diff(start_index, end_index)

            if abs(file_difference) != abs(rank_difference):
                return False

            return self._is_path_clear(start_index, end_index)
        elif "rook" in piece_name:
            file_difference, rank_difference = self._get_file_and_rank_diff(start_index, end_index)

            if file_difference != 0 and rank_difference != 0:
                return False

            return self._is_path_clear(start_index, end_index)
        elif "queen" in piece_name:
            file_difference, rank_difference = self._get_file_and_rank_diff(start_index, end_index)

            if abs(file_difference) != abs(rank_difference) and file_difference != 0 and rank_difference != 0:
                return False

            return self._is_path_clear(start_index, end_index)
        elif "king" in piece_name:
            file_difference, rank_difference = self._get_file_and_rank_diff(start_index, end_index)

            if abs(file_difference) > 1 or abs(rank_difference) > 1:
                return False

            return True

        elif "pawn" in piece_name:
            _, rank = self._get_file_and_rank(start_index)
            file_difference, rank_difference = self._get_file_and_rank_diff(start_index, end_index)

            is_white_pawn: bool = piece_name.startswith("white")
            capturing_piece: bool = captured_piece_name is not None

            direction: int = 1 if is_white_pawn else -1
            starting_rank: int = 1 if is_white_pawn else 6

            if rank_difference not in (direction, 2 * direction):
                return False

            if rank_difference == 2 * direction and rank != starting_rank:
                return False

            if file_difference == 0 and self.is_square_occupied(self.pieces, end_index):
                return False

            if abs(file_difference) not in (0, 1):
                return False

            if rank_difference == 2 * direction and not self._is_path_clear(start_index, end_index):
                return False

            if abs(file_difference) == 1:
                return capturing_piece or end_index == self.en_passant_square

            return True
        else:
            raise ValueError("Invalid piece type")

    def is_legal_move(self, start_index: int, end_index: int) -> bool:
        move_info: tuple[str, str | None] | None = self._get_pseudo_legal_move_info(start_index, end_index)
        return move_info is not None

    def get_legal_moves(self, start_index: int) -> int:
        self._validate_index(start_index)
        legal_moves_bitboard: int = 0

        for end_index in range(64):
            if self.is_legal_move(start_index, end_index):
                legal_moves_bitboard = self.set_bit(legal_moves_bitboard, end_index)

        return legal_moves_bitboard


    def move_piece(self, start_index: int, end_index: int, promotion_piece: str | None = None) -> bool:
        if promotion_piece not in (None, "queen", "rook", "bishop", "knight"):
            raise ValueError("Invalid promotion piece")

        move_info: tuple[str, str | None] | None = self._get_pseudo_legal_move_info(start_index, end_index)

        if move_info is None:
            return False

        piece_name, captured_piece_name = move_info
        is_white: bool = piece_name.startswith("white")

        is_en_passant: bool = captured_piece_name is None and end_index == self.en_passant_square and "pawn" in piece_name

        moving_bitboard: int = getattr(self, piece_name)

        promoting: bool = "pawn" in piece_name and self.is_square_occupied(PROMOTION_RANKS_MASK, end_index)

        if promoting and promotion_piece is None:
            return False
        elif not promoting and promotion_piece is not None:
            return False

        moving_bitboard = self.clear_bit(moving_bitboard, start_index)

        if promoting:
            promotion_attribute: str = f"white_{promotion_piece}s" if is_white else f"black_{promotion_piece}s"
            promotion_bitboard: int = getattr(self, promotion_attribute)
            promotion_bitboard = self.set_bit(promotion_bitboard, end_index)
            setattr(self, promotion_attribute, promotion_bitboard)
        else:
            moving_bitboard = self.set_bit(moving_bitboard, end_index)

        setattr(self, piece_name, moving_bitboard)

        if is_en_passant:
            if is_white:
                captured_bitboard = self.clear_bit(self.black_pawns, end_index - 8)
                setattr(self, "black_pawns", captured_bitboard)
            else:
                captured_bitboard = self.clear_bit(self.white_pawns, end_index + 8)
                setattr(self, "white_pawns", captured_bitboard)

        if captured_piece_name is not None:
            captured_bitboard = getattr(self, captured_piece_name)
            captured_bitboard = self.clear_bit(captured_bitboard, end_index)
            setattr(self, captured_piece_name, captured_bitboard)

        if "pawn" in piece_name and abs(end_index - start_index) == 16:
            self.en_passant_square = (start_index + end_index) // 2
        else:
            self.en_passant_square = -1

        self.white_to_move = not self.white_to_move

        self._update_occupancy_bitboards()

        return True

    def get_knight_moves(self, index: int) -> int:
        self._validate_index(index)

        is_white_knight: bool = self.is_square_occupied(self.white_knights, index)
        is_black_knight: bool = self.is_square_occupied(self.black_knights, index)

        if not is_white_knight and not is_black_knight:
            raise ValueError("Piece at index is not a knight")

        pseudo_legal_moves_bitboard: int = 0
        file, _ = self._get_file_and_rank(index)

        offsets: list[int] = [17, 15, 10, 6, -6, -10, -15, -17]
        for offset in offsets:
            destination: int = index + offset

            destination_file, destination_rank = self._get_file_and_rank(destination)

            if 0 <= destination_file < 8 and 0 <= destination_rank < 8 and abs(destination_file - file) in (1, 2):
                if ((is_white_knight and not self.is_square_occupied(self.white_pieces, destination))
                    or (is_black_knight and not self.is_square_occupied(self.black_pieces, destination))):
                    pseudo_legal_moves_bitboard = self.set_bit(pseudo_legal_moves_bitboard, destination)

        return pseudo_legal_moves_bitboard

    def _is_path_clear(self, start_index: int, end_index: int) -> bool:
        self._validate_index(start_index)
        self._validate_index(end_index)

        if start_index == end_index:
            return False

        start_file, start_rank = self._get_file_and_rank(start_index)

        file_difference, rank_difference = self._get_file_and_rank_diff(start_index, end_index)

        absolute_file_diff: int = abs(file_difference)
        absolute_rank_diff: int = abs(rank_difference)

        if file_difference != 0 and rank_difference != 0 and absolute_file_diff != absolute_rank_diff:
            return False

        direction: tuple[int, int] = (self._sign(file_difference), self._sign(rank_difference))
        steps: int = max(absolute_file_diff, absolute_rank_diff)

        for step in range(1, steps):
            file: int = start_file + direction[0] * step
            rank: int = start_rank + direction[1] * step

            index: int = file + rank * 8
            if self.is_square_occupied(self.pieces, index):
                return False

        return True

    def _get_file_and_rank_diff(self, start_index: int, end_index: int) -> tuple[int, int]:
        self._validate_index(start_index)
        self._validate_index(end_index)

        start_file, start_rank = self._get_file_and_rank(start_index)

        end_file, end_rank = self._get_file_and_rank(end_index)

        file_difference: int = end_file - start_file
        rank_difference: int = end_rank - start_rank

        return file_difference, rank_difference

    def _sign(self, number: int) -> int:
        return (number > 0) - (number < 0)

    def is_piece_turn(self, index: int) -> bool:
        self._validate_index(index)

        if self.white_to_move:
            return self.is_square_occupied(self.white_pieces, index)
        else:
            return self.is_square_occupied(self.black_pieces, index)
