#!/bin/env python3

import copy

class ChessBoard:
    def __init__(self):
        self.reset_board()

    def reset_board(self):
        self.grid = [[None for _ in range(8)] for _ in range(8)]
        self.turn = 'w'
        self.selected_piece = None 
        self.move_history = [] 

        self.king_moved = {'w': False, 'b': False}
        self.rook_moved = {
            'w': {'left': False, 'right': False},
            'b': {'left': False, 'right': False}
        }
        self.en_passant_target = None 

        back_row = ['r', 'n', 'b', 'q', 'k', 'b', 'n', 'r']
        for col in range(8):
            self.grid[0][col] = (back_row[col], 'b')
            self.grid[1][col] = ('p', 'b')
            self.grid[6][col] = ('p', 'w')
            self.grid[7][col] = (back_row[col], 'w')

    def get_piece(self, row, col):
        return self.grid[row][col]

    def find_king(self, color, custom_grid=None):
        target_grid = custom_grid if custom_grid else self.grid
        for r in range(8):
            for c in range(8):
                piece = target_grid[r][c]
                if piece == ('k', color):
                    return (r, c)
        return None

    def is_square_attacked(self, target_square, attacker_color, custom_grid=None):
        target_grid = custom_grid if custom_grid else self.grid
        tr, tc = target_square

        for r in range(8):
            for c in range(8):
                piece = target_grid[r][c]
                if piece and piece[1] == attacker_color:
                    if self._base_move_check((r, c), (tr, tc), target_grid, check_castling=False):
                        return True
        return False

    def is_in_check(self, color, custom_grid=None):
        king_pos = self.find_king(color, custom_grid)
        if not king_pos:
            return False
        enemy_color = 'b' if color == 'w' else 'w'
        return self.is_square_attacked(king_pos, enemy_color, custom_grid)

    def _base_move_check(self, start, end, grid, check_castling=True):
        start_row, start_col = start
        end_row, end_col = end

        piece = grid[start_row][start_col]
        if not piece:
            return False

        ptype, color = piece
        target = grid[end_row][end_col]
        dr = end_row - start_row
        dc = end_col - start_col

        if ptype == 'p':
            direction = -1 if color == 'w' else 1
            start_row_pawn = 6 if color == 'w' else 1
            
            if dc == 0 and dr == direction and not target:
                return True
            if dc == 0 and dr == 2 * direction and start_row == start_row_pawn:
                if not grid[start_row + direction][start_col] and not target:
                    return True
            if abs(dc) == 1 and dr == direction and target and target[1] != color:
                return True
            if abs(dc) == 1 and dr == direction and (end_row, end_col) == self.en_passant_target:
                return True
            return False

        elif ptype == 'r':
            if dr != 0 and dc != 0: return False
            return self._is_path_clear(start, end, grid)

        elif ptype == 'n':
            return (abs(dr), abs(dc)) in [(1, 2), (2, 1)]

        elif ptype == 'b':
            if abs(dr) != abs(dc): return False
            return self._is_path_clear(start, end, grid)

        elif ptype == 'q':
            if dr != 0 and dc != 0 and abs(dr) != abs(dc): return False
            return self._is_path_clear(start, end, grid)

        elif ptype == 'k':
            if abs(dr) <= 1 and abs(dc) <= 1:
                return True
            
            if check_castling and dr == 0 and abs(dc) == 2:
                if self.king_moved[color] or self.is_in_check(color, grid):
                    return False
                
                if dc == 2: # Kingside
                    if self.rook_moved[color]['right']: return False
                    if grid[start_row][5] is not None or grid[start_row][6] is not None: return False
                    if self.is_square_attacked((start_row, 5), 'b' if color == 'w' else 'w', grid): return False
                    return True
                elif dc == -2: # Queenside
                    if self.rook_moved[color]['left']: return False
                    if grid[start_row][1] is not None or grid[start_row][2] is not None or grid[start_row][3] is not None: return False
                    if self.is_square_attacked((start_row, 3), 'b' if color == 'w' else 'w', grid): return False
                    return True
            return False
        return False

    def _is_path_clear(self, start, end, grid):
        sr, sc = start
        er, ec = end
        step_r = 0 if sr == er else (1 if er > sr else -1)
        step_c = 0 if sc == ec else (1 if ec > sc else -1)
        
        r, c = sr + step_r, sc + step_c
        while (r, c) != (er, ec):
            if grid[r][c] is not None:
                return False
            r += step_r
            c += step_c
        return True

    def is_valid_move(self, start, end):
        sr, sc = start
        er, ec = end

        piece = self.grid[sr][sc]
        if not piece or piece[1] != self.turn:
            return False

        target = self.grid[er][ec]
        if target and target[1] == self.turn:
            return False

        if not self._base_move_check(start, end, self.grid):
            return False

        temp_grid = copy.deepcopy(self.grid)
        if piece[0] == 'p' and (er, ec) == self.en_passant_target:
            temp_grid[sr][ec] = None
            
        temp_grid[er][ec] = temp_grid[sr][sc]
        temp_grid[sr][sc] = None

        if self.is_in_check(self.turn, temp_grid):
            return False

        return True

    def get_all_legal_moves(self, color):
        moves = []
        for r in range(8):
            for c in range(8):
                piece = self.grid[r][c]
                if piece and piece[1] == color:
                    for tr in range(8):
                        for tc in range(8):
                            if self.is_valid_move((r, c), (tr, tc)):
                                moves.append(((r, c), (tr, tc)))
        return moves

    def check_game_over_status(self):
        legal_moves = self.get_all_legal_moves(self.turn)
        if len(legal_moves) == 0:
            if self.is_in_check(self.turn):
                return "checkmate"
            else:
                return "stalemate"
        return None

    def make_move(self, start, end):
        if self.is_valid_move(start, end):
            sr, sc = start
            er, ec = end
            piece = self.grid[sr][sc]
            ptype, color = piece

            if ptype == 'p' and (er, ec) == self.en_passant_target:
                self.grid[sr][ec] = None

            if ptype == 'k' and abs(ec - sc) == 2:
                if ec - sc == 2:
                    self.grid[sr][5] = self.grid[sr][7]
                    self.grid[sr][7] = None
                elif ec - sc == -2:
                    self.grid[sr][3] = self.grid[sr][0]
                    self.grid[sr][0] = None

            self.grid[er][ec] = self.grid[sr][sc]
            self.grid[sr][sc] = None

            if ptype == 'p' and (er == 0 or er == 7):
                self.grid[er][ec] = ('q', color)

            if ptype == 'k':
                self.king_moved[color] = True
            if ptype == 'r':
                if sr == (7 if color == 'w' else 0):
                    if sc == 0: self.rook_moved[color]['left'] = True
                    if sc == 7: self.rook_moved[color]['right'] = True

            if ptype == 'p' and abs(er - sr) == 2:
                self.en_passant_target = (sr + (1 if er > sr else -1), sc)
            else:
                self.en_passant_target = None

            self.move_history.append((start, end))
            self.turn = 'b' if self.turn == 'w' else 'w'
            return True
        return False
