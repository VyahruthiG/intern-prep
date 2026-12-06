# Week 1: Python, Git and my first LLM call

Small Python programs, Git practice, and a first call to an LLM API, built over six days.

## What is in this folder

| Folder | What I built |
|---|---|
| day1 | Temperature converter (Celsius and Fahrenheit) and a simple calculator |
| day2 | Number guessing game, prime number checker, largest and smallest finder |
| day3 | Contacts book that saves to a JSON file, word-frequency counter for a text file |
| day4 | `ContactBook` class with error handling, a virtual environment, and a `.env` file |
| day5 | Branch and pull request practice, merge conflict practice |
| day6 | Weather script using a public API, and a first call to an LLM API |

Note: the search-by-phone feature I added in a pull request on day 5 lives in `day4/contact_book.py`. The `day5` folder only holds the merge conflict practice file.

## Requirements

- Python 3.11 or newer
- Git
- A free Groq API key (only for `day6/ask_llm.py`): https://console.groq.com/keys

## How to run

Each day is a separate folder. From the repository root:

### day1 to day3 (no extra packages)

```bash
python week1/day1/temperature.py
python week1/day1/calculator.py
python week1/day2/guessing_game.py
python week1/day2/prime_checker.py
python week1/day2/largest_smallest.py
python week1/day3/contacts.py
python week1/day3/word_count.py
```

### day4 (needs a virtual environment)

```bash
cd week1/day4
python -m venv venv
source venv/Scripts/activate      
pip install -r requirements.txt
cp .env.example .env
python contact_book.py
```

### day6 (needs a virtual environment and an API key)

```bash
cd week1/day6
python -m venv venv
source venv/Scripts/activate     
pip install -r requirements.txt
cp .env.example .env
```

Then open `.env` and add your own Groq API key. Never commit the `.env` file. Run the scripts:

```bash
python weather.py Bhopal
python ask_llm.py "What is an API, in two sentences?"
```

`GROQ_MODEL` in `.env` sets which model is used. Model names change over time, so if you get a "model not found" error, pick a current one from https://console.groq.com/docs/models.

## Day by day

**Day 1: Setup and Python basics.** Installed Python, VS Code and Git, created this repository, and set up `.gitignore` and `NOTES.md`. Built a temperature converter and a calculator that handle invalid choices and division by zero.

**Day 2: Loops, functions and lists.** Built a number guessing game that ignores bad input, a prime checker written as a function that only tests divisors up to the square root, and a program that finds the largest and smallest number in a list without using `max()` or `min()`.

**Day 3: Dictionaries and files.** Built a contacts book (add, search, delete, list) that stores a dictionary in a JSON file, and a word counter that cleans punctuation, counts words with a dictionary and prints the top 10.

**Day 4: Classes, errors and environments.** Rewrote the contacts book as a `ContactBook` class. It handles a missing file, a damaged file and bad input without crashing. Set up a virtual environment, `requirements.txt`, and a `.env` file read with `python-dotenv`. `.env.example` is committed and `.env` is ignored by Git.

**Day 5: Branches and pull requests.** Created a `feature/search` branch, added search by phone number to the contacts book, opened a pull request and merged it. Then created a merge conflict between two branches on purpose and resolved it.

**Day 6: APIs.** Called the Open-Meteo weather API with the `requests` library (no key needed) and printed the result, with handling for unknown cities, timeouts and no internet. Then created a free Groq account, stored the key in `.env`, and wrote a script that sends one question to an LLM and prints the answer.

## What I learned

I can now write small Python programs that use functions, loops, dictionaries, classes and files, and handle errors with `try` and `except`. I can use Git for everyday work: committing in small steps, branching, opening and merging a pull request, and resolving a merge conflict. I set up a virtual environment and used a `.env` file so that secrets stay out of the code and out of GitHub. I also learned how to call an API with `requests`, read the JSON reply, and send a question to an LLM from my own code.

## What is still unclear

- Classes: I can use the `ContactBook` class, but I am still getting comfortable with what `self` means and when a class is better than plain functions.
- Some Day 3 and Day 5 study topics (list comprehensions, CSV files, and the theory behind merging) still need more practice.
- Secrets: I want to understand better how teams keep API keys safe when many people share a project, and how to spot a leaked key before it is pushed.

## Security notes

- `.env` files, virtual environments (`venv/`) and personal data files are listed in `.gitignore` and are not in this repository.
- `.env.example` contains placeholders only.