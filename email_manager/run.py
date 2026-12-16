import runpy

from email_manager.sync import sync

sync()

for step in ("analyze", "review", "apply"):
    print(f"\n== {step} ==")
    runpy.run_module(f"email_manager.{step}", run_name="__main__")

print("\nFertig.")