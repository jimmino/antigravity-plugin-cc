"""Exit 0 if the file named on the command line is valid JSON."""
import json, sys
json.load(open(sys.argv[1]))
