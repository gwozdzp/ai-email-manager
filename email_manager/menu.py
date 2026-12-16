import runpy

OPTIONS = {
    "1": ("Kontakte anzeigen", "email_manager.contacts"),
    "2": ("Neue Mails laden, analysieren, freigeben", "email_manager.run"),
    "3": ("Probelauf für ein Zeitfenster", "email_manager.probelauf"),
    "q": ("Beenden", None),
}

while True:
    print()
    for key, (text, _) in OPTIONS.items():
        print(f"  {key}  {text}")
    choice = input("Auswahl: ").strip().lower()
    if choice not in OPTIONS:
        print("Unbekannte Eingabe.")
        continue
    module = OPTIONS[choice][1]
    if module is None:
        break
    runpy.run_module(module, run_name="__main__")