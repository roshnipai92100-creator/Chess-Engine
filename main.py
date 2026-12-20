import pygame
from settings import *

# Initialize PyGame
pygame.init()

clock: pygame.time.Clock = pygame.time.Clock()
screen: pygame.Surface = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
running: bool = True

# Create highlighted squares bitboard
highlighted_bitboard: int = 0

def find_index(x: int, y: int) -> int:
    return x + y * 8

def get_square_center(index: int) -> tuple[int, int]:
    x: int = (index % 8) * SQUARE_SIZE + SQUARE_SIZE // 2
    y: int = (index // 8) * SQUARE_SIZE + SQUARE_SIZE // 2
    return x, y

def mouse_is_in_board(square_x: int, square_y: int) -> bool:
    return 0 <= square_x < 8 and 0 <= square_y < 8

def draw_arrow(
        surface: pygame.Surface,
        color: RGB,
        start: tuple[int, int],
        end: tuple[int, int],
        scale: float = ARROW_SCALE,
               ) -> None:
    shaft_w: float = SQUARE_SIZE * SHAFT_WIDTH_SCALE * scale
    head_w: float = SQUARE_SIZE * HEAD_WIDTH_SCALE * scale
    head_h: float = SQUARE_SIZE * HEAD_LENGTH_SCALE * scale

    vector: pygame.math.Vector2 = pygame.math.Vector2(end) - pygame.math.Vector2(start)

    if vector.length() <= head_h:
        return

    forward: pygame.Vector2 = vector.normalize()
    sideways: pygame.Vector2 = pygame.Vector2(-forward.y, forward.x)

    start_point: pygame.Vector2 = pygame.Vector2(start) + forward * (SQUARE_SIZE * START_MARGIN)
    end_point: pygame.Vector2 = pygame.Vector2(end) - forward * (SQUARE_SIZE * END_MARGIN)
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

start_square: int | None = None
arrows: set[tuple[int, int]] = set()

while running:
    for event in pygame.event.get():
        # Check if exited
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                mouse_square_x, mouse_square_y = event.pos[0] // SQUARE_SIZE, event.pos[1] // SQUARE_SIZE
                if mouse_is_in_board(mouse_square_x, mouse_square_y):
                    highlighted_bitboard = 0
                    arrows = set()
            elif event.button == 3:
                mouse_square_x, mouse_square_y = event.pos[0] // SQUARE_SIZE, event.pos[1] // SQUARE_SIZE
                if mouse_is_in_board(mouse_square_x, mouse_square_y):
                    start_square = find_index(mouse_square_x, mouse_square_y)
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 3:
                mouse_square_x, mouse_square_y = event.pos[0] // SQUARE_SIZE, event.pos[1] // SQUARE_SIZE
                if mouse_is_in_board(mouse_square_x, mouse_square_y):
                    index: int = find_index(mouse_square_x, mouse_square_y)
                    if start_square is not None:
                        if start_square == index:
                            highlighted_bitboard ^= (1 << index)
                        else:
                            arrow: tuple[int, int] = (start_square, index)
                            if arrow in arrows:
                                arrows.remove(arrow)
                            else:
                                arrows.add(arrow)

                start_square = None

    # Draw board
    for row in range(8):
        for col in range(8):
            rect_info: tuple[int, int, int, int] = (col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE)
            is_highlighted: bool = (highlighted_bitboard & (1 << find_index(col, row))) != 0

            if (row + col) % 2 == 0:
                color: RGB = LIGHT_HIGHLIGHTED_SQUARE if is_highlighted else LIGHT_SQUARE
            else:
                color: RGB = DARK_HIGHLIGHTED_SQUARE if is_highlighted else DARK_SQUARE

            pygame.draw.rect(screen, color, rect_info)

    for start_index, end_index in arrows:
        draw_arrow(screen, ARROW_COLOR, get_square_center(start_index), get_square_center(end_index))

    # Display frame
    pygame.display.flip()

    # Tick clock
    clock.tick(FPS)

# Quit if not running
pygame.quit()