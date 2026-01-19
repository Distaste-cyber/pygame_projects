import pygame
import sys
import os
from piece import Piece

class Tile:
    def __init__(self, tile_size, color, xpos, ypos):
        self.rect = pygame.rect.FRect(xpos * tile_size, ypos * tile_size, tile_size, tile_size)
        self.color = color
        self.has_piece = False
        self.pos = (xpos, ypos)
        self.HIGHLIGHT_COLOR = (103, 157, 245)

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect)

    def draw_circle(self, surface):
        pygame.draw.circle(surface, self.HIGHLIGHT_COLOR, self.rect.center, 6)



class ChessGame:
    def __init__(self, tile_size):
        pygame.init()
        self.tile_size = tile_size
        self.screen = pygame.display.set_mode((640, 640))
        self.board_width = 128
        self.board_height = 128
        self.display = pygame.Surface((160, 160), pygame.SRCALPHA)
        self.board = pygame.Surface((self.board_width, self.board_height))
        self.board_dimensions = self.board_width // self.tile_size
        self.is_running = True
        self.LIGHT_BROWN = (196, 164, 132)
        self.WHITE = (255, 255, 255)
        self.BLACK = (0, 0, 0)
        self.RENDER_SCALE = 4
        self.clock = pygame.time.Clock()
        self.images = { "Black_Pawn" : pygame.image.load(os.path.join("tiles", "Black_pieces_tile_0.png")).convert_alpha(),
                        "Black_Knight" : pygame.image.load(os.path.join("tiles", "Black_pieces_tile_1.png")).convert_alpha(),
                        "Black_Rook" : pygame.image.load(os.path.join("tiles", "Black_pieces_tile_2.png")).convert_alpha(),
                        "Black_Bishop" : pygame.image.load(os.path.join("tiles", "Black_pieces_tile_3.png")).convert_alpha(),
                        "Black_Queen" : pygame.image.load(os.path.join("tiles", "Black_pieces_tile_4.png")).convert_alpha(),
                        "Black_King" : pygame.image.load(os.path.join("tiles", "Black_pieces_tile_5.png")).convert_alpha(),
                        "White_Pawn" : pygame.image.load(os.path.join("tiles", "White_pieces_tile_0.png")).convert_alpha(),
                        "White_Knight" : pygame.image.load(os.path.join("tiles", "White_pieces_tile_1.png")).convert_alpha(),
                        "White_Rook" : pygame.image.load(os.path.join("tiles", "White_pieces_tile_2.png")).convert_alpha(),
                        "White_Bishop" : pygame.image.load(os.path.join("tiles", "White_pieces_tile_3.png")).convert_alpha(),
                        "White_Queen" : pygame.image.load(os.path.join("tiles", "White_pieces_tile_4.png")).convert_alpha(),
                        "White_King" : pygame.image.load(os.path.join("tiles", "White_pieces_tile_5.png")).convert_alpha(),
                        }

        self.piece_scores = {
            'King' : 20000,
            'Queen' : 900,
            'Rook': 500,
            'Bishop': 330,
            'Knight': 320,
            'Pawn': 100
        }

        self.tiles = []
        self.pieces = []
        self.piece_selected = False
        self.selected_piece = None
        self.all_pos = []
        self.turn = "White"
        for y in range(self.board_dimensions):
            for x in range(self.board_dimensions):
                self.all_pos.append((x, y))


        for y in range(self.board_dimensions):
            tile_row = []
            for x in range(self.board_dimensions):
                color = ()
                if ( (x + y) % 2) == 0:
                    color = self.WHITE
                else:
                    color = self.BLACK
        
                tile = Tile(self.tile_size, color, x, y)
                tile_row.append(tile)
            self.tiles.append(tile_row)

        self.populate_board()

    def change_turns(self):
        self.turn = "Black" if self.turn == "White" else "White"

    def is_there_piece(self, tile_pos):
        return self.tiles[tile_pos[1]][tile_pos[0]].has_piece

    def piece_at_pos(self, tile_pos):
        for piece in self.pieces:
            if piece.pos == tile_pos:
                return piece

    def find_king(self, color):
        for piece in self.pieces:
            if piece.piece_type == "King" and piece.color == color:
                return piece.pos
        return None

    def is_square_attacked(self, square, by_color):
        for piece in self.pieces:
            if piece.color != by_color:
                continue

            moves = piece.get_attack_moves()
            if square in moves:
                return True
        return False

    def opposite_color(self, color):
        return "White" if color == "Black" else "Black"

    def is_king_in_check(self, color):
        king_pos = self.find_king(color)

        return self.is_square_attacked(king_pos, by_color=self.opposite_color(color))

    def simulate_move(self, piece, new_pos):
        old_pos = piece.pos
        captured_piece = self.piece_at_pos(new_pos)

        old_x, old_y = old_pos
        new_x, new_y = new_pos
        self.tiles[old_y][old_x].has_piece = False
        if captured_piece:
            self.pieces.remove(captured_piece)
            self.tiles[new_y][new_x].has_piece = False
        piece.pos = new_pos

        piece.rect.topleft = (
            new_x * self.tile_size,
            new_y * self.tile_size
        )

        self.tiles[new_y][new_x].has_piece = True
        
        return old_pos, captured_piece

    def move_results_in_check(self, piece, move):
        old_pos, captured_piece = self.simulate_move(piece, move)
        is_check = self.is_king_in_check(piece.color)
        self.undo_move(piece, old_pos, captured_piece)
        return is_check

    
    def undo_move(self, piece, old_pos, captured_piece):
        new_x, new_y = piece.pos
        old_x, old_y = old_pos

        self.tiles[new_y][new_x].has_piece = False

        if captured_piece:
            self.pieces.append(captured_piece)
            cx, cy = captured_piece.pos
            self.tiles[cy][cx].has_piece = True

        piece.pos = old_pos
        piece.rect.topleft = (
            old_x * self.tile_size,
            old_y * self.tile_size
        )
        self.tiles[old_y][old_x].has_piece = True


    def get_legal_moves(self, piece):

        legal = []
        moves = piece.get_possible_moves()

        for move in moves:
            old_pos, captured_piece = self.simulate_move(piece, move)
        
            if not self.is_king_in_check(piece.color):
                legal.append(move)

            self.undo_move(piece, old_pos, captured_piece)
        return legal

    def detect_checkmate(self, color):

        if not self.is_king_in_check(color):
            return False

        for piece in self.pieces:
            if piece.color != color:
                continue

            legal_moves = self.get_legal_moves(piece)

            if len(legal_moves) > 0:
                return False

        return True

    def detect_stalemate(self, color):

        if self.is_king_in_check(color):
            return False

        for piece in self.pieces:
            if piece.color != color:
                continue

            legal_moves = self.get_legal_moves(piece)

            if len(legal_moves) > 0:
                return False

        return True

    def simple_ai_scoring(self, color):
        best_score = -10**9
        best_move = None

        for piece in self.pieces:
            if piece.color != color:
                continue
            legal_moves = self.get_legal_moves(piece)
            for move in legal_moves:
                score = 0
                if self.is_there_piece(move):
                    captured = self.piece_at_pos(move)
                    score += self.piece_scores[captured.piece_type]

                if self.move_results_in_check(piece, move):
                    score += 200

                if self.is_square_attacked(move, self.opposite_color(piece.color)):
                    score -= 50

                if score > best_score:
                    best_score = score
                    best_move = (piece, move)

        piece, move = best_move
        piece.move(move)

    def get_mouse_pos(self):
        mpos = pygame.mouse.get_pos()

        mpos = ((mpos[0] / self.RENDER_SCALE) - 16, (mpos[1] / self.RENDER_SCALE) - 16)

        mpos = list(mpos)

        for i in range(2):
            if mpos[i] >= 128:
                mpos[i] = 127
            if mpos[i] < 0:
                mpos[i] = 0 
        tile_pos = (int(mpos[0]) // self.tile_size, int(mpos[1]) // self.tile_size)

        return tuple(tile_pos)

                



    def draw_board(self, moves=[]):
        self.board.fill((0,0,0))  # clear

        for row in self.tiles:
            for tile in row:
                tile.draw(self.board)



        for piece in self.pieces:
            piece.draw(self.board)

    def draw_circle(self, moves=[]):
        for move in moves:
            x, y = move
            self.tiles[y][x].draw_circle(self.board)



    def select_piece(self, tile_pos):
        selected_piece = self.piece_at_pos(tile_pos)

        if selected_piece.color == self.turn:
            return selected_piece
        else:
            print("Please select your own piece")
            return None


    def populate_board(self):

        self.pieces = []

        for y in range(self.board_dimensions):
            for x in range(self.board_dimensions):
                match y:
                    case 0:
                        match x:
                            case 0:
                                piece = Piece(self, self.images["Black_Rook"], self.tiles[y][x].rect.left, self.tiles[y][x].rect.top, color="Black", p_type="Rook")
                                self.pieces.append(piece)
                                self.tiles[y][x].has_piece = True
                            case 7:
                                piece = Piece(self, self.images["Black_Rook"], self.tiles[y][x].rect.left, self.tiles[y][x].rect.top, color="Black", p_type="Rook")
                                self.pieces.append(piece)
                                self.tiles[y][x].has_piece = True
                            case 1:
                                piece = Piece(self, self.images["Black_Knight"], self.tiles[y][x].rect.left, self.tiles[y][x].rect.top, color="Black", p_type="Knight")
                                self.pieces.append(piece)
                                self.tiles[y][x].has_piece = True
                            case 6:
                                piece = Piece(self, self.images["Black_Knight"], self.tiles[y][x].rect.left, self.tiles[y][x].rect.top, color="Black", p_type="Knight")
                                self.pieces.append(piece)
                                self.tiles[y][x].has_piece = True
                            case 2:
                                piece = Piece(self, self.images["Black_Bishop"], self.tiles[y][x].rect.left, self.tiles[y][x].rect.top, color="Black", p_type="Bishop")
                                self.pieces.append(piece)
                                self.tiles[y][x].has_piece = True
                            case 5:
                                piece = Piece(self, self.images["Black_Bishop"], self.tiles[y][x].rect.left, self.tiles[y][x].rect.top, color="Black", p_type="Bishop")
                                self.pieces.append(piece)
                                self.tiles[y][x].has_piece = True
                            case 3:
                                piece = Piece(self, self.images["Black_Queen"], self.tiles[y][x].rect.left, self.tiles[y][x].rect.top, color="Black", p_type="Queen")
                                self.pieces.append(piece)
                                self.tiles[y][x].has_piece = True
                            case 4:
                                piece = Piece(self, self.images["Black_King"], self.tiles[y][x].rect.left, self.tiles[y][x].rect.top, color="Black", p_type="King")
                                self.pieces.append(piece)
                                self.tiles[y][x].has_piece = True
                            case _:
                                print("None")
                    
                    case 1:
                        if x == 0:
                            for tile in self.tiles[1]:
                                piece =  Piece(self, self.images["Black_Pawn"], tile.rect.left, tile.rect.top, color="Black", p_type="Pawn",)
                                self.pieces.append(piece)
                                tile.has_piece = True

                    case 6:
                        if x == 0:
                            for tile in self.tiles[6]:
                                piece =  Piece(self, self.images["White_Pawn"], tile.rect.left, tile.rect.top, color="White", p_type="Pawn")
                                self.pieces.append(piece)
                                tile.has_piece = True

                    case 7:
                        match x:
                            case 0:
                                piece = Piece(self, self.images["White_Rook"], self.tiles[y][x].rect.left, self.tiles[y][x].rect.top, color="White", p_type="Rook")
                                self.pieces.append(piece)
                                self.tiles[y][x].has_piece = True
                            case 7:
                                piece = Piece(self, self.images["White_Rook"], self.tiles[y][x].rect.left, self.tiles[y][x].rect.top, color="White", p_type="Rook")
                                self.pieces.append(piece)
                                self.tiles[y][x].has_piece = True
                            case 1:
                                piece = Piece(self, self.images["White_Knight"], self.tiles[y][x].rect.left, self.tiles[y][x].rect.top, color="White", p_type="Knight")
                                self.pieces.append(piece)
                                self.tiles[y][x].has_piece = True
                            case 6:
                                piece = Piece(self, self.images["White_Knight"], self.tiles[y][x].rect.left, self.tiles[y][x].rect.top, color="White", p_type="Knight")
                                self.pieces.append(piece)
                                self.tiles[y][x].has_piece = True
                            case 2:
                                piece = Piece(self, self.images["White_Bishop"], self.tiles[y][x].rect.left, self.tiles[y][x].rect.top, color="White", p_type="Bishop")
                                self.pieces.append(piece)
                                self.tiles[y][x].has_piece = True
                            case 5:
                                piece = Piece(self, self.images["White_Bishop"], self.tiles[y][x].rect.left, self.tiles[y][x].rect.top, color="White", p_type="Bishop")
                                self.pieces.append(piece)
                                self.tiles[y][x].has_piece = True
                            case 3:
                                piece = Piece(self, self.images["White_Queen"], self.tiles[y][x].rect.left, self.tiles[y][x].rect.top, color="White", p_type="Queen")
                                self.pieces.append(piece)
                                self.tiles[y][x].has_piece = True
                            case 4:
                                piece = Piece(self, self.images["White_King"], self.tiles[y][x].rect.left, self.tiles[y][x].rect.top, color="White", p_type="King")
                                self.pieces.append(piece)
                                self.tiles[y][x].has_piece = True
                            case _:
                                print("Null!")
                    case _:
                        print("Null!")

    def run(self):


            
        while self.is_running:
            self.display.fill(self.LIGHT_BROWN)

            

            tile_pos = self.get_mouse_pos()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.is_running = False
                    pygame.quit()
                    sys.exit()
                if (event.type == pygame.MOUSEBUTTONUP):
                    if not self.piece_selected:
                        if event.button == 1:
                            if self.is_there_piece(tile_pos):
                                self.selected_piece = self.select_piece(tile_pos)
                                if self.selected_piece:
                                    self.piece_selected = True
                    else:
                        if event.button == 1:
                            legal_moves = self.get_legal_moves(self.selected_piece)
                            if tile_pos in legal_moves:
                                self.selected_piece.move(tile_pos)
                                if self.detect_checkmate(self.opposite_color(self.turn)):
                                    print(f"{self.turn} Won!")
                                elif self.detect_stalemate(self.opposite_color(self.turn)):
                                    print("The match is in a stalemate")
                                self.change_turns()
                            self.piece_selected =  False
                            self.selected_piece = None
          
            if self.turn == "Black":
                self.simple_ai_scoring(self.turn)
                self.change_turns()
            
            self.draw_board()
            
            if self.piece_selected:
                legal_moves = self.get_legal_moves(self.selected_piece)
                self.draw_circle(legal_moves)

            self.display.blit(self.board, (self.tile_size, self.tile_size))
            self.screen.blit(pygame.transform.scale(self.display, self.screen.get_size()))
            pygame.display.update()
            self.clock.tick(60)


if __name__ == "__main__":
    game = ChessGame(tile_size=16)
    game.run()        
