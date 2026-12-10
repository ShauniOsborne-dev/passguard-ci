import argparse
import getpass
import sys

from .analyzer import analyze


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Analyze password strength.")
    parser.add_argument("--password", help="password to check (prompts if omitted)")
    args = parser.parse_args(argv)
    password = args.password if args.password is not None else getpass.getpass()
    result = analyze(password)
    print(f"Strength: {result.label} ({result.score}/4)")
    print(f"Entropy:  {result.entropy_bits} bits")
    for issue in result.issues:
        print(f"  - {issue}")
    return 0 if result.score >= 2 else 1


if __name__ == "__main__":
    sys.exit(main())
