import json
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.request import urlopen

FEED = "https://lamis.badboyidrisov.workers.dev/practice/feed/d00add52376a2f3d3b37257ee10b4986/today.json"


def totals(requests):
    seen = set()
    categories = Counter()
    completed = expenses = 0
    for item in requests:
        if item["id"] in seen:
            continue
        seen.add(item["id"])
        status = item["status"].strip().casefold()
        if status == "отменена":
            continue
        if status == "выполнена":
            completed += 1
        category = item["category"].strip().casefold()
        categories[category] += 1
        if item["cost"] is not None:
            expenses += item["cost"]

    top = min(categories, key=lambda name: (-categories[name], name), default="")
    return len(seen), completed, top.capitalize(), int(expenses)


def main():
    with urlopen(FEED, timeout=30) as response:
        feed = json.load(response)
    day = date.fromisoformat(feed["date"]).isoformat()
    total, completed, category, expenses = totals(feed["requests"])
    path = Path("07-autopilot/reports") / f"{day}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f"Дата: {day}\n"
        f"Всего заявок: {total}\n"
        f"Выполнено: {completed}\n"
        f"Самая частая категория: {category}\n"
        f"Сумма расходов: {expenses} сум\n",
        encoding="utf-8",
    )
    print(path)


if __name__ == "__main__":
    main()
