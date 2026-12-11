import hashlib
import multiprocessing
import os
import socket
import time

SERVER_IP = "192.168.1.138"
SERVER_PORT = 1234

targetHash = "ec9c0f7edcc18a98b1f31853b1813301"

stopEvent = None


def initializeWorker(event, coreCounter, counterLock):
    """
    start worker
    :param event:
    :param coreCounter:
    :param counterLock:
    :return:
    """
    global stopEvent
    stopEvent = event

    counterLock.acquire()
    try:
        coreId = coreCounter.value
        coreCounter.value += 1
    finally:
        counterLock.release()

    try:
        if hasattr(os, "sched_setaffinity"):
            os.sched_setaffinity(0, {coreId % (os.cpu_count() or 1)})
    except Exception:
        pass

    try:
        if hasattr(os, "nice"):
            os.nice(-10)
    except Exception:
        pass


def checkRange(task):
    """
    brute force a range of numbers, looking for a hash match
    :param task:
    :return:
    """
    start, end = task

    for number in range(start, end + 1):

        if number % 4096 == 0 and stopEvent.is_set():
            return None

        candidate = f"{number:010d}"

        if hashlib.md5(candidate.encode()).hexdigest() == targetHash:
            stopEvent.set()
            return candidate

    return None


def splitRange(start, end, parts):
    """
    split large range to smaller ranges
    :param start:
    :param end:
    :param parts:
    :return:
    """
    total = end - start + 1
    size = (total + parts - 1) // parts

    return [
        (i, min(i + size - 1, end))
        for i in range(start, end + 1, size)
    ]


def searchBlock(start, end, pool, event, cores):
    """
    search number block for the target hash
    :param start:
    :param end:
    :param pool:
    :param event:
    :param cores:
    :return:
    """
    event.clear()

    tasks = splitRange(start, end, cores)

    results = pool.map(checkRange, tasks, chunksize=1)

    return next((result for result in results if result), None)

def send(message, sock):
    """
    sends message to server
    :param message:
    :param sock:
    :return:
    """
    sock.sendall((message + "\n").encode())

def main():
    computer = socket.gethostname()
    cores = os.cpu_count() or 1

    print("Computer:", computer)
    print("Logical processors:", cores)

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((SERVER_IP, SERVER_PORT))

    file = sock.makefile("rb")

    send(f"HELLO {computer} {cores}", sock)

    print("Connected to server")

    startTime = time.perf_counter()

    event = multiprocessing.Event()
    coreCounter = multiprocessing.Value("i", 0)
    counterLock = multiprocessing.Lock()

    try:
        with multiprocessing.Pool(
            processes=cores,
            initializer=initializeWorker,
            initargs=(event, coreCounter, counterLock)
        ) as pool:

            while True:
                line = file.readline()

                if not line:
                    print("Server disconnected")
                    break

                parts = line.decode().strip().split()

                if parts[0] == "STOP":
                    print("Calculation stopped")
                    print("Time:", round(time.perf_counter() - startTime, 3), "seconds")
                    break

                elif parts[0] == "DONE":
                    print("All numbers checked")
                    print("Time:", round(time.perf_counter() - startTime, 3), "seconds")
                    break

                elif parts[0] == "WORK":
                    start = int(parts[1])
                    end = int(parts[2])

                    print(f"Working on: {start:010d} - {end:010d}")

                    result = searchBlock(
                        start, end, pool, event, cores
                    )

                    if result:
                        print("Found:", result)
                        print("Time:", round(time.perf_counter() - startTime, 3), "seconds")
                        send(f"FOUND {result}", sock)
                    else:
                        send("FINISHED", sock)

    finally:
        file.close()
        sock.close()


if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()