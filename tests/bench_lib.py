import ollama

from email_manager.ai.assistant import SYSTEM, TOOLS
from email_manager.ai.classifier import MODEL


def run(faelle):
    richtig = param_ok = param_n = 0
    fehler = []
    for satz, erwartet, tage in faelle:
        antwort = ollama.chat(
            model=MODEL,
            messages=[{"role": "system", "content": SYSTEM},
                      {"role": "user", "content": satz}],
            tools=list(TOOLS.values()),
            think=False,
            options={"temperature": 0},
        )
        aufrufe = antwort.message.tool_calls or []
        gewaehlt = aufrufe[0].function.name if aufrufe else None
        gut = gewaehlt == erwartet
        richtig += gut
        zusatz = ""
        if gut and tage is not None:
            param_n += 1
            args = aufrufe[0].function.arguments or {}
            try:
                ok = int(args.get("days", -1)) == tage
            except (TypeError, ValueError):
                ok = False
            param_ok += ok
            zusatz = f"  Tage: {args.get('days')} ({'ok' if ok else 'erwartet ' + str(tage)})"
        if not gut:
            fehler.append((satz, erwartet, gewaehlt))
        print(f"{'OK    ' if gut else 'FALSCH'} {satz[:60]:60} -> {gewaehlt}{zusatz}")

    print(f"\nWerkzeugwahl richtig: {richtig} von {len(faelle)}")
    print(f"Zeitangabe richtig:   {param_ok} von {param_n}")
    for satz, erwartet, gewaehlt in fehler:
        print(f"  erwartet {erwartet}, gewählt {gewaehlt}: {satz}")