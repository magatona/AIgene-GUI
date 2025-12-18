import sys
import os

print("--- Python Debug Info ---")
print(f"Executable: {sys.executable}")
print(f"Version: {sys.version}")
print("sys.path:")
for p in sys.path:
    print(f"  - {p}")
print("-------------------------")

try:
    import tkinter
    print("✅ Tkinter is available.")
except ImportError as e:
    print(f"❌ Failed to import Tkinter: {e}")
    sys.exit(1)

sys.exit(0)
