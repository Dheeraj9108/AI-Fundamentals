import os

START_SEQUENCE = "\033[90m" # ANSI excape code foe gray text
END_SEQUENCE = "\033[0m" # ANSI excape code to reset text color

def log(text):
    if os.getenv("DEBUG") == "True":
        print(f"  {START_SEQUENCE}{text}{END_SEQUENCE}")