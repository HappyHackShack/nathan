#!/bin/env python3

from tkinter import Tk, Canvas
from time import sleep

board_s = 8
render_s = 100
padxy1 = render_s*1/10
padxy2 = render_s*9/10
W = render_s*board_s
H = render_s*board_s
bg = "#007700"
fg = "#111111"
c0 = "#dddddd"
c1 = "#222222"
c2 = "#00ff00"
c3 = "#ff0000"
window = None
canvas = None
cursor_tag = "player_cursor"

board:list[list[tuple[bool,bool]]] = [[(False,False) for _ in range(board_s)]for _ in range(board_s)]
board[3][3] = (True,False)
board[4][3] = (True,True)
board[3][4] = (True,True)
board[4][4] = (True,False)

your_turn:bool = True
your_col:bool  = True
op_col:bool    = not your_col
game_on:bool   = True

def clamp_screen(val:float) -> int:
    return int(max(0, min(val//render_s, board_s-1)))

def circle(x:float,y:float) -> list[float,float,float,float]:
    return [
        x*render_s+padxy1,
        y*render_s+padxy1,
        x*render_s+padxy2,
        y*render_s+padxy2,]

def draw_board():
    canvas.delete("all")
    for i in range(1,board_s):
        canvas.create_line(0, render_s*i, W, render_s*i, fill=fg, width=2)
        canvas.create_line(render_s*i, 0, render_s*i, H, fill=fg, width=2)
    for x in range(board_s):
        for y in range(board_s):
            if (cell := board[x][y])[0]: canvas.create_oval(
                circle(x,y),
                fill=globals()[f"c{int(cell[1])}"])
    canvas.update()

def draw_cursor(event) -> None:
    canvas.delete(cursor_tag)
    if not your_turn:
        return
    xy = (clamp_screen(event.x), clamp_screen(event.y))
    if legal_move(your_col,xy):
        canvas.create_oval(circle(xy[0],xy[1]), fill=c2, tags=cursor_tag)
    else:
        canvas.create_oval(circle(xy[0],xy[1]), fill=c3, tags=cursor_tag)
    canvas.update()

def end_game():
    global game_on
    game_on = False
    quit()
    white = sum(True if board[x][y] == (True, False) else False for y in range(board_s) for x in range(board_s))
    black = sum(True if board[x][y] == (True, True) else False for y in range(board_s) for x in range(board_s))
    if white > black:
        print("white wins")
    elif black > white:
        print("black wins")
    else:
        print("draw")

def al_move(col:bool) -> None:
    global your_turn
    best_move = None
    best_score = 0
    for move in legal_moves(col):
        if (score := len(captured(col, move))) > best_score:
            best_move = move
            best_score = score
    if best_move:
        sleep(1)
        place(col, best_move)
    if not legal_moves(your_col):
        if not best_move:
            sleep(2)
            end_game()
            return
        al_move(col)
    else:
        your_turn = True

def captured(col:bool, xy:tuple[int,int]) -> list[tuple[int,int]]:
    peices = []
    if board[xy[0]][xy[1]][0]:
        return peices
    for bx in [-1,0,1]:
        for by in [-1,0,1]:
            buffer = []
            for dist in range(1,board_s):
                if bx==0 and by==0:
                    continue
                x = bx*dist+xy[0]
                if x<0 or x>=board_s:
                    continue
                y = by*dist+xy[1]
                if y<0 or y>=board_s:
                    continue
                if board[x][y][0] != True:
                    break
                if board[x][y][1] != col:
                    buffer.append((x,y))
                elif buffer:
                    for peice in buffer:
                        peices.append(peice)
                    break
                else:
                    break
    return peices

def legal_moves(col:bool) -> list[tuple[int,int]]:
    moves = []
    for x in range(board_s):
        for y in range(board_s):
            if board[x][y][0]:
                continue

            spaces = [(bx,by) for bx in side(x) for by in side(y) if
                (bx!=x or by!=y) and
                (board[bx][by] == (True, not col))]
            if not spaces:
                continue

            captures = captured(col,(x,y))
            if not captures:
                continue

            moves.append((x,y))
    return moves

def legal_move(col:bool, xy:tuple[int,int]) -> bool:
    return bool(captured(col, xy))

def side(num:int, scale:int=1) -> list[int]:
    return [n for n in [num-scale,num,num+scale] if (0<=n<board_s)]

def place(col:bool, xy:tuple) -> None:
    for peice in captured(col, xy):
        x,y = peice[0],peice[1]
        board[x][y] = (True, col)
    board[xy[0]][xy[1]] = (True, col)
    draw_board()

def click(event) -> None:
    global your_turn
    if not your_turn:
        return
    x, y = clamp_screen(event.x), clamp_screen(event.y)
    if not legal_move(your_col, (x,y)):
        return
    your_turn = False
    place(your_col, (x,y))
    draw_board()
    al_move(op_col)

def quit(event=None) -> None:
    canvas.destroy()
    window.destroy()

def bind_inputs() -> None:
    window.bind("<Escape>", quit)
    window.bind("<Motion>", draw_cursor)
    window.bind("<Button-1>", click)

def initialize() -> tuple[Canvas,Tk]:
    window = Tk()
    window.title('nathan game')
    canvas = Canvas(window, width=W, height=H, bg=bg)
    canvas.pack()
    return canvas, window

def main():
    global window, canvas
    canvas, window = initialize()
    bind_inputs()
    draw_board()
    window.mainloop()

if __name__ == "__main__":
    main()
