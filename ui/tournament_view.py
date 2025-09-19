import os
from core.points import ROUND_LABELS

def clear_screen():
    os.system("cls")

def total_pages_for_round(t, round_idx: int) -> int:
    matches = t.rounds[round_idx]
    return (len(matches) - 1) // t.matches_per_page + 1

def print_page(t):
    matches = t.rounds[t.view_round]
    total_pages = total_pages_for_round(t, t.view_round)
    start = t.view_page * t.matches_per_page
    end = min(start + t.matches_per_page, len(matches))
    round_name = t.policy.round_label(t.view_round)

    print(f"{t.name} — {round_name} (Page {t.view_page+1}/{total_pages})")
    print("-" * 56)
    for i in range(start, end):
        p1, p2, w = matches[i]
        if w is None:
            print(f"{i+1:2d}. {p1.name} vs {p2.name}")
        else:
            print(f"{i+1:2d}. {p1.name} vs {p2.name} → {w.name}")

    status = []
    if t.winner is not None:
        status.append("Champion decided (points will be added on quit)")
    elif t.you_alive and t.my_match_index is not None:
        status.append("Your round active" + (" (pre-sim done)" if t.pre_simulated else ""))
    elif not t.you_alive:
        status.append("You are eliminated (browse freely; press p to finish event)")

    print("\nControls: ↑/↓ page | ←/→ round | p simulate/play | q save & quit")
    if status:
        print("Status:", " | ".join(status))
