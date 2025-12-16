from pathlib import Path

SRC = Path("datasets/ml-100k/u.user")
OUT = Path("datasets/movielens")

def main():
    users = []

    with open(SRC, encoding="utf-8") as f:
        for line in f:
            user_id = line.split("|")[0]
            users.append(user_id)

    users = sorted(users)
    mid = len(users) // 2

    OUT.mkdir(parents=True, exist_ok=True)

    (OUT / "client.csv").write_text(
        "userId\n" + "\n".join(users[:mid])
    )
    (OUT / "server.csv").write_text(
        "userId\n" + "\n".join(users[mid:])
    )

    print(f"MovieLens split complete: {len(users)} users")

if __name__ == "__main__":
    main()
