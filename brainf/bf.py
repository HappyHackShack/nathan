#!/bin/env python3

#from msvcrt import getch;
from sys import stdin
file_name, file, commands, comp_brain = input("file name: "), (lambda f: open(f,"r").read()), "", (lambda text: b_map if [(lambda gb: [gb.update({"commands": "".join(char for char in text if char in "+-><.,[]")}),gb.update({"stack":[]}),gb.update({"b_map":{}})])(globals()),[stack.append(pos) if char == '[' else (no_work("unmatched ] on char "+str(pos)) if not stack  else (b_map.update({pos:stack.pop()}), b_map.update({b_map[pos]:pos}))) if char == ']' else 0 for pos, char in enumerate(commands)] if not stack else no_work("unclosed [ on char "+str(stack[-1]))] else {})

def no_work(text:str): raise SyntaxError(text)

def run_brain(text:str, tape_len:int=4096):
    tape, ptr, ic, brace_map = [0]*tape_len, 0, 0, comp_brain(text)
    while ic < len(commands):[(ch := commands[ic]),(tape.insert(ptr,(tape.pop(ptr)+1)%256) if ch == '+' else tape.insert(ptr,(tape.pop(ptr)-1)%256) if ch == '-' else (ptr := ptr + 1) if (ch == '>' and ptr < tape_len -1) else (ptr := ptr-1) if (ch == '<' and ptr > 0) else print(chr(tape[ptr]),end="") if ch == '.' else [tape.pop(ptr),tape.insert(ptr,(ord(ch_in := stdin.read(1)) if ch_in else 0))] if ch == ',' else (ic := brace_map[ic]) if (ch in "[]" and ((ch == '[') ^ (1 if tape[ptr] != 0 else 0))) else 0),(ic := ic+1)]

run_brain(file(file_name))
