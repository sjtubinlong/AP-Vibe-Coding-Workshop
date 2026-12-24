"""A simple greeting and date demonstration."""

from datetime import date

print("hello")
print("worldo")
print("python")
for i in range(10):
    print(i)


def greet():
    """Print today's date in ISO format."""
    print(date.today().isoformat())
