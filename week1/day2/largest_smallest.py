def find_largest_smallest(numbers):
    largest = numbers[0]
    smallest = numbers[0]
    for n in numbers:
        if n > largest:
            largest = n
        if n < smallest:
            smallest = n
    return largest, smallest


def is_whole_number(text):
    if text.startswith("-"):
        text = text[1:]
    return text.isdigit()


numbers = []

print("Enter whole numbers one at a time. Type 'done' when finished.")

while True:
    entry = input("Number: ")
    if entry == "done":
        break
    if not is_whole_number(entry):
        print("Please enter a whole number or 'done'.")
        continue
    numbers.append(int(entry))

if len(numbers) == 0:
    print("You did not enter any numbers.")
else:
    largest, smallest = find_largest_smallest(numbers)
    print(f"Numbers: {numbers}")
    print(f"Largest: {largest}")
    print(f"Smallest: {smallest}")