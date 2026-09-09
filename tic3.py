#!/bin/env python3

import random

RED='\033[91m'
GREEN='\033[32m'
BLUE='\033[94m'
ORANGE='\033[33m'
YELLOW='\033[93m'
CYAN='\033[36m'
MAGENTA='\033[35m'
PINK='\033[95m'
GREY='\033[90m'
END='\033[0m'
CLEAR='\033[1;1H\033[2J'

d = "d"
x = "x"
o = "o"
D = f"{GREY}d{END}"
X = f"{RED}x{END}"
O = f"{BLUE}o{END}"
board = [str(i+1) for i in range(9)]
format = {
    x:X,
    o:O,
    d:D,
    "n":"no-one"
}
lines = {
    0:[1,3,4],
    1:[3],
    2:[2,3],
    3:[1],
    6:[1]
}
lines2 = {
    0:[1,4,5],
    1:[1,4,5],
    2:[3,4],
    3:[3,4],
    4:[1,4,5],
    5:[1,4,5],
    6:[3,4],
    7:[3,4],
    8:[1],
    9:[1],
    12:[1],
    13:[1]
}
preset = [9,3,f"{GREY}-+-+-{END}",1,9,8,1]
preset2 = [16,4,f"{GREY}--+--+--+--{END}",2,16,15,2]

#print(f"{RED}Hello {BLUE}World{END}")

def printBoard():
    for i in range(0,preset[0],preset[1]):
        if i != 0:
            print(preset[2])
        output = ""
        for ii in range(preset[1]):
            if ii != 0:
                output += f"{GREY}|{END}"
            b = board[i+ii]
            if len(format.get(b,b)) != 2 and preset[3] == 2:
                output += " "+format.get(b,b)
            else:
                output += format.get(b,b)
        print(output)
    print()

def checkWin():
    for pos,deltas in lines.items():
        for dp in deltas:
            tokens = board[pos] + board[pos+dp] + board[pos+2*dp]
            if tokens == x+x+x:
                return x
            if tokens == o+o+o:
                return o
    if count(board,x)+count(board,o) == preset[4]:
        return "d"
    return "n"

def playerPick(token):
    while True:
        pos = int(input("select move: ")) - 1
        if pos < 0 or pos > preset[5]:
            print("Aaaaaaaaaaaaaaaaaaaaaaaaargh incorect number")
            continue
        if board[pos] in "xo":
            print("Space already taken, pick again")
            continue
        break
    board[pos] = token

def botPick(pos,token):
    print(f"{format[token]}: {GREEN}I'm going for {pos}{END}")
    board[pos] = token

def count(haystack,needle):
    cnt = 0
    for ch in haystack:
        if ch == needle:
            cnt += 1
    return cnt

def getSpaces(spaces:list) -> list:
    return [board[i] for i in spaces]

def bot(turn,pl,op):
    # Look for a winning line
    for pos,deltas in lines.items():
        for dp in deltas:
            tokens = getSpaces([pos,pos+dp,pos+2*dp])
            if count(tokens,pl) == 2:
                for i in range(3):
                    if tokens[i] not in "xo":
                        botPick(pos+i*dp,pl)
                        return
    # Check if we need to block
    for pos,deltas in lines.items():
        for dp in deltas:
            tokens = getSpaces([pos,pos+dp,pos+2*dp])
            if count(tokens,op) == 2:
                for i in range(3):
                    if tokens[i] not in "xo":
                        botPick(pos+i*dp,pl)
                        return 
    if preset[6] == 1:
        if turn == 1:
            corners = [0,2,6,8]
            if board[4] == op:
                botPick(corners[random.randrange(4)],pl)
                return
            if op not in board[4] and op in board:
                botPick(4,pl)
                return
    while True:
        move = random.randint(0,preset[5])
        if board[move] not in "xo":
            break
    botPick(move,pl)
    return

def playGame():
    turn = 0
    while True:
        turn += 1

        if mode != "0":
            playerPick(x)
        else:
            bot(turn,x,o)
        if checkWin() != "n":
            return checkWin()
        if mode != "0":
            printBoard()
        
        if mode != "2":
            bot(turn,o,x)
        else:
            playerPick(o)
        if checkWin() != "n":
            return checkWin()
        if mode != "0":
            printBoard()

winner = "n"

mode = input("0,1 or 2-players mode? 0/1/2: ")
if mode != "0":
    if input("normal mode? y/n: ") == "n":
        preset = preset2
        board = [str(i+1) for i in range(preset[0])]

wins = [0,0,0,0]
round = 0

while round < 100:
    board = [str(i+1) for i in range(preset[0])]
    round += 1

    if mode != "0":
        printBoard()
    else:
        print(f"round {round}")
        print("FIGHT!")
    
    winner = playGame()
    printBoard()

    if winner == "d":
        print("Draw")
        print("-"*20)
        if mode != "0":
            break
    else:
        print(format[winner]+" wins")
        print("-"*20)
        if mode != "0":
            break
    
    if winner == "x":
        wins[0] += 1
    elif winner == "o":
        wins[1] += 1
    elif winner == "d":
        wins[2] += 1
    else:
        wins[3] += 1

if mode == "0":
    print(f"{X} wins: {wins[0]}")
    print(f"{O} wins: {wins[1]}")
    print(f"{MAGENTA}draws{END}: {wins[2]}")
    print(f"{GREY}else{END}: {wins[3]}")

#print(CLEAR)
#print(f"{RED}H{ORANGE}I{YELLOW} T{GREEN}H{BLUE}E{MAGENTA}R{PINK}E{END}")
