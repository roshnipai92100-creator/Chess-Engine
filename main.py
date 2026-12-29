import pygame
from settings import *
from constants import PROMOTION_RANKS_MASK
from engine.board import Board
from gui.board_ui import BoardUI

# Initialize PyGame
pygame.init()

clock: pygame.time.Clock = pygame.time.Clock()
screen: pygame.Surface = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))

# Create Board and BoardUI objects
board: Board = Board()
board_ui: BoardUI = BoardUI(screen, board)

# Create coordinate label
#print(sorted(pygame.font.get_fonts()))
coordinate_label_font = pygame.font.SysFont(COORDINATE_FONT, COORDINATE_FONT_SIZE, COORDINATE_IS_BOLD, COORDINATE_IS_ITALIC)
ranks_list: list[str] = ["8", "7", "6", "5", "4", "3", "2", "1"]
files_list: list[str] = ["a", "b", "c", "d", "e", "f", "g", "h"]

running: bool = True

# Create highlighted squares bitboard
highlighted_bitboard: int = 0

# Create legal moves bitboard
legal_moves: int = 0

def get_index(x: int, y: int) -> int:
    return x + y * 8

def get_engine_index(x: int, y: int) -> int:
    return 56 + x - y * 8

def get_piece_at(index: int, piece_bitboards: dict[str, int]) -> str | None:
    for piece_name, bitboard in piece_bitboards.items():
        if bitboard & (1 << index) != 0:
            return piece_name

    return None

def get_square_center(index: int) -> tuple[int, int]:
    x: int = (index % 8) * SQUARE_SIZE + SQUARE_SIZE // 2
    y: int = (index // 8) * SQUARE_SIZE + SQUARE_SIZE // 2
    return x, y

def mouse_is_in_board(square_x: int, square_y: int) -> bool:
    return 0 <= square_x < 8 and 0 <= square_y < 8

def get_mouse_squares() -> tuple[int, int]:
    return event.pos[0] // SQUARE_SIZE, event.pos[1] // SQUARE_SIZE

def draw_arrow(
        surface: pygame.Surface,
        color: RGB,
        start: tuple[int, int],
        end: tuple[int, int],
        scale: float = ARROW_SCALE,
        start_margin: float = START_MARGIN,
        end_margin: float = END_MARGIN,
        shaft_w_scale: float = SHAFT_WIDTH_SCALE,
        head_w_scale: float = HEAD_WIDTH_SCALE,
        head_h_scale: float = HEAD_LENGTH_SCALE
               ) -> None:
    shaft_w: float = SQUARE_SIZE * shaft_w_scale * scale
    head_w: float = SQUARE_SIZE * head_w_scale * scale
    head_h: float = SQUARE_SIZE * head_h_scale * scale

    vector: pygame.math.Vector2 = pygame.math.Vector2(end) - pygame.math.Vector2(start)

    if vector.length() <= head_h:
        return

    forward: pygame.Vector2 = vector.normalize()
    sideways: pygame.Vector2 = pygame.Vector2(-forward.y, forward.x)

    start_point: pygame.Vector2 = pygame.Vector2(start) + forward * (SQUARE_SIZE * start_margin)
    end_point: pygame.Vector2 = pygame.Vector2(end) - forward * (SQUARE_SIZE * end_margin)
    base: pygame.Vector2 = end_point - forward * head_h

    points: list[pygame.Vector2] = [
        start_point + sideways * shaft_w / 2,
        base + sideways * shaft_w / 2,
        base + sideways * head_w / 2,
        end_point,
        base - sideways * head_w / 2,
        base - sideways * shaft_w / 2,
        start_point - sideways * shaft_w / 2
    ]

    pygame.draw.polygon(surface, color, points)

def get_promotion_menu_rects() -> tuple[pygame.Rect, ...]:
    if promotion_end_square is None:
        raise ValueError("No promotion is pending")

    file: int = promotion_end_square % 8
    rank: int = promotion_end_square // 8

    rects: list[pygame.Rect] = []

    is_white: bool = rank == 7
    if is_white:
        for row in range(4):
            rects.append(pygame.Rect(file * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))
    else:
        for row in range(7, 3, -1):
            rects.append(pygame.Rect(file * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))

    return tuple(rects)

start_annotation_square: int | None = None
selected_square: int | None = None
promotion_pending: bool = False
promotion_start_square: int | None = None
promotion_end_square: int | None = None
arrows: set[tuple[int, int]] = set()

while running:
    # Dictionary to map piece names to bitboards
    piece_bitboards: dict[str, int] = {
        "white_rook": board.white_rooks,
        "white_knight": board.white_knights,
        "white_bishop": board.white_bishops,
        "white_queen": board.white_queens,
        "white_king": board.white_king,
        "white_pawn": board.white_pawns,
        "black_rook": board.black_rooks,
        "black_knight": board.black_knights,
        "black_bishop": board.black_bishops,
        "black_queen": board.black_queens,
        "black_king": board.black_king,
        "black_pawn": board.black_pawns,
    }

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if promotion_pending:
                    promotion_choices: list[str] = ["queen", "rook", "bishop", "knight"]
                    rects: tuple[pygame.Rect, ...] = get_promotion_menu_rects()
                    for index, rect in enumerate(rects):
                        if rect.collidepoint(event.pos):
                            promotion_piece: str = promotion_choices[index]
                            move_succeeded: bool = board.move_piece(promotion_start_square, promotion_end_square, promotion_piece)
                            if move_succeeded:
                                promotion_pending = False
                                promotion_start_square = None
                                promotion_end_square = None
                                break
                else:
                    mouse_square_x, mouse_square_y = get_mouse_squares()
                    if mouse_is_in_board(mouse_square_x, mouse_square_y):
                        highlighted_bitboard = 0
                        arrows = set()

                        engine_index: int = get_engine_index(mouse_square_x, mouse_square_y)
                        clicked_piece = get_piece_at(engine_index, piece_bitboards)

                        if selected_square is None:
                            if clicked_piece is not None:
                                selected_square = engine_index
                                legal_moves = board.get_legal_moves(selected_square)
                        else:
                            if selected_square == engine_index:
                                selected_square = None
                                legal_moves = 0
                            else:
                                selected_piece_name = get_piece_at(selected_square, piece_bitboards)

                                friendly: bool = (selected_piece_name is not None
                                                  and clicked_piece is not None
                                                  and selected_piece_name.startswith("white") == clicked_piece.startswith("white"))
                                if selected_piece_name is None:
                                    selected_square = None
                                    legal_moves = 0
                                else:
                                    if friendly:
                                        selected_square = engine_index
                                        legal_moves = board.get_legal_moves(selected_square)
                                    elif board.is_piece_turn(selected_square):
                                        if PROMOTION_RANKS_MASK & (1 << engine_index) != 0 and "pawn" in selected_piece_name and board.is_legal_move(selected_square, engine_index):
                                            promotion_pending = True
                                            promotion_start_square = selected_square
                                            promotion_end_square = engine_index
                                            selected_square = None
                                            legal_moves = 0
                                        else:
                                            move_succeeded: bool = board.move_piece(selected_square, engine_index)
                                            if move_succeeded:
                                                selected_square = None
                                                legal_moves = 0
                                    else:
                                        selected_square = None
                                        legal_moves = 0
            elif event.button == 3:
                mouse_square_x, mouse_square_y = get_mouse_squares()
                if mouse_is_in_board(mouse_square_x, mouse_square_y):
                    selected_square = None
                    legal_moves = 0
                    start_annotation_square = get_index(mouse_square_x, mouse_square_y)
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 3:
                mouse_square_x, mouse_square_y = get_mouse_squares()
                if mouse_is_in_board(mouse_square_x, mouse_square_y):
                    index: int = get_index(mouse_square_x, mouse_square_y)
                    if start_annotation_square is not None:
                        if start_annotation_square == index:
                            highlighted_bitboard ^= (1 << index)
                        else:
                            arrow: tuple[int, int] = (start_annotation_square, index)
                            if arrow in arrows:
                                arrows.remove(arrow)
                            else:
                                arrows.add(arrow)

                start_annotation_square = None

    # Draw board
    for row in range(8):
        for col in range(8):
            rect_info: tuple[int, int, int, int] = (col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE)
            is_highlighted: bool = (highlighted_bitboard & (1 << get_index(col, row))) != 0
            is_selected: bool = (selected_square == get_engine_index(col, row))

            if (row + col) % 2 == 0:
                color: RGB = LIGHT_SELECTED_SQUARE if is_selected else LIGHT_HIGHLIGHTED_SQUARE if is_highlighted else LIGHT_SQUARE
            else:
                color: RGB = DARK_SELECTED_SQUARE if is_selected else DARK_HIGHLIGHTED_SQUARE if is_highlighted else DARK_SQUARE

            pygame.draw.rect(screen, color, rect_info)

    # Draw coordinate labels
    for row, rank in enumerate(ranks_list):
        label: pygame.Surface = coordinate_label_font.render(rank, COORDINATE_IS_SMOOTH, COORDINATE_LIGHT_SQUARE_FONT_COLOR if row % 2 == 0 else COORDINATE_DARK_SQUARE_FONT_COLOR)
        screen.blit(label, (COORDINATE_RANKS_LEFT_MARGIN, row * SQUARE_SIZE + COORDINATE_RANKS_TOP_MARGIN))

    for col, file in enumerate(files_list, start=1):
        label: pygame.Surface = coordinate_label_font.render(file, COORDINATE_IS_SMOOTH, COORDINATE_LIGHT_SQUARE_FONT_COLOR if col % 2 == 0 else COORDINATE_DARK_SQUARE_FONT_COLOR)
        screen.blit(label, (col * SQUARE_SIZE - COORDINATE_FILES_RIGHT_MARGIN, BOARD_SIZE - COORDINATE_FILES_BOTTOM_MARGIN))

    board_ui.draw_legal_moves(legal_moves)

    # Draw all pieces
    for piece_name, bitboard in piece_bitboards.items():
        board_ui.draw_pieces(bitboard, piece_name)

    # Draw arrows
    for start_index, end_index in arrows:
        draw_arrow(screen, ARROW_COLOR, get_square_center(start_index), get_square_center(end_index))

    if promotion_pending:
        is_white: bool = get_piece_at(promotion_start_square, piece_bitboards).startswith("white")
        board_ui.draw_promotion_menu(promotion_end_square, is_white)

    # Display frame
    pygame.display.flip()

    # Tick clock
    clock.tick(FPS)

# Quit if not running
pygame.quit()