"""python3 evaluate.py: how often is the right note at the top? Twenty questions with known answers."""
import notes

index = notes.Index()
index.refresh("notes")
ranks = []
for line in open("questions.tsv", encoding="utf-8"):
    question, right = line.rstrip("\n").split("\t")
    names = [name for _, name in index.search(question)]
    ranks.append(names.index(right) + 1 if right in names else 0)
    if ranks[-1] != 1:
        print(f"{question!r}: {right} is at place {ranks[-1] or '-'}, first is {names[0] if names else 'nothing'}")
print(f"first place {ranks.count(1)}/{len(ranks)}, mean reciprocal rank {sum(1 / r for r in ranks if r) / len(ranks):.2f}")
