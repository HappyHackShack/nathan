#!/bin/env python3
#from msvcrt import getch;
from sys import stdin
def no_work(text:str): raise SyntaxError(text)
def run_brain(text:str, tape_len:int=4096, commands:str="hello :)", running:bool=False, ic:int=0, ptr:int=0, brace_map:dict={}):
    while (([[(commands := "".join(char for char in text if char in "+-><.,[]")), (running := True), (stack := []), (tape := [0] * tape_len)], [stack.append(pos) if char == '[' else (no_work("unmatched ] on char " + str(pos)) if not stack else (brace_map.update({pos:stack.pop()}), brace_map.update({brace_map[pos]:pos}))) if char == ']' else None for pos, char in enumerate(commands)], no_work("unclosed [ on char " + str(stack[-1])) if stack else None]) if not running else (ic < len(commands))):
        [(ch := commands[ic]), (tape.insert(ptr, (tape.pop(ptr) + (ch == '+') - (ch == '-')) % 256) if ch in "+-" else (ptr := ptr + (ch == '>') - (ch == '<')) if (ch == '>' and ptr < tape_len -1) or (ch == '<' and ptr > 0) else print(chr(tape[ptr]), end="") if ch == '.' else [tape.pop(ptr), tape.insert(ptr, (ord(ch_in) if (ch_in := stdin.read(1)) else 0))] if ch == ',' else (ic := brace_map[ic]) if (ch in "[]" and ((ch == '[') ^ (tape[ptr] != 0))) else None), (ic := ic + 1)]
run_brain((file := (lambda f: open(f,"r").read()))(file_name:=input("file name: ")))
