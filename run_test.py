import subprocess
import sys

# Simulate user inputs for testing
inputs = [
    "giovanni.piva@se.com",  # Username
    "Lapolapo79!",           # Password
    "2",                      # Mode: Alarms only (for quick test)
    "1",                      # Time selection: Last N hours
    "1",                      # Hours: 1 hour
    "2",                      # Status: Active alarms only
]

input_string = "\n".join(inputs) + "\n"

try:
    result = subprocess.run(
        [sys.executable, "extract_datapoints.py"],
        input=input_string,
        capture_output=True,
        text=True,
        timeout=120,
        cwd=r"C:\Users\sesa461947\AppData\Roaming\npm\twinthread_project_test with CLAUDE"
    )

    print("=" * 70)
    print("STDOUT:")
    print("=" * 70)
    print(result.stdout)

    if result.stderr:
        print("\n" + "=" * 70)
        print("STDERR:")
        print("=" * 70)
        print(result.stderr)

    print("\n" + "=" * 70)
    print(f"Exit Code: {result.returncode}")
    print("=" * 70)

except subprocess.TimeoutExpired:
    print("Process timed out after 120 seconds")
except Exception as e:
    print(f"Error: {e}")
