def dict(users):
    c={user["name"]: user["dept"] for user in users}


    result = {}
    for user in users:
        result.setdefault(user["dept"], []).append(user["name"])
    return result









users = [
    {"name": "Alice", "dept": "IT"},
    {"name": "Bob", "dept": "HR"},
    {"name": "Charlie", "dept": "IT"}
]
print(dict(users))