text = "программирование"
mdict={}
for i in range (len(text)):

    mdict[text[i]] = text.lower().count(text[i])
print(mdict)