#!/bin/env python3
#from msvcrt import getch;
from sys import stdin
def no_work(text:str): raise SyntaxError(text)
def run_brain(text:str, tape_len:int=4096, commands:str="", running:bool=False, ic:int=0, ptr:int=0, icv:int=1, brace_map:dict={}):
    while ((ic < len(commands)) if running else ([[(commands := "".join(char for char in text if char in "->.,|[]")), (running := True), (stack := []), (tape := [0] * tape_len)], [stack.append(pos) if char == '[' else (no_work("unmatched ] on char " + str(pos)) if not stack else (brace_map.update({pos:stack.pop()}), brace_map.update({brace_map[pos]:pos}))) if char == ']' else None for pos, char in enumerate(commands)], no_work("unclosed [ on char " + str(stack[-1])) if stack else None])): [(ch := commands[ic]), ((tape.insert(ptr, (tape.pop(ptr) - 1) % 256), (ptr := (ptr - 1)%tape_len)) if (ch == '-') else (ptr := ptr + 1) if (ch == '>') else print(chr(tape[ptr]), end="") if (ch == '.') else (tape.pop(ptr), tape.insert(ptr, (ord(ch_in) if (ch_in := stdin.read(1)) else 0))) if (ch == ',') else (icv := -icv) if (ch == '|') else (ic := brace_map[ic]) if (ch in "[]" and ((ch == '[') ^ (tape[ptr] != 0))) else None), (ic := ic + icv)]
run_brain((file := (lambda f: open(f,"r").read()))(file_name:=input("file name: ")))
