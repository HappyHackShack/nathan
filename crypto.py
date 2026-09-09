import re

class Caeser:
    alphabet = "abcdefghijklmnopqrstuvwxyz"

    def encode(text,shift):
        output = ""
        alphabet = Caeser.alphabet
        for char in text:
            if char.isalpha():
                if char.isupper():
                    output += chr((ord(char)+shift-ord("A"))%26+ord("A"))
                else:
                    output += chr((ord(char)+shift-ord("a"))%26+ord("a"))
            else:
                output += char
        return output

    def decode(text,shift):
        output = ""
        alphabet = Caeser.alphabet
        for char in text.lower():
            if char in alphabet:
                output += alphabet[(alphabet.find(char)-shift)%26]
            else:
                output += char
        return output
    
    def auto(text):
        check1 = ["a","i","u"]
        check2 = [
        "am","at","be","by","do","go","hi","in","is","it",
        "me","my","no","of","on","so","to","up","us","we"
        ]
        check3 = [
        'and', 'are', 'ape', 'ace', 'act', 'ask', 'arm', 'age', 'ago', 'air', 
        'ate', 'all', 'but', 'bye', 'bad', 'big', 'bed', 'bat', 'boy', 'bus', 
        'bag', 'box', 'bit', 'bee', 'buy', 'bun', 'cub', 'cat', 'car', 'cut', 
        'cow', 'cry', 'cab', 'can', 'dad', 'dab', 'dam', 'did', 'dug', 'den', 
        'dot', 'dip', 'day', 'ear', 'eye', 'eat', 'end', 'elf', 'egg', 'far', 
        'fat', 'few', 'fan', 'fun', 'fit', 'fin', 'fox', 'fix', 'fly', 'fry', 
        'for', 'got', 'get', 'god', 'gel', 'gas', 'hat', 'hit', 'has', 'had', 
        'how', 'her', 'his', 'hen', 'ink', 'ice', 'ill', 'jab', 'jug', 'jet', 
        'jam', 'jar', 'job', 'jog', 'kit', 'key', 'lot', 'lit', 'let', 'lay', 
        'mat', 'man', 'mad', 'mug', 'mix', 'map', 'mum', 'mud', 'mom', 'may', 
        'met', 'net', 'new', 'nap', 'now', 'nod', 'net', 'not', 'nut', 'oar', 
        'one', 'out', 'owl', 'old', 'own', 'odd', 'our', 'pet', 'pat', 'peg', 
        'paw', 'pup', 'pit', 'put', 'pot', 'pop', 'pin', 'rat', 'rag', 'rub', 
        'row', 'rug', 'run', 'rap', 'ram', 'sow', 'see', 'saw', 'set', 'sit', 
        'sir', 'sat', 'sob', 'tap', 'tip', 'top', 'tug', 'tow', 'toe', 'tan', 
        'ten', 'two', 'use', 'van', 'vet', 'was', 'wet', 'win', 'won', 'wig', 
        'war', 'why', 'who', 'way', 'wow', 'you', 'yes', 'yak', 'yet', 'zip', 
        'zap', 'zoo']
        shifts = [0]*28

        buffer = re.sub("[^a-z ]","",text.lower()).split()

        for i in range(len(buffer)):
            if len(buffer[i]) == 1 and buffer[i].isalpha():
                word = buffer[i]
                for shift in range(26):
                    for term in check1:
                        if word == Caeser.encode(term,shift):
                            print(f"{shift:02}",Caeser.decode(text,shift))
                            shifts[shift] += 1

        for i in range(len(buffer)):
            if len(buffer[i]) == 2 and buffer[i].isalpha():
                word = buffer[i]
                for shift in range(26):
                    for term in check2:
                        if word == Caeser.encode(term,shift):
                            print(f"{shift:02}",Caeser.decode(text,shift))
                            shifts[shift] += 2

        for i in range(len(buffer)):
            if len(buffer[i]) == 3 and buffer[i].isalpha():
                word = buffer[i]
                for shift in range(26):
                    for term in check3:
                        if word == Caeser.encode(term,shift):
                            print(f"{shift:02}",Caeser.decode(text,shift))
                            shifts[shift] += 3

        for i in range(26):
            if shifts[i] == max(shifts):
                shifts[26] = shifts[i]
                shifts[27] = i

        if shifts[26] > 0:
            output = Caeser.decode(text,shifts[27])
            print("->"+f"({shifts[27]:02}) "+output)
            return output
        else:
            print("not enough data")

class Block:
    def encode(text,words):
        output = ""
        block = text.replace(" ","''")
        for i in range(int(words)):
            output += block[i::words] + " "
        return output
    
    def decode(text):
        output = ""
        buffer = ""
        block = text.split()
        for i in range(len(block[0])):
            for ii in range(len(block)):
                if i < len(block[ii]):
                    buffer += block[ii][i]
        output = buffer.replace("''"," ")
        return output

