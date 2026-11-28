#!/bin/env python3

import tkinter as tk
from tkinter import messagebox
from chess_engine import ChessBoard

class ChessGUI:
    UNICODE_PIECES = {
        ('r', 'b'): '♜', ('n', 'b'): '♞', ('b', 'b'): '♝', ('q', 'b'): '♛', ('k', 'b'): '♚', ('p', 'b'): '♟',
        ('r', 'w'): '♖', ('n', 'w'): '♘', ('b', 'w'): '♗', ('q', 'w'): '♕', ('k', 'w'): '♔', ('p', 'w'): '♙'
    }

    def __init__(self, root):
        self.root = root
        self.root.title("Python Master Chess Engine")
        self.root.resizable(False, False)
        
        self.game = ChessBoard()
        self.buttons = [[None for _ in range(8)] for _ in range(8)]
        
        self.create_widgets()
        self.draw_board()

    def create_widgets(self):
        self.status_label = tk.Label(self.root, text="White's Turn", font=("Arial", 14, "bold"), pady=6)
        self.status_label.pack()

        self.board_frame = tk.Frame(self.root, bd=2, relief="solid")
        self.board_frame.pack(padx=10, pady=10)

        for r in range(8):
            for c in range(8):
                bg_color = "#EAD8C0" if (r + c) % 2 == 0 else "#A0522D"
                btn = tk.Button(
                    self.board_frame, 
                    font=("Arial", 28), 
                    width=3, 
                    height=1, 
                    bg=bg_color,
                    activebackground="#FFF8DC",
                    bd=1,
                    relief="flat",
                    command=lambda row=r, col=c: self.handle_click(row, col)
                )
                btn.grid(row=r, column=c)
                self.buttons[r][c] = btn

    def draw_board(self):
        for r in range(8):
            for c in range(8):
                piece = self.game.get_piece(r, c)
                if piece:
                    self.buttons[r][c].config(text=self.UNICODE_PIECES[piece], fg="#1A1A1A" if piece[1] == 'w' else "black")
                else:
                    self.buttons[r][c].config(text="")
                
                default_bg = "#EAD8C0" if (r + c) % 2 == 0 else "#A0522D"
                self.buttons[r][c].config(bg=default_bg)

        for color in ['w', 'b']:
            if self.game.is_in_check(color):
                king_pos = self.game.find_king(color)
                if king_pos is not None:
                    kr, kc = king_pos
                    self.buttons[kr][kc].config(bg="#FF6B6B")

        turn_text = "White's Turn" if self.game.turn == 'w' else "Black's Turn"
        self.status_label.config(text=turn_text)
        self.root.update_idletasks()

    def evaluate_post_move_conditions(self):
        status = self.game.check_game_over_status()
        if status == "checkmate":
            winner = "Black" if self.game.turn == 'w' else "White"
            messagebox.showinfo("Game Over", f"Checkmate! {winner} wins the match.")
            self.game.reset_board()
            self.draw_board()
        elif status == "stalemate":
            messagebox.showinfo("Game Over", "Stalemate! The match ends in a draw.")
            self.game.reset_board()
            self.draw_board()

    def handle_click(self, row, col):
        selected = self.game.selected_piece

        if selected is None:
            piece = self.game.get_piece(row, col)
            if piece and piece[1] == self.game.turn:
                self.game.selected_piece = (row, col)
                self.buttons[row][col].config(bg="#77DD77")
        else:
            if selected == (row, col):
                self.game.selected_piece = None
                self.draw_board()
            else:
                success = self.game.make_move(selected, (row, col))
                self.game.selected_piece = None
                self.draw_board()
                
                if success:
                    self.evaluate_post_move_conditions()
                else:
                    piece = self.game.get_piece(row, col)
                    if piece and piece[1] == self.game.turn:
                        self.game.selected_piece = (row, col)
                        self.buttons[row][col].config(bg="#77DD77")

if __name__ == "__main__":
    main_window = tk.Tk()
    app = ChessGUI(main_window)
    main_window.mainloop()