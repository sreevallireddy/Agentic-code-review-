"""Sample code with bugs for testing."""

def calculate_average(numbers):
    total = 0
    for num in numbers:
        total += num
    return total / len(numbers)  # Bug: Division by zero if empty list


def process_data(data):
    result = data.strip()  # Bug: data could be None
    return result.upper()


def find_max(items):
    max_val = items[0]  # Bug: IndexError if empty list
    for item in items:
        if item > max_val:
            max_val = item
    return max_val


x = 10
y = 0
result = x / y  # Bug: Division by zero


def read_file(filename):
    f = open(filename)  # Bug: File not closed
    content = f.read()
    return content

# Made with Bob
