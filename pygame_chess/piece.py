import pygame
import os
import sys

class Piece(pygame.sprite.Sprite):
    def __init__(self, game, image, xpos, ypos, color, p_type):
        super().__init__() 

        self.image = image
        self.game = game
        self.rect = pygame.rect.FRect(
            xpos,
            ypos,
            self.game.tile_size,
            self.game.tile_size
        )
        self.color = color

        self.pos = (int(xpos) // self.game.tile_size, int(ypos) // self.game.tile_size)
        
        self.piece_type = p_type
        self.made_first_move = False

    def get_possible_moves(self):
        attack_moves = self.get_attack_moves()
        legal_moves = []
        for move in attack_moves:
            if not self.game.move_results_in_check(self, move):
                legal_moves.append(move)
        return legal_moves

    def get_attack_moves(self):
        all_moves = self.game.all_pos
        pos_moves = []
        
        match self.piece_type:
            case "Pawn":
                direction = 1 if self.color == "Black" else -1

                move = (self.pos[0], self.pos[1] + direction)
                if move in all_moves and not self.game.tiles[move[1]][move[0]].has_piece:
                    pos_moves.append(move)
                    if not self.made_first_move:
                        move = (self.pos[0], self.pos[1] + 2 * direction)
                        if move in all_moves and not self.game.tiles[move[1]][move[0]].has_piece:
                            pos_moves.append(move)
                kill_moves = [(move[0] + 1, move[1]), (move[0] - 1, move[1])]

                for km in kill_moves:
                    kx, ky = km
                    if 0 <= kx < 8 and 0 <= ky < 8:

                        target = self.game.piece_at_pos((kx, ky))
                        if target and target.color != self.color:
                            pos_moves.append((kx, ky))
            case "Rook":

                pos_moves = self.rook_moves()


            case "Bishop":
                pos_moves = self.bishop_moves()

            case "Knight":
                moves = [(self.pos[0] + 2, self.pos[1] + 1), (self.pos[0] + 2, self.pos[1] - 1),
                         (self.pos[0] - 2, self.pos[1] + 1), (self.pos[0] - 2, self.pos[1] - 1),
                         (self.pos[0] + 1, self.pos[1] + 2), (self.pos[0] - 1, self.pos[1] + 2),
                         (self.pos[0] + 1, self.pos[1] - 2), (self.pos[0] - 1, self.pos[1] - 2)]

                for move in moves:
                    if move in all_moves:
                        x, y = move
                        tile = self.game.tiles[y][x]
                        if tile.has_piece:
                            target = self.game.piece_at_pos((x, y))
                            if target and target.color == self.color:
                                continue
                        
                        pos_moves.append(move)
            
            case "Queen":
                straight_moves = self.rook_moves()
                diagonal_moves = self.bishop_moves()

                pos_moves = straight_moves + diagonal_moves
                
            
            case "King":
                moves = [(self.pos[0] + 1, self.pos[1]), (self.pos[0] - 1, self.pos[1]),
                         (self.pos[0], self.pos[1] + 1), (self.pos[0], self.pos[1] - 1),
                         (self.pos[0] + 1, self.pos[1] + 1), (self.pos[0] + 1, self.pos[1] - 1),
                         (self.pos[0] - 1, self.pos[1] + 1), (self.pos[0] - 1, self.pos[1] - 1)]

                for move in moves:
                    if move in all_moves:
                        x, y = move
                        tile = self.game.tiles[y][x]
                        if tile.has_piece:
                            target = self.game.piece_at_pos((x, y))
                            if target and target.color == self.color:
                                continue
                        
                        pos_moves.append(move)

            case _:
                print("Error in Piece Initialization, Give it p_type")


        return pos_moves

    def rook_moves(self):
        pos_moves = []
        x, y = self.pos
        directions = [
            (0, 1),
            (0, -1),
            (1, 0),
            (-1, 0)
        ]

        for dx, dy in directions:
            cx, cy = x + dx, y + dy

            while 0 <= cx < 8 and 0 <= cy < 8:
                tile = self.game.tiles[cy][cx]

                if tile.has_piece:

                    piece = self.game.piece_at_pos((cx, cy))

                    if piece and piece.color == self.color:
                        break
                    
                    pos_moves.append((cx, cy))
                    break

                pos_moves.append((cx, cy))

                cx += dx
                cy += dy

        return pos_moves

    def bishop_moves(self):
        pos_moves = []
        x, y = self.pos
        directions = [
            (1, 1),
            (1, -1),
            (-1, 1),
            (-1, -1)
        ]

        for dx, dy in directions:
            cx, cy = x + dx, y + dy

            while 0 <= cx < 8 and 0 <= cy < 8:
                tile = self.game.tiles[cy][cx]

                if tile.has_piece:

                    piece = self.game.piece_at_pos((cx, cy))

                    if piece and piece.color == self.color:
                        break
                    
                    pos_moves.append((cx, cy))
                    break

                pos_moves.append((cx, cy))

                cx += dx
                cy += dy

        return pos_moves

 


    def move(self, tile_pos):
        old_x, old_y = self.pos
        self.game.tiles[old_y][old_x].has_piece = False

        possible_moves = self.get_possible_moves()
        print(possible_moves)

        if tile_pos in possible_moves:
            x, y = tile_pos
            tile = self.game.tiles[y][x]
            if tile.has_piece:
                target = self.game.piece_at_pos((x, y))
                if target and target.color != self.color:
                    self.game.pieces.remove(target)
                    del target
            self.rect.left = tile_pos[0] * self.game.tile_size
            self.rect.top = tile_pos[1] * self.game.tile_size
            self.pos = tile_pos

            new_x, new_y = tile_pos
            self.game.tiles[new_y][new_x].has_piece = True
            self.game.draw_board()
            self.game.piece_selected = False
            self.game.selected_piece = None
            self.made_first_move = True
        else:
            for piece in self.game.pieces:
                if tile_pos == piece.pos:
                    self.game.selected_piece = piece
        

    def draw(self, surface):
        surface.blit(self.image, self.rect)