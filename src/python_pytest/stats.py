def mean(numbers):
    if not numbers:
        raise ValueError("mean of empty list")
    return sum(numbers) / len(numbers)


def max_value(numbers):
    if not numbers:
        raise ValueError("max of empty list")
    return max(numbers)


def normalize(numbers):
    if not numbers:
        raise ValueError("cannot normalize empty list")
    m = max(numbers)
    if m == 0:
        raise ZeroDivisionError("cannot normalize when max is zero")
    return [x / m for x in numbers]
