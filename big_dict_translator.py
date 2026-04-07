b=["apple", "banana", "cherry"]
mdict=dict.fromkeys(b,"")
x=228
while x!="":
    x = input("Введи слово на английском: ")
    if x=='':
        break
    if x not in mdict: mdict[x]=""
    if x in mdict and mdict[x]=='': mdict[x]+=input("Напиши перевод: ")
    if x in mdict and mdict[x]!='': print(f"{x} - {mdict[x]}")


print(mdict)