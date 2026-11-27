
from evaluator import evaluate_one

# Test 1: Exact match
gold = [(1, "Virat"), (2, "Rohit")]
generated = [(1.0, "Virat"), (2.0, "Rohit")]

print("Test 1:", evaluate_one(gold, generated))


# Test 2: Extra count column
gold = [("Virat",), ("Rohit",)]
generated = [("Virat", 800), ("Rohit", 650)]

print("Test 2:", evaluate_one(gold, generated))


# Test 3: Different row order
gold = [(1, "Virat"), (2, "Rohit")]
generated = [(2, "Rohit"), (1, "Virat")]

print("Test 3:", evaluate_one(gold, generated))


# Test 4: Incorrect answer
gold = [("Virat",)]
generated = [("Rohit",)]

print("Test 4:", evaluate_one(gold, generated))


# Test 5: SQL execution error
print("Test 5:", evaluate_one(gold, None))


# Test 6: Duplicate values
gold = [(1, 1), (1, 2)]
generated = [(1,), (1,)]

print("Test 6:", evaluate_one(gold, generated))
