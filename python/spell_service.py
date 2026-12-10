
import sys
from contextlib import redirect_stdout

# Import the spelling correction function.
# Any unwanted print messages during import
# will be redirected to stderr.
with redirect_stdout(sys.stderr):
    from spell_corrector import correct_text

# Continuously receive input from C++.
for line in sys.stdin:

    input_text = line.strip()

    if input_text.lower() == "exit":
        break

    # Keep any debugging messages away from stdout.
    with redirect_stdout(sys.stderr):
        corrected_text = correct_text(input_text)

    # Send ONLY the corrected text to C++.
    sys.stdout.write(corrected_text + "\n")
    sys.stdout.flush()
