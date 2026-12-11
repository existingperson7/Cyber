import os
import sys

def showContent():
    """
    lists the contents of a specified directory
    :return:
    """
    if len(sys.argv) > 1:
        dest = sys.argv[1].strip('"')
    else:
        dest = "."

    contents = os.listdir(dest)

    for item in contents:
        print(item)

if __name__ == "__main__":
    showContent()