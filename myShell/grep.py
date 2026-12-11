import sys

def grep():
    """
    searches a file or piped input for a specified string, prints matching lines with their line numbers
    :return:
    """
    if len(sys.argv) >= 3:
        filename = sys.argv[1]
        search_string = " ".join(sys.argv[2:])

        try:
            with open(filename, "r", encoding="utf-8", errors="replace") as file:
                lines = file.readlines()

        except FileNotFoundError:
            print("The system cannot find the file specified.")
            return

    elif len(sys.argv) >= 2:
        search_string = " ".join(sys.argv[1:])
        lines = sys.stdin.readlines()

    else:
        print("Usage: grep filename string OR grep string")
        return

    for line_number, line in enumerate(lines, 1):
        if search_string in line:
            print(line_number, line.rstrip("\n"))


if __name__ == "__main__":
    grep()