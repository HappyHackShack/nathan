#!/bin/env python3

from subprocess import run

equation = input("equation: ")

file = open("graph_3_g.py","r")
text = file.read()
file.close()

text = text.split("\n")
text[29] = f"    output = {equation}"
text = "\n".join(text)

file = open("graph_3_g.py","w")
file.write(text)
file.close()

#run(["./graph_3_g.py"])
