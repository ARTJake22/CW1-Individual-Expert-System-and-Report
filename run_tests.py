from engine import Engine
from knowledge import CRITICAL, FAULTS, RULES

Y, N, U = 1.0, -1.0, 0.0  # yes, no, don't know
HEALTHY = {"power_signs": Y, "windows_loads": Y, "charger_light": Y,
           "other_devices_ok": Y, "external_works": Y, "other_charger_works": U}
RUNNING = {"hot", "stop_errors", "drive_noise", "battery_drains_fast", "wifi_fails"}

# id, scenario, answers, expected top fault, questions that must not be asked
TESTS = [
    ("T01", "Dead; another charger works", {"power_signs": N, "other_charger_works": Y}, "faulty_charger", RUNNING),
    ("T02", "Dead; another charger fails too", {"power_signs": N, "other_charger_works": N}, "power_circuit_fault", RUNNING),
    ("T03", "Dead; no spare charger; charger light off", {"power_signs": N, "charger_light": N}, "faulty_charger", RUNNING),
    ("T04", "Not charging; another charger works", {"battery_not_charging": Y, "other_charger_works": Y}, "faulty_charger", ()),
    ("T05", "Battery drains quickly", {"battery_drains_fast": Y}, "worn_battery", ()),
    ("T06", "Swollen battery", {"battery_swollen": Y, "battery_drains_fast": Y}, "dangerous_battery", {"power_signs"}),
    ("T07", "Black screen; external monitor works", {"screen_blank": Y, "external_works": Y}, "screen_fault", {"stop_errors"}),
    ("T08", "Black screen; beeps; no monitor to test", {"screen_blank": Y, "external_works": U, "beeps": Y}, "memory_fault", {"stop_errors"}),
    ("T09", "Black on both screens; no beeps", {"screen_blank": Y, "external_works": N}, "mainboard_fault", {"stop_errors"}),
    ("T10", "'No boot device' message", {"windows_loads": N, "drive_warning": Y}, "failing_drive", {"stop_errors"}),
    ("T11", "Grinding noise; laptop only has an SSD", {"drive_noise": Y, "has_ssd_only": Y, "fan_bad": Y}, "failed_fan", ()),
    ("T12", "Hot, shuts down, dusty vents", {"hot": Y, "sudden_shutdown": Y, "vents_dusty": Y}, "blocked_cooling", ()),
    ("T13", "As T12, and battery drains quickly", {"hot": Y, "sudden_shutdown": Y, "vents_dusty": Y, "battery_drains_fast": Y}, "blocked_cooling", ()),
    ("T14", "Shuts down suddenly but stays cool", {"sudden_shutdown": Y}, "worn_battery", ()),
    ("T15", "Stop codes after a new driver", {"stop_errors": Y, "recent_change": Y}, "driver_fault", ()),
    ("T16", "Stop codes; memory test fails", {"stop_errors": Y, "memory_test_failed": Y}, "memory_fault", ()),
    ("T17", "Wi-Fi fails on laptop only", {"wifi_fails": Y}, "wifi_adapter_fault", ()),
    ("T18", "Wi-Fi fails on every device", {"wifi_fails": Y, "other_devices_ok": N}, "router_fault", ()),
    ("T19", "'Don't know' to everything", None, None, ()),
    ("T20", "Healthy laptop", {}, None, ()),
    # Second round: new scenarios written before version 2 was first run
    ("T21", "Dead; no spare charger; charger light on", {"power_signs": N}, "power_circuit_fault", RUNNING),
    ("T22", "Clicking noise; drive type not known", {"drive_noise": Y, "has_ssd_only": U}, "failing_drive", ()),
    ("T23", "'Probably' hot and shutting down; dusty", {"hot": 0.6, "sudden_shutdown": 0.6, "vents_dusty": Y}, "blocked_cooling", ()),
    ("T24", "Windows will not load; no drive message", {"windows_loads": N}, "corrupt_windows", {"stop_errors"}),
    ("T25", "Wi-Fi fails; airplane mode on", {"wifi_fails": Y, "airplane_on": Y}, "wifi_switched_off", {"other_devices_ok"}),
    ("T26", "Hot, loud, rattling fan; clean vents", {"hot": Y, "fan_loud": Y, "fan_bad": Y}, "failed_fan", ()),
]


def main():
    passed = 0
    for test_id, name, answers, expected, banned in TESTS:
        def ask(symptom, stack):
            return U if answers is None else {**HEALTHY, **answers}.get(symptom, N)
        engine = Engine(RULES, ask)
        results = engine.diagnose(FAULTS, CRITICAL)
        top = results[0][0] if results else None
        wasted = sorted(set(banned) & set(engine.asked))
        ok = top == expected and not wasted
        passed += ok
        print(f"{test_id} {'PASS' if ok else 'FAIL'} | {name} | expected {expected} | got "
              f"{', '.join(f'{f} {b:.2f}' for f, b in results) or None} | {len(engine.asked)} questions"
              + (f" | pointless: {', '.join(wasted)}" if wasted else ""))
    print(f"{passed}/{len(TESTS)} passed")


if __name__ == "__main__":
    main()
