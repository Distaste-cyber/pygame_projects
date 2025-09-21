import pygame
import sys
import random
from itertools import product

class Game:
    def __init__(self):
        pygame.init()

        pygame.display.set_caption("Practice Project")
        
        self.screen = pygame.display.set_mode((640, 480))
        self.display = pygame.Surface((600, 400), pygame.SRCALPHA)
        self.display2 = pygame.Surface((300, 200), pygame.SRCALPHA)
        self.running = True
        self.GRID = 3
        self.SHAPE = 9
        self.EMPTY = 0
        self.auto_solve = False
        self.DIGITS = set(range(1, 10))
        self.rect_width = 60
        self.rect_height = 40
        self.font = pygame.font.SysFont("Arial", 24, bold=True)
        self.font1 = pygame.font.SysFont("Arial", 48, bold=True)
        self.label = "Sudoku Solver"
        self.clock = pygame.time.Clock()
        self.solver = None

        self.grid = [[] for i in range(9)]

        for row in self.grid:
            for num in range(9):
                row.append(0)

        
            
        for row in range(self.SHAPE):
            for elm in range(self.SHAPE):
                if random.randint(0, 7) == 7:
                    present = True
                    while present:
                        present = False
                        num = random.randint(1, 9)
                        list_row = self.grid[row]
                        list_col = self.get_col(self.grid, elm)
                        sub_grid = self.get_grid_at_row_col(self.grid, row, elm)

                        if (num not in list_row) and (num not in list_col) and (num not in sub_grid):
                            self.grid[row][elm] = num
                        else:
                            present = True



    def get_grid_at_row_col(self, board, row, col):
        row = row // self.GRID * self.GRID
        col = col // self.GRID * self.GRID
        return [
            board[r][c] for r, c in 
            product(range(row, row + self.GRID), range(col, col + self.GRID))
        ]

    def get_col(self, board, col):
        ret_col = []
        for row in range(self.SHAPE):
            ret_col.append(board[row][col])
        return ret_col

    def get_candidates(self, board, row, col):
        used_digits = set()
        # remove digits used by the same row
        used_digits.update(board[row])
        # remove digits used by the same column
        used_digits.update(self.get_col(board, col))
        # remove digits used by the 3x3 sub-box
        used_digits.update(self.get_grid_at_row_col(board, row, col))
        used_digits -= set([self.EMPTY])
        candidates = self.DIGITS - used_digits
        return candidates

    def search(self, board):
        if self.is_valid_state(board):
            return True # found solution
        
        # find the next empty spot and take a guess
        for row_idx, row in enumerate(board):
            for col_idx, elm in enumerate(row):
                if elm == self.EMPTY:
                    # find candidates to construct the next state
                    for candidate in self.get_candidates(board, row_idx, col_idx):
                        board[row_idx][col_idx] = candidate
                        # recurse on the modified board
                        is_valid = self.is_valid_partial(board)
                        if is_valid:
                            yield [row[:] for row in board]
                            yield from self.search(board)
                        board[row_idx][col_idx] = self.EMPTY
                    
                    # but none solves the problem
                    return
        # no empty spot
        yield [row[:] for row in board]

    def get_rows(self, board):
        for i in range(self.SHAPE):
            yield board[i]
    
    def get_cols(self, board):
        for col in range(self.SHAPE):
            ret = [
                board[row][col] for row in range(9)
            ]
            yield ret

    def get_grids(self, board):
        for row in range(0, self.SHAPE, self.GRID):
            for col in range(0, self.SHAPE, self.GRID):
                grid = [
                    board[r][c] for r, c in 
                    product(range(row, row + self.GRID), range(col, col + self.GRID))
                ]
                yield grid


    def get_input(self):
        input_loop_run = True
        while input_loop_run:
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN:
                    if event.unicode.isdigit():
                        num = int(event.unicode)
                        input_loop_run = False
        return num

    def is_valid_state(self, board):
        # check if it is a valid solution
        # validate all the rows
        for row in self.get_rows(board):
            if set(row) != self.DIGITS:
                return False
        # validate columns
        for col in self.get_cols(board):
            if set(col) != self.DIGITS:
                return False
        # validate sub-boxes
        for grid in self.get_grids(board):
            if set(grid) != self.DIGITS:
                return False
        return True

    def is_valid_partial(self, board):
        # check if it is a valid solution
        # validate all the rows
        for row in self.get_rows(board):
            values = [v for v in row if v != self.EMPTY]
            if not len(set(values)) == len(values):
                return False
        # validate columns
        for col in self.get_cols(board):
            values = [v for v in col if v != self.EMPTY]
            if not len(set(values)) == len(values):
                return False
        # validate sub-boxes
        for grid in self.get_grids(board):
            values = [v for v in grid if v != self.EMPTY]
            if not len(set(values)) == len(values):
                return False
        return True

    def run(self):
        while self.running:
            # handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        mpos = pygame.mouse.get_pos()
                        rect_row, rect_col = mpos[1] // self.rect_width, mpos[0] // self.rect_height
                        answer = self.get_input()
                        self.grid[rect_col][rect_row] = answer
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        valid = self.is_valid_state(self.grid)
                        if valid:
                            self.label = "SUCCESS! CONGRATULATIONS"
                        else:
                            self.label = "TRY MORE"
                    if event.key == pygame.K_s:
                        self.auto_solve = True
                        self.solver = self.search(self.grid)


            # clear screen
            self.screen.fill((30, 30, 30))   # background color
            self.display.fill((0, 0, 0, 0))  # clear sub-surface

            if self.auto_solve and self.solver:
                try:
                    self.grid = next(self.solver)
                except StopIteration:
                    self.auto_solve = False

            # draw grid
            for row in range(9):
                for col in range(9):
                    rect = pygame.draw.rect(
                        self.display,
                        (255, 255, 255),
                        (col * self.rect_width, row * self.rect_height, self.rect_width - 2, self.rect_height - 2),
                        border_radius=4
                    )

                    value = self.grid[row][col]
                    if value != " ":
                        text_surface = self.font.render(str(value), True, (0, 0, 0))
                        text_rect = text_surface.get_rect(center=rect.center)
                        self.display.blit(text_surface, text_rect)

            enter_surface = self.font.render(str("PRESS SPACE To submit and S to solve"), True, (255, 255, 255))
            enter_rect = text_surface.get_rect(center=(150, 420))

            label_surface = self.font.render(str(self.label), True, (255, 255, 255))
            label_rect = text_surface.get_rect(center=(220, 455))

            # blit and update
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
