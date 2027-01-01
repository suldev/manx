import sys

verbose = False
stream = sys.stdout

def section(message):
    print(f":: {message}", file=stream)

def info(message):
    print (f"II {message}", file=stream)

def warn(message):
    print (f"WW {message}", file=stream)

def error(message):
    print (f"EE {message}", file=stream)

def fatal(message):
    print (f"FF {message}", file=stream)
    sys.exit(1)

def debugstop(message):
    print (f"DS {message}", file=stream)
    quit()

def debug(message):
    if verbose:
        print (f"DD {message}", file=stream)