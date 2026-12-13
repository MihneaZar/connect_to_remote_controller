from pathlib import Path
import subprocess
import shutil
import stat
import os


# dumbass function needed to delete .git 
def readonly_to_writable(foo, file, err):
    if Path(file).suffix in ['.idx', '.pack'] and 'PermissionError' == err[0].__name__:
        os.chmod(file, stat.S_IWRITE)
        foo(file)

# install requirements
subprocess.run("pip install -r reqs.txt".split()) 

# install custom module ConsoleListInterface
try:
    import ConsoleListInterface
    print("\nConsoleListInterface is already installed.")
except:
    # clone git repo
    subprocess.run("git clone https://github.com/MihneaZar/ConsoleListInterface".split())
    # move to ConsoleListInterface directory and install module
    os.chdir("ConsoleListInterface")
    subprocess.run("pip install .".split())
    # move back from ConsoleListInterface directory and delete it
    os.chdir("..")
    shutil.rmtree("ConsoleListInterface", onerror=readonly_to_writable)

