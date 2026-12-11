#

import getpass
import os
import subprocess
import shlex

def listCommands():
    print("hello - prints hello <username>\nls - lists directory's content\ncd <path> - changes directory to path\nhexdump <text> - prints the text in hexa\ngrep - searches for a specified string in text or files\nexit - ends the program")

def hello():
    """
    prints hello <account username>
    :return:
    """
    username = getpass.getuser()
    print("hello", username)

def showContent(command):
    """
    shows files under current folder or target folder
    :param command:
    :return:
    """
    dest = command[3:].strip().strip('"')
    if not dest:
        dest = "."

    bat_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ls.bat")
    subprocess.call(["cmd", "/c", "call", bat_path, dest])

def changeDirectory(command):
    """
    changes the directory to target
    :param command:
    :return:
    """
    dest = command[3:]
    if os.path.isdir(dest):
        os.chdir(dest)
    else:
        print("The system cannot find the path specified.")

def hexdump(command):
    """
    turns text in .txt to hexa
    :param command:
    :return:
    """
    dest = command[8:].strip().strip('"')

    if not dest:
        print("Usage: hexdump <filename>")
        return

    bat_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "hexdump.bat"
    )

    subprocess.call(["cmd", "/c", "call", bat_path, dest])

def grep(command, input_data=None):
    """
    executes grep and searches for matching text
    :param command:
    :param input_data:
    :return:
    """
    args = [arg.strip('"') for arg in shlex.split(command, posix=False)[1:]]

    if not args:
        print("Usage: grep filename string OR grep string")
        return

    bat_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "grep.bat"
    )

    result = subprocess.run(
        ["cmd", "/c", "call", bat_path] + args,
        capture_output=True,
        text=True,
        input=input_data
    )

    print(result.stdout, end="")
    print(result.stderr, end="")

def getOutput(command):
    """
    executes a command and returns its output
    :param command:
    :return:
    """
    import shlex

    parts = [arg.strip('"') for arg in shlex.split(command, posix=False)]
    bat_path = os.path.dirname(os.path.abspath(__file__))

    if parts[0] == "ls":
        bat = os.path.join(bat_path, "ls.bat")
    elif parts[0] == "hexdump":
        bat = os.path.join(bat_path, "hexdump.bat")
    else:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        return result.stdout

    result = subprocess.run(
        ["cmd", "/c", "call", bat] + parts[1:],
        capture_output=True,
        text=True
    )

    return result.stdout

def main():
    print("Enter ? for help")
    while True:
        command = input(f"{os.getcwd()}>>> ")

        if "|" in command:
            commands = command.split("|", 1)
            output = getOutput(commands[0].strip())
            grep(commands[1].strip(), output)
            continue

        if command == "?":
            listCommands()

        if command == "hello":
            hello()

        elif command[:2] == "ls":
            showContent(command)

        elif command[:2] == "cd":
            changeDirectory(command)

        elif command.startswith("hexdump "):
            hexdump(command)

        elif command.startswith("grep "):
            grep(command)

        elif command == "exit":
            break


if __name__ == "__main__":
    main()