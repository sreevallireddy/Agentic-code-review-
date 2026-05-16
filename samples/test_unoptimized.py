"""Sample code with optimization issues."""

def find_duplicates(items):
    duplicates = []
    for i in range(len(items)):  # Inefficient: O(n²)
        for j in range(i + 1, len(items)):
            if items[i] == items[j] and items[i] not in duplicates:
                duplicates.append(items[i])
    return duplicates


def process_list(data):
    result = []
    for item in data:  # Should use list comprehension
        if item > 0:
            result.append(item * 2)
    return result


def concatenate_strings(strings):
    result = ""
    for s in strings:  # Inefficient string concatenation
        result += s
    return result

# Made with Bob
