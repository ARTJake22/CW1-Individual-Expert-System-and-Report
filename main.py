from engine import Engine
from knowledge import CRITICAL, FAULTS, QUESTIONS, RULES

ANSWERS = {"y": 1.0, "p": 0.6, "d": 0.0, "n": -1.0}


def ask(symptom, stack):
    while True:
        reply = input(f"\n{QUESTIONS[symptom]}\n"
                      "[y]es [p]robably [n]o [d]on't know [w]hy > ").strip().lower()[:1]
        if reply in ANSWERS:
            return ANSWERS[reply]
        if reply == "w" and stack:
            rule = stack[-1]
            print(f"  I am testing {rule.id}: IF {' AND '.join(rule.conditions)} "
                  f"THEN {rule.conclusion} (CF {rule.cf})")
            print(f"  Overall I am checking for: {stack[0].conclusion}")
        else:
            print("  Please type y, p, n, d or w.")


def main():
    print("LAPTOP FAULT DIAGNOSIS")
    engine = Engine(RULES, ask)
    results = engine.diagnose(FAULTS, CRITICAL)
    if not results:
        print("\nNo fault could be identified. Please consult a technician.")
    for fault, belief in results:
        print(f"\n{fault.replace('_', ' ').upper()} (certainty {belief:.0%})")
        print(f"  Advice: {FAULTS[fault]}")
        print("  How:", "\n       ".join(engine.how(fault)))


if __name__ == "__main__":
    main()
