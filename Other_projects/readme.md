l = [
    {"name": "Alice", "dept": "IT"},
    {"name": "Bob", "dept": "HR"},
    {"name": "Charlie", "dept": "IT"}
]

r = {}
for i in l:
    r.setdefault(i["dept"], []).append(i["name"])

print(r)
# {'IT': ['Alice', 'Charlie'], 'HR': ['Bob']}