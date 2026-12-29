from settings import *
import pygame
from engine.board import Board
from os.path import join

class BoardUI:
    def __init__(self, surface: pygame.Surface, board: Board) -> None:
        self.surface: pygame.Surface = surface
        self.board: Board = board

        self.pieces: dict[str, pygame.Surface] = {}
        piece_names: list[str] = ["black_bishop", "black_king", "black_knight", "black_pawn", "black_queen", "black_rook", "white_bishop", "white_king", "white_knight", "white_pawn", "white_queen", "white_rook"]

        for piece_name in piece_names:
            path: str = join("gui", "assets", f"{piece_name}.png")
            raw_image: pygame.Surface = pygame.image.load(path).convert_alpha()
            self.pieces[piece_name] = pygame.transform.scale(raw_image, (SQUARE_SIZE, SQUARE_SIZE))

    def draw_pieces(self, bitboard: int, piece_name: str) -> None:
        sprite: pygame.Surface = self.pieces[piece_name]
        while bitboard:
            index: int = bitboard & -bitboard
            index = index.bit_length() - 1

            x_coordinate: int = (index % 8) * SQUARE_SIZE
            y_coordinate: int = (7 - index // 8) * SQUARE_SIZE

            self.surface.blit(sprite, (x_coordinate, y_coordinate))

            bitboard &= bitboard - 1

    def draw_promotion_menu(self, promotion_end_square: int, is_white: bool) -> None:
        if is_white:
            promotion_pieces: list[str] = ["white_queen", "white_rook", "white_bishop", "white_knight"]
        else:
            promotion_pieces: list[str] = ["black_queen", "black_rook", "black_bishop", "black_knight"]

        file: int = promotion_end_square % 8
        rank: int = promotion_end_square // 8
        promotion_x: int = file * SQUARE_SIZE
        promotion_y: int = (7 - rank) * SQUARE_SIZE

        for index, piece in enumerate(promotion_pieces):
            sprite: pygame.Surface = self.pieces[piece]
            y_coordinate: int = promotion_y + index * SQUARE_SIZE if is_white else promotion_y - index * SQUARE_SIZE
            pygame.draw.rect(self.surface, PROMOTION_MENU_COLOR, (promotion_x, y_coordinate, SQUARE_SIZE, SQUARE_SIZE))
            self.surface.blit(sprite, (promotion_x, y_coordinate))

    def draw_legal_moves(self, legal_moves: int) -> None:
        rect_surface: pygame.Surface = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE))
        rect_surface.set_colorkey(COLOR_KEY)

        half_square: int = SQUARE_SIZE // 2

        for index in range(64):
            if self.board.is_square_occupied(legal_moves, index):
                file: int = index % 8
                rank: int = index // 8

                screen_x: int = file * SQUARE_SIZE
                screen_y: int = (7 - rank) * SQUARE_SIZE

                is_light: bool = (file + rank) % 2 == 1

                if self.board.is_square_occupied(self.board.pieces, index):
                    color: tuple[int, int, int] = LEGAL_MOVE_LIGHT_ENEMY_INDICATOR_COLOR if is_light else LEGAL_MOVE_DARK_ENEMY_INDICATOR_COLOR
                    rect_surface.fill(color)
                    pygame.draw.circle(rect_surface, COLOR_KEY, (half_square, half_square), LEGAL_MOVE_ENEMY_INDICATOR_RADIUS)
                    self.surface.blit(rect_surface, (screen_x, screen_y))
                else:
                    color: tuple[int, int, int] = LEGAL_MOVE_LIGHT_EMPTY_INDICATOR_COLOR if is_light else LEGAL_MOVE_DARK_EMPTY_INDICATOR_COLOR
                    pygame.draw.circle(self.surface, color, (screen_x + half_square, screen_y + half_square), LEGAL_MOVE_EMPTY_INDICATOR_RADIUS)
