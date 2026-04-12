f= r'C:\Users\deca\Downloads\input.txt'

with open(f, 'r') as file:
    num=file.readlines()
    print(len(num))
with open(f, 'a', encoding='utf-8') as file:
    file.write(f'\nКоличество строк в файле: {len(num)}')
    print(f)