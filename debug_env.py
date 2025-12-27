import sys
import os
print(f"Python Executable: {sys.executable}")
print(f"CWD: {os.getcwd()}")
print("sys.path:")
for p in sys.path:
    print(f"  {p}")

try:
    import undetected_chromedriver as uc
    print("Import SUCCESS: undetected_chromedriver")
    print(f"File: {uc.__file__}")
except ImportError as e:
    print(f"Import FAILED: {e}")

try:
    import selenium
    print("Import SUCCESS: selenium")
except ImportError as e:
    print(f"Import FAILED: selenium")
