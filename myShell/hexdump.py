import sys

def hexDump():
    """
    reads a file in binary mode and prints its contents in hexadecimal format
    :return:
    """
    if len(sys.argv) < 2:
        print("Usage: hexdump <filename>")
        return

    filename = sys.argv[1]

    try:
        with open(filename, "rb") as file:
            data = file.read()

        for i in range(0, len(data), 16):
            chunk = data[i:i + 16]
            hex_values = " ".join(f"{byte:02X}" for byte in chunk)
            print(f"{i:08X}  {hex_values}")

    except FileNotFoundError:
        print("The system cannot find the file specified.")


if __name__ == "__main__":
    hexDump()