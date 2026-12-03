
import os
import platform
import sys
import subprocess

# print("Hex Shell Investigation")
# print("------------------------")
print("Operating system:", platform.system())
# print("OS Version:", platform.version())
# print("Working Directory:", os.getcwd())
# print("Python Version:", sys.version)
# print("Python Executable:", sys.executable)
# print("Username:", os.getlogin())

print("Current process ID:", os.getpid())
print("Parent process ID:", os.getppid())
print("Python Executable:",
      os.path.abspath(
          subprocess.check_output(["python", "--version"],
                                  stderr=subprocess.STDOUT).decode().strip()
      ) if False else subprocess.check_output(["python", "-c", "import sys; print(sys.executable)"]).decode().strip())



