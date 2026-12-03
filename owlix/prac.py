
import os
import sys
import subprocess
from pathlib import Path

# Operating system understanding
cwd = os.getcwd()
print(cwd)
content = os.listdir()
for i in content:
    print(i)

print(os.environ.get("PATH"))

# Argument system <sys.argv> understanding
print("Python Version:", sys.version)
print("Executable:", sys.executable)
print("Argument:", sys.argv)

# Subprocess understanding

out = subprocess.run(["python", "--version"], capture_output=True, text = True)

print(out.stdout)
print(out.stderr)
print(out.returncode)

# pathlib understanding for filesystem

current = Path.cwd()
print(current)

for i in current.iterdir():
    print(i.name)

## check whether a file exist

file = current/"HexShell"
print(file.exists())

## Check if it's a directory

print(file.is_dir())



while True:
    command = input("hex> ")
    result = command.upper()
    print(result)






import os
import sys
import subprocess
from pathlib import Path
import shlex
import platform
import shutil
import psutil
import time
import msvcrt

def display_help():
    print("""
    

    OCtoraShell - Available Commands

    help            Display available commands
    pwd             Show current directory
    ls              List directory contents
    cd              Change directory
    cd ~            Home directory
    cd -            Previous wrking directory
    cp              copy file
    mv              move file
    mkdir           Create a directory
    Fetch-OS        Get Operating system
    OS-version      Print operating system version
    pid             Current process ID
    ppid            Parent process ID
    me              Display infomation about the current user
    touch           Create a file as in .csv, .txt, .py, .ipynb etc
    exit            Exit OCtoraShell
    """)

def display_tree(path, prefix=""):
    try:
        items = sorted(os.listdir(path))
        for idx, item in enumerate(items):
            item_path = os.path.join(path, item)
            is_last = idx == len(items) -1
            connector = "└──" if is_last else "├──"
            print(prefix + connector + item)
            if os.path.isdir(item_path):
                extension = "  " if is_last else "|  "
                display_tree(item_path, prefix + extension)
    except PermissionError:
        print(prefix + "PermissionDenied")


def execute_builtin(command, arguments):

    if command == "help":
        display_help()
        print(os.getcwd())

    elif command == "pwd":
        print(os.getcwd())

    elif command == "Fetch-OS":
        print("OperatingSystem:", platform.system())

    elif command == "OS-version":
        print("OSVersion:", platform.version())

    elif command == "ls":
        for item in os.listdir():
            print(item)
            print(os.getcwd())
    elif command == "pid":
        print("CurrentProcessID:", os.getpid())
        print(os.getcwd())

    elif command == "ppid":
        print("ParentProcessID:", os.getppid())
        print(os.getcwd())

    elif command == "explorer":
        path = arguments[0] if arguments else os.getcwd()
        if os.path.exists(path):
            try:
                subprocess.Popen(["explorer", os.path.abspath(path)])
            except OSError as error:
                print(f"Unable to open explorer: {error}")
        else:
            print("Path does not exist")

    elif command == "tree":
        path = arguments[0] if arguments else os.getcwd()
        if os.path.isdir(path):
            print(os.path.basename(os.path.abspath(path)))
            display_tree(path)
        else:
            print("DirectoryNotFound")

    elif command == "me":
        print("Username:", os.getlogin())
        print(os.getcwd())

    elif command == "cd" and arguments[0] == "~":

        try:
            os.chdir(os.path.expanduser("~"))
            print(os.getcwd())
        except PermissionError:
            print("PermissionDenied")

    elif command == "cd" and arguments[0]=="-":
        try:
            prev_dir = os.getcwd()
            os.chdir(prev_dir)
            print(os.getcwd())
        except (NameError, TypeError):
            print("Error: No previous working directory available")
        
    elif command == "cd":
        if not arguments:
            print("Usage: cd <directory name>")
            return
        
        try:
            prev_dir = os.getcwd()
            os.chdir(arguments[0])
            print(os.getcwd())

        except FileNotFoundError:
            print("DirectoryNotFound")
            print(os.getcwd())

        except NotADirectoryError:
            print("specified path not a directory")
            print(os.getcwd())
        
        except PermissionError:
            print("PermissionDenied")
            print(os.getcwd())

    elif command == "mkdir":
        if not arguments:
            print("Usage: mkdir <directory name>")
            return
        try:
            os.mkdir(arguments[0])
            print(os.getcwd())
        except FileExistsError:
            print("DirectoryAlreadyExist")
            print(os.getcwd())

        except OSError as error:
            print(f"SystemError: {error}")
            print(os.getcwd())

    
    elif command == "cp":
        
        if arguments and arguments[0] == "-r":
            if len(arguments)<3:
                print("Usage: cp -r <source> <destination>")
                return

            source = arguments[1]
            destination = arguments[2]
            try:
                shutil.copytree(source, destination)
                print(f"DirectoryCopied: {source} -> {destination}")

            except FileNotFoundError:
                print("Source Directory not found")

            except PermissionError:
                print("PermissionDenied")

            except FileExistsError:
                print("Destination directory already exist")

            except OSError as error:
                print(f"SystemError: {error}")

        else:
            if len(arguments)<2:
                print("Usage: cp <source> <destination>")
                return

            source = arguments[0]
            destination = arguments[1]
            try:
                shutil.copy2(source, destination)
                print(f"FileCopied: {source} -> {destination}")

            except FileNotFoundError:
                print("Source file not found")

            except PermissionError:
                print("PermissionDenied")

            except IsADirectoryError:
                print("Cannot copy a directory using this command")

            except shutil.SameFileError:
                print("Source and destination are the same file")

            except OSError as error:
                print(f"SystemError: {error}")
    
    elif command == "mv":
        if len(arguments)<2:
            print("Usage: mv <source> <destination>")
            return

        source = arguments[0]
        destination = arguments[1]
        try:
            shutil.move(source, destination)
            print(f"FileMoved: {source} ->> {destination}")
        
        except FileNotFoundError:
            print("Source file not found")

        except shutil.error as error:
            print(f"MoveError: {error}")
        
        except OSError as error:
            print(f"SystemError: {error}")

    elif command == "rm":
        
        if arguments and arguments[0] == "-f-":
            if len(arguments)<2:
                print("Usage: rm -r <filename>")
                return

            filename = arguments[1]
            
            try:
                os.path.isfile(filename)
                os.remove(filename)
                print(f"FileDeleted: {filename}")

            except FileNotFoundError:
                print("FileNotFound: {filename}")

            except PermissionError:
                print("PermissionDenied")

            except OSError as error:
                print(f"RemovelError: {error}")

        elif arguments and arguments[0] == "-l":
                if len(arguments)<2:
                    print("Usage: rm -l <link>")
                    return

                link = arguments[1]
                try:
                    os.path.islink(link)
                    os.remove(link)
                    print(f"LinkDeleted: {link}")

                except FileNotFoundError:
                    print("LinkNotFound")

                except PermissionError:
                    print("PermissionDenied")

                except OSError as error:
                    print(f"RemovalError: {error}")

        elif arguments and arguments[0]=="-d":
                if len(arguments)<2:
                    print("Usage: rm -d <directory>")
                    return

                directory = arguments[1]

                try:
                    path = os.path.isdir(directory)
                    print(path)
                    os.remove(directory) if path == True else print("Not a path")
                    print(f"DirectoryDeleted: {directory}")

                except FileNotFoundError:
                    print("DirectoryNotFound")

                except PermissionError:
                    print("PermissionDenied")

                except OSError as error:
                    print(f"RemovalError: {error}")

        elif arguments and arguments[0]=="FORCE":

                if len(arguments)<2:
                    print("Usage: rm FORCE <directory>")
                    return

                directory = arguments[1]

                try:
                    path = os.path.isdir(directory)
                    shutil.rmtree(directory) if path == True else print("not a path")
                    print(f"DirectoryDeleted: {directory}")

                except FileNotFoundError:
                    print("DirectoryNotFound")
                
                except NotADirectoryError:
                    print("Specified directory not a directory")

                except PermissionError:
                    print("PermissionDenied")

                except OSError as error:
                    print(f"RemovalError: {error}")

        elif arguments and arguments[0]=="EMPTY":

            if len(arguments)<2:
                    print("Usage: rm EMPTY<directory>")
                    return

            directory = arguments[1]

            try:
                path = os.path.isdir(directory)
                os.rmdir(directory) if path == True else print("not a path")
                print(f"DirectoryDeleted: {directory}")

            except FileNotFoundError:
                print("DirectoryNotFound")
            
            except NotADirectoryError:
                print("Specified directory not a directory")

            except PermissionError:
                print("PermissionDenied")

            except OSError as error:
                print(f"RemovalError: {error}")



    elif command == "touch":

        if not arguments:
            print("Usage: touch <filename>")
            return

        for filename in arguments:
            try:
                with open(filename, "a"):
                    os.utime(filename, None)
                    print(f"File created/updated: {filename}")
            except PermissionError:
                print(f"Permission denied: {filename}")
            except IsADirectoryError:
                print(f"Cannot touch directory: {filename}")
            except OSError as error:
                print(f"Error: {error}")

    elif command == "sl":
        if len(arguments)<3 or arguments[0] != "-SYMLINK":
            print("Usage: ln -SYMLINK <target> <link_name>")
            return

        target = arguments[1]
        link_name = arguments[2]

        if not os.path.exists(target):
            print("Target does not exist")
            return
        try:
            target_path = os.path.abspath(target)
            link_path = os.path.abspath(link_name)

            os.symlink(
                target_path,
                link_path,
                target_is_directory=os.path.isdir(target_path)
            ) 
            print(f"Symbolic link created: {link_name} -> {target}")

        except FileExistsError:
                print("LinkAlreadyExist")

        except PermissionError:
            print("PermissionDenied. Check windows symbolic link permission")

        except OSError as error:
            print(f"Unable to create symbolic link: {error}")

    elif command == "start":
        if not arguments:
            print("Usage: start <folder/file/class/URL>")
            return

        try:
            os.startfile(arguments[0])

        except FileNotFoundError:
            print("File, Folder or Package not found")

        except OSError as error:
            print(f"Unable to start: {error}")

def execute_external(command, arguments):

    try:
        subprocess.run(
            [command] + arguments, check=False
        )
    except FileNotFoundError:
        print(f"OCtoraShell: command not found <{command}>")
        print("Type 'help' to see available commands")
        print(os.getcwd())

    except OSError as error:
        print(f"Execution error: {error}")
        print(os.getcwd())


def shell_parser():

    print("""
    Welcome to OCtoraShell v0.9.0

    ABOUT:
        OCtoraShell is a Python-powered command-line environment designed for scientific computing,
        data science, statistical analysis, machine learning, deep learning, and generative AI.
        
    AIM:
        OCtoraShell aims to provide an integrated environment for data manipulation, computational research,
        statistical research, model development, experimentation, and intelligent computing.
    
        OCtoraShell is built around modularity, flexibility, and extensibility.
        
    VERSION:
        version: 0.9.0
    """)

    print("Type 'help' to see available commands")

    while True:

        try:
            user_input = input(f"OCtoraShell {os.getcwd()} #  ").strip()
            
            if not user_input:
                continue
            tokens = shlex.split(user_input)
            command = tokens[0]
            arguments = tokens[1:]

            if command == "-q":
                print("Quitting OCtoraShell...")
                print(os.getcwd())
                break
            builtin = {"help", "pwd", "ls", "cd", "mkdir", "pid", "ppid", "me", "Fetch-OS", "OS-version",
                       "cp", "touch", "mv", "rm", "tree", "explorer", "sl", "start"}

            if command in builtin:
                execute_builtin(command, arguments)

            else:
                execute_external(command, arguments)
                

        except KeyboardInterrupt:
            print("\nUse '<-q>' to leave OCtoraShell")

        except EOFError:
            print("\n Quitting OCtoraShell...")

            break






if __name__ == "__main__":
    shell_parser()