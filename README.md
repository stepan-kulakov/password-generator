# password-generator

![Tests](https://github.com/stepan-kulakov/password-generator/actions/workflows/tests.yml/badge.svg)

A command-line tool written in Python that generates strong random passwords and checks how strong a password is. It uses only the standard library.

## Features

- Generates passwords from 8 to 128 characters
- Always includes lowercase and uppercase letters, and optionally digits and symbols
- Can generate several passwords at once
- Uses the `secrets` module, which is designed for security
- Checks password strength: Weak, Medium or Strong
- The password to check is typed hidden, so it is not shown on screen or saved in the command history
- Optional mode without look-alike characters (0 O 1 l I)

## Requirements

- Python 3.10 or newer
- No external libraries

## How to run (Windows, PowerShell)

```
git clone https://github.com/stepan-kulakov/password-generator.git
cd password-generator
python passgen.py generate
```

## Usage

Generate one password (16 characters by default):

```
python passgen.py generate
```

Generate three passwords of 24 characters without symbols:

```
python passgen.py generate -l 24 -c 3 --no-symbols
```

Generate passwords without look-alike characters:

```
python passgen.py generate -l 20 --no-ambiguous
```

Check the strength of a password (the input is hidden):

```
python passgen.py check
```

### Options for `generate`

| Option | Meaning |
|---|---|
| `-l`, `--length` | Password length, 8-128 (default 16) |
| `-c`, `--count` | How many passwords, 1-20 (default 1) |
| `--no-digits` | Do not use digits |
| `--no-symbols` | Do not use symbols |
| `--no-ambiguous` | Do not use look-alike characters (0 O 1 l I) |

## Example

```
> python passgen.py generate
7S:H7tXxL4)X!i^u

> python passgen.py generate -l 3
usage: passgen.py [-h] {generate,check} ...
passgen.py: error: length must be between 8 and 128
```

## How it works

1. `generate` takes one character from each allowed group (lowercase, uppercase, digits, symbols), fills the rest with random characters from all groups and shuffles the result.
2. `check` gives one point each for length of 12 and 16 or more, lowercase, uppercase, digits and symbols. Very common passwords are always Weak.

## Project structure

| File | Purpose |
|---|---|
| `passgen.py` | The whole program: generator, strength check, command line |
| `.gitignore` | Keeps `__pycache__/` out of Git |

## What I learned

- Command-line arguments and subcommands with `argparse`
- Secure random numbers with `secrets`
- Reading hidden input with `getpass`
- Input validation and clear error messages
- Working with Git and GitHub

## Tests

Install the test dependency and run the tests:

```
pip install -r requirements-dev.txt
python -m pytest
```

The tests cover:

- password length and character groups (digits, symbols, look-alike characters)
- the strength rating, including the boundaries between Weak, Medium and Strong
- the command line: password count and length, input validation, and the `check` command with a mocked hidden input