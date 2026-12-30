"""Average some scores and save a short report."""


def average(scores):
    """Return the mean score."""
    if not scores:
        raise ValueError("no scores")
    return sum(scores) / len(scores)


if __name__ == "__main__":
    raw = input("Scores separated by spaces: ")
    result = average([float(part) for part in raw.split()])
    with open("report.txt", "w") as report:
        report.write(f"Average: {result:.1f}\n")
    print("Saved.")
