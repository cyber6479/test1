# journal={"Аня": [5, 4, 5], "Иван": [3, 2, 4], "Марк": [4, 4, 4]}
# x=int(input("Введите оценку: "))
# y=input("Напишите Имя: ")
# journal.setdefault(y, []),x
# journal[y].append(x)
# d=sum(journal[y])/len(journal[y])
#
# if y in journal:print(f"у {y} оценки: {journal[y]}, средний бал: {d}")
# print(journal)

def average(journal):

    x = int(input("Введите оценку: "))
    y = input("Напишите Имя: ")
    journal.setdefault(y, []), x
    journal[y].append(x)
    d = sum(journal[y]) / len(journal[y])

    if y in journal: print(f"у {y} оценки: {journal[y]}, средний бал: {d}")
    print(journal)
journal = {"Аня": [5, 4, 5], "Иван": [3, 2, 4], "Марк": [4, 4, 4]}
average(journal)