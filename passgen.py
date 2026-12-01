import argparse
import getpass
import secrets
import string

DEFAULT_LENGTH = 16
MIN_LENGTH = 8
MAX_LENGTH = 128
MAX_COUNT = 20
SYMBOLS = "!@#$%^&*()-_=+[]{};:,.?"
AMBIGUOUS = "0O1lI"
COMMON_PASSWORDS = {"password", "123456", "12345678", "qwerty", "letmein", "admin", "welcome"}


def generate_password(length: int, use_digits: bool, use_symbols: bool, avoid_ambiguous: bool) -> str:
    groups = [string.ascii_lowercase, string.ascii_uppercase]
    if use_digits:
        groups.append(string.digits)
    if avoid_ambiguous:
        groups = [
            "".join(char for char in group if char not in AMBIGUOUS)
            for group in groups
        ]
    if use_symbols:
        groups.append(SYMBOLS)

    characters = [secrets.choice(group) for group in groups]
    alphabet = "".join(groups)
    characters += [secrets.choice(alphabet) for _ in range(length - len(characters))]
    secrets.SystemRandom().shuffle(characters)
    return "".join(characters)


def rate_password(password: str) -> str:
    if password.lower() in COMMON_PASSWORDS:
        return "Weak (very common password)"

    score = 0
    if len(password) >= 12:
        score += 1
    if len(password) >= 16:
        score += 1
    if any(char.islower() for char in password):
        score += 1
    if any(char.isupper() for char in password):
        score += 1
    if any(char.isdigit() for char in password):
        score += 1
    if any(char in SYMBOLS for char in password):
        score += 1

    if score <= 2:
        return "Weak"
    if score <= 4:
        return "Medium"
    return "Strong"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate strong passwords and check password strength."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    generate = subparsers.add_parser("generate", help="Generate passwords")
    generate.add_argument(
        "-l", "--length", type=int, default=DEFAULT_LENGTH,
        help=f"Password length, {MIN_LENGTH}-{MAX_LENGTH} (default {DEFAULT_LENGTH})",
    )
    generate.add_argument(
        "-c", "--count", type=int, default=1,
        help=f"How many passwords to generate, 1-{MAX_COUNT} (default 1)",
    )
    generate.add_argument("--no-digits", action="store_true", help="Do not use digits")
    generate.add_argument("--no-ambiguous", action="store_true", help="Do not use look-alike characters (0 O 1 l I)")
    generate.add_argument("--no-symbols", action="store_true", help="Do not use symbols")

    subparsers.add_parser("check", help="Check the strength of a password")

    args = parser.parse_args()

    if args.command == "generate":
        if not MIN_LENGTH <= args.length <= MAX_LENGTH:
            parser.error(f"length must be between {MIN_LENGTH} and {MAX_LENGTH}")
        if not 1 <= args.count <= MAX_COUNT:
            parser.error(f"count must be between 1 and {MAX_COUNT}")
        for _ in range(args.count):
            print(
                generate_password(
                    args.length,
                    not args.no_digits,
                    not args.no_symbols,
                    args.no_ambiguous,
                )
            )
    else:
        password = getpass.getpass("Password (input is hidden): ")
        if not password:
            print("No password entered.")
            return
        print(f"Strength: {rate_password(password)}")


if __name__ == "__main__":
    main()