#https://github.com/existingperson7/Cyber

import hashlib
import socket
import threading
import time

HOST = "0.0.0.0"
PORT = 1234

targetHash = "ec9c0f7edcc18a98b1f31853b1813301"

minVal = 3400000000
maxVal = 9999999999
blockSize = 50000000

nextValue = minVal
activeBlocks = 0
found = False

clients = {}
lock = threading.Lock()
condition = threading.Condition(lock)

startTime = 0


def send(conn, message):
    """
    sends message to clients
    :param conn:
    :param message:
    :return:
    """
    conn.sendall((message + "\n").encode())


def checkNumber(number):
    """
    checks if number matches the target hash
    :param number:
    :return:
    """
    return (
        len(number) == 10
        and number.isdigit()
        and hashlib.md5(number.encode()).hexdigest() == targetHash
    )


def stopClients():
    """
    tell every connected client to stop working
    :return:
    """
    with lock:
        connected = list(clients.values())

    for conn in connected:
        try:
            send(conn, "STOP")
        except OSError:
            pass


def clientHandler(conn, address):
    """
    handle one client's connection and hand out number blocks until done
    :param conn:
    :param address:
    :return:
    """
    global nextValue, activeBlocks, found

    name = f"{address[0]}:{address[1]}"
    computer = name
    hasBlock = False

    try:
        file = conn.makefile("rb")

        hello = file.readline().decode().strip().split()

        if len(hello) != 3 or hello[0] != "HELLO":
            return

        computer = hello[1]
        cores = hello[2]

        with condition:
            clients[name] = conn

        print(f"{computer} connected ({cores} cores)")
        print("Connected clients:", len(clients))

        while True:
            with condition:

                while nextValue > maxVal and activeBlocks > 0 and not found:
                    condition.wait()

                if found:
                    send(conn, "STOP")
                    break

                if nextValue > maxVal:
                    send(conn, "DONE")
                    break

                start = nextValue
                end = min(start + blockSize - 1, maxVal)

                nextValue = end + 1
                activeBlocks += 1
                hasBlock = True

            send(conn, f"WORK {start} {end}")

            print(f"{computer} working: {start:010d} - {end:010d}")

            result = file.readline()

            if not result:
                break

            parts = result.decode().strip().split()

            with condition:
                activeBlocks -= 1
                hasBlock = False

                if len(parts) == 2 and parts[0] == "FOUND":
                    number = parts[1]

                    if checkNumber(number):
                        found = True

                        print("\nSOLUTION FOUND!")
                        print("Number:", number)
                        print("Found by:", computer)
                        print("Connected clients:", len(clients))
                        print("Time:", round(time.perf_counter() - startTime, 3), "seconds")

                condition.notify_all()

            if found:
                stopClients()
                break

            if parts != ["FINISHED"]:
                print("Invalid response from:", computer)

    except Exception as e:
        print("Client disconnected:", computer, e)

    finally:
        with condition:
            if hasBlock:
                activeBlocks -= 1
                condition.notify_all()

            clients.pop(name, None)

        conn.close()
        print(f"{computer} disconnected")


def main():
    global startTime

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    server.bind((HOST, PORT))
    server.listen()

    startTime = time.perf_counter()

    print("Target:", targetHash)
    print(f"Range: {minVal:010d} - {maxVal:010d}")
    print("Server started")
    print("Waiting for clients...")

    while True:
        conn, address = server.accept()

        threading.Thread(
            target=clientHandler,
            args=(conn, address),
            daemon=True
        ).start()


if __name__ == "__main__":
    main()