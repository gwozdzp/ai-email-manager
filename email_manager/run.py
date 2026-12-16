import runpy

from email_manager.analyze import analyze
from email_manager.sync import sync

sync()

print("\n== analyze ==")
analyze()

for step in ("review", "apply"):
    print(f"\n== {step} ==")
    runpy.run_module(f"email_manager.{step}", run_name="__main__")

print("\nFertig.")