#https://github.com/existingperson7/Cyber

import win32file
import win32con
import datetime
import os
import threading
import shutil
import time

# trackedFolder = input("enter folder to track: ")
# pictureFolder = input("enter folder to save picture: ")
trackedFolder = "C:\\Users\\talmid\\Downloads\\track"
pictureFolder = "C:\\Users\\talmid\\Downloads\\pictures"
log_file = r"C:\Users\talmid\Documents\folder_changes.log"

ACTIONS = {
    1: "Created",
    2: "Deleted",
    3: "Modified",
    4: "Renamed from",
    5: "Renamed to",
}

filter_flags = (
    0x01  # FILE_NOTIFY_CHANGE_FILE_NAME
    | 0x02  # FILE_NOTIFY_CHANGE_DIR_NAME
    | 0x08  # FILE_NOTIFY_CHANGE_SIZE
    | 0x10  # FILE_NOTIFY_CHANGE_LAST_WRITE
    | 0x40  # FILE_NOTIFY_CHANGE_CREATION
)

pictureTypes = ["jpg","jpeg","png"]

def write_log(message):
    """
    handles log file
    :param message:
    :return:
    """
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] {message}\n")

def monitorFolder(trackedFolder):
    """
    gets a folder and tracks changes in it and puts the changes with timestamps into a log file
    :param trackedFolder:
    :return:
    """
    handle = win32file.CreateFile(
        trackedFolder,
        0x0001,  # FILE_LIST_DIRECTORY
        win32con.FILE_SHARE_READ
        | win32con.FILE_SHARE_WRITE
        | win32con.FILE_SHARE_DELETE,
        None,
        win32con.OPEN_EXISTING,
        win32con.FILE_FLAG_BACKUP_SEMANTICS,
        None,
    )

    write_log(f"Started monitoring: {trackedFolder}")
    print(f"Monitoring: {trackedFolder}")
    print(f"Log file: {log_file}")

    try:
        while True:
            results = win32file.ReadDirectoryChangesW(
                handle,
                4096,
                True,
                filter_flags,
                None,
                None,
            )

            for action, filename in results:
                message = f"{ACTIONS.get(action, action)}: {filename}"
                print(message)
                write_log(message)
                if action == 1:
                    type = os.path.splitext(filename)[1].lower()
                    if type in pictureTypes:
                        pic = os.path.join(trackedFolder, filename)
                        time.sleep(1)
                        shutil.copyfile(pic, pictureFolder)

    except KeyboardInterrupt:
        print("Monitoring stopped.")
        write_log("Monitoring stopped.")

    finally:
        win32file.CloseHandle(handle)

t = threading.Thread(target=monitorFolder, args=(trackedFolder,), daemon= True)
t.start()

input("enter exit to stop\n")