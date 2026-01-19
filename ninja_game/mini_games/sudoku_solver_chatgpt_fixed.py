import pygame
import sys
import random
from itertools import product

class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Sudoku Solver")

        # Screen setup
        self.screen = pygame.display.set_mode((640, 480))
        self.display = pygame.Surface((600, 400), pygame.SRCALPHA)
        self.running = True
        self.clock = pygame.time.Clock()

        # Sudoku constants
        self.GRID = 3
        self.SHAPE = 9
        self.EMPTY = 0
        self.DIGITS = set(range(1, 10))
        self.rect_width = 60
        self.rect_height = 40

        # Fonts
        self.font = pygame.font.SysFont("Arial", 24, bold=True)

        # State variables
        self.label = "Sudoku Solver"
        self.auto_solve = False
        self.solver = None

        # Initialize 9x9 grid with zeros
        self.grid = [[0 for _ in range(self.SHAPE)] for _ in range(self.SHAPE)]
        self.generate_random_grid()

    # -----------------------------------------------------------
    # Utility functions
    # -----------------------------------------------------------
    def get_grid_at_row_col(self, board, row, col):
        row = row // self.GRID * self.GRID
        col = col // self.GRID * self.GRID
        return [
            board[r][c] for r, c in
            product(range(row, row + self.GRID), range(col, col + self.GRID))
        ]

    def get_col(self, board, col):
        return [board[row][col] for row in range(self.SHAPE)]

    def get_candidates(self, board, row, col):
        used_digits = set(board[row])
        used_digits.update(self.get_col(board, col))
        used_digits.update(self.get_grid_at_row_col(board, row, col))
        used_digits.discard(self.EMPTY)
        return self.DIGITS - used_digits

    def get_rows(self, board):
        for i in range(self.SHAPE):
            yield board[i]

    def get_cols(self, board):
        for col in range(self.SHAPE):
            yield [board[row][col] for row in range(self.SHAPE)]

    def get_grids(self, board):
        for row in range(0, self.SHAPE, self.GRID):
            for col in range(0, self.SHAPE, self.GRID):
                yield [
                    board[r][c] for r, c in
                    product(range(row, row + self.GRID), range(col, col + self.GRID))
                ]

    # -----------------------------------------------------------
    # Validation
    # -----------------------------------------------------------
    def is_valid_state(self, board):
        # Full board validation
        for row in self.get_rows(board):
            if set(row) != self.DIGITS:
                return False
        for col in self.get_cols(board):
            if set(col) != self.DIGITS:
                return False
        for grid in self.get_grids(board):
            if set(grid) != self.DIGITS:
                return False
        return True

    def is_valid_partial(self, board):
        # Partial board validation (no duplicates)
        for row in self.get_rows(board):
            vals = [v for v in row if v != self.EMPTY]
            if len(vals) != len(set(vals)):
                return False
        for col in self.get_cols(board):
            vals = [v for v in col if v != self.EMPTY]
            if len(vals) != len(set(vals)):
                return False
        for grid in self.get_grids(board):
            vals = [v for v in grid if v != self.EMPTY]
            if len(vals) != len(set(vals)):
                return False
        return True

    # -----------------------------------------------------------
    # Improved Solver (MRV Heuristic)
    # -----------------------------------------------------------
    def find_unassigned_cell_with_fewest_candidates(self, board):
        best = None
        min_len = 10
        for r in range(9):
            for c in range(9):
                if board[r][c] == self.EMPTY:
                    candidates = self.get_candidates(board, r, c)
                    clen = len(candidates)
                    if clen == 0:
                        return None, None, set()  # dead end
                    if clen < min_len:
                        min_len = clen
                        best = (r, c, candidates)
                        if min_len == 1:
                            return best  # can't do better than 1
        if best:
            return best
        return None, None, None  # no empty cells

    def search(self, board):
        item = self.find_unassigned_cell_with_fewest_candidates(board)
        if item == (None, None, None) or item == (None, None, set()):
            solved = all(self.EMPTY not in row for row in board)
            if solved:
                yield [row[:] for row in board]
            return

        r, c, candidates = item
        if candidates == set():
            return

        for candidate in candidates:
            board[r][c] = candidate
            yield [row[:] for row in board]
            yield from self.search(board)
            board[r][c] = self.EMPTY
            yield [row[:] for row in board]

    # -----------------------------------------------------------
    # Random valid grid generator (simple)
    # -----------------------------------------------------------
    def generate_random_grid(self):
        """Generates a partially filled valid Sudoku grid"""
        fill_attempts = 15  # how many random cells to fill
        for _ in range(fill_attempts):
            row, col = random.randint(0, 8), random.randint(0, 8)
            if self.grid[row][col] == self.EMPTY:
                candidates = self.get_candidates(self.grid, row, col)
                if candidates:
                    self.grid[row][col] = random.choice(list(candidates))

    # -----------------------------------------------------------
    # Input
    # -----------------------------------------------------------
    def get_input(self):
        input_loop_run = True
        while input_loop_run:
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN:
                    if event.unicode.isdigit():
                        num = int(event.unicode)
                        input_loop_run = False
                        return num
                    elif event.key == pygame.K_BACKSPACE:
                        input_loop_run = False
                        return 0
        return 0

    # -----------------------------------------------------------
    # Main game loop
    # -----------------------------------------------------------
    def run(self):
        while self.running:
            # Event handling
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    dx, dy = 20, 20
                    mx, my = pygame.mouse.get_pos()
                    rel_x, rel_y = mx - dx, my - dy
                    if 0 <= rel_x < 9 * self.rect_width and 0 <= rel_y < 9 * self.rect_height:
                        rect_col = int(rel_x // self.rect_width)
                        rect_row = int(rel_y // self.rect_height)
                        answer = self.get_input()
                        self.grid[rect_row][rect_col] = answer

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        valid = self.is_valid_state(self.grid)
                        self.label = "SUCCESS!" if valid else "TRY AGAIN"
                    if event.key == pygame.K_s:
                        self.auto_solve = True
                        self.solver = self.search([row[:] for row in self.grid])

            # Update solver if active
            if self.auto_solve and self.solver:
                try:
                    self.grid = next(self.solver)
                except StopIteration:
                    self.auto_solve = False
                    if self.is_valid_state(self.grid):
                        self.label = "Solved!"
                    else:
                        self.label = "No Solution Found"

            # Drawing
            self.screen.fill((30, 30, 30))
            self.display.fill((0, 0, 0, 0))

            # Draw cells
            for row in range(9):
                for col in range(9):
                    rect = pygame.draw.rect(
                        self.display,
                        (255, 255, 255),
                        (col * self.rect_width, row * self.rect_height, self.rect_width - 2, self.rect_height - 2),
                        border_radius=4
                    )
                    value = self.grid[row][col]
                    if value != self.EMPTY:
                        text_surface = self.font.render(str(value), True, (0, 0, 0))
                        text_rect = text_surface.get_rect(center=rect.center)
                        self.display.blit(text_surface, text_rect)

            # UI text
            enter_surface = self.font.render("Press SPACE to submit or S to solve", True, (255, 255, 255))
            enter_rect = enter_surface.get_rect(center=(300, 430))

            label_surface = self.font.render(self.label, True, (255, 255, 255))
            label_rect = label_surface.get_rect(center=(300, 460))

            # Blit surfaces
            self.screen.blit(self.display, (20, 20))
            self.screen.blit(enter_surface, enter_rect)
            self.screen.blit(label_surface, label_rect)

            if self.auto_solve:
                pygame.time.delay(10)

            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()