import os
import random
import json
from pathlib import Path
from datetime import datetime


LOG_PATH = Path(__file__).parent / "log.txt"


def load_stats():
    if not LOG_PATH.exists():
        return {"wins": 0, "losses": 0, "streak_type": None, "streak_count": 0, "history": []}
    try:
        with LOG_PATH.open("r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        # If the file is corrupted, start fresh
        try:
            LOG_PATH.replace(LOG_PATH.with_suffix(".bak"))
        except Exception:
            pass
        return {"wins": 0, "losses": 0, "streak_type": None, "streak_count": 0, "history": []}


def save_stats(stats):
    with LOG_PATH.open("w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)


def record_result(stats, result):
    now = datetime.now().isoformat(sep=" ", timespec="seconds")
    stats.setdefault("history", []).append({"time": now, "result": result})
    if result == "WIN":
        stats["wins"] = stats.get("wins", 0) + 1
        if stats.get("streak_type") == "WIN":
            stats["streak_count"] = stats.get("streak_count", 0) + 1
        else:
            stats["streak_type"] = "WIN"
            stats["streak_count"] = 1
    else:
        stats["losses"] = stats.get("losses", 0) + 1
        if stats.get("streak_type") == "LOSE":
            stats["streak_count"] = stats.get("streak_count", 0) + 1
        else:
            stats["streak_type"] = "LOSE"
            stats["streak_count"] = 1


def print_stats(stats):
    wins = stats.get("wins", 0)
    losses = stats.get("losses", 0)
    streak_type = stats.get("streak_type")
    streak_count = stats.get("streak_count", 0)
    print(f"Total wins: {wins}   Total losses: {losses}")
    if streak_type:
        print(f"Current streak: {streak_count} {streak_type.lower()}(s)")
    else:
        print("No streak yet")


def play_round(player_choice: int):
    # Script picks a number 1-6; if it matches player's choice
    choice = random.randint(1, 6)
    print(f"Script chose: {choice}")
    return "LOSE" if choice == player_choice else "WIN"


def confirm_remove():
    print("This will permanently delete the game's log file: log.txt")
    print("To confirm, type REMOVE (in uppercase). Anything else cancels.")
    choice = input("> ").strip()
    return choice == "REMOVE"


def main():
    stats = load_stats()
    print("Harmless Russian Roulette — no real harm done.")
    print("Commands: play, remove, stats, help, quit")
    while True:
        cmd = input("command> ").strip().lower()
        if cmd in ("q", "quit", "exit"):
            break
        if cmd in ("h", "help"):
            print("play - play one round (1/6 lose chance)")
            print("remove - delete only log.txt after confirmation")
            print("stats - show current totals and streak")
            print("quit - exit")
            continue
        if cmd == "play":
            # ask the player to pick a number between 1 and 6
            try:
                raw = input("Pick a number (1-6): ").strip()
                player_num = int(raw)
                if not 1 <= player_num <= 6:
                    print("Please choose a number between 1 and 6.")
                    continue
            except ValueError:
                print("Invalid number input.")
                continue

            result = play_round(player_num)
            if result == "WIN":
                print("You picked a different number — WIN!")
            else:
                print("Exact match! You lost this round (harmless).")
            record_result(stats, result)
            save_stats(stats)
            print_stats(stats)
            continue
        if cmd == "stats":
            print_stats(stats)
            continue
        if cmd == "remove":
            if not LOG_PATH.exists():
                print("No log.txt file found to remove.")
                continue
            if confirm_remove():
                try:
                    os.remove(LOG_PATH)
                    stats = {"wins": 0, "losses": 0, "streak_type": None, "streak_count": 0, "history": []}
                    print("log.txt deleted.")
                except Exception as e:
                    print(f"Failed to delete log.txt: {e}")
            else:
                print("Deletion canceled.")
            continue
        print("Unknown command")


if __name__ == "__main__":
    main()
