"""Speed and memory benchmark: beefy."""
from cases import beefy as case
from harness.runner import main

if __name__ == "__main__":
    main("beefy", case)
