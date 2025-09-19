import os
from core.models import Player
from core.tournament import Tournament
from core.points import PointsPolicy
from storage.repositories import PlayerRepo, TournamentRepo
from storage.paths import SAVE_DIR_TOURNAMENTS
from .term_keys import read_key
from .tournament_view import clear_screen, print_page, total_pages_for_round

TOUR_FILE = "ATP1000_Demo.json"

def ensure_players():
    players = PlayerRepo.load_players()
    if not players:
        players = [Player(f"Player {i+1}") for i in range(63)]
        players.append(Player("🇨🇦 You (R. Lloyd-Laval)"))
        PlayerRepo.save_players(players)
    return players

def show_leaderboard(players, top_n=10):
    clear_screen()
    print("=== World Rankings (sum of last 52 weeks) ===")
    sorted_players = sorted(players, key=lambda x: x.current_points, reverse=True)
    for rank, p in enumerate(sorted_players[:top_n], 1):
        print(f"{rank:2d}. {p.name:25} {p.current_points} pts")
    input("\nSaved. Press Enter to return...")

def tournament_menu():
    policy = PointsPolicy()
    players = ensure_players()

    # resume if exists
    t = TournamentRepo.load_tournament(players, TOUR_FILE, policy=policy)
    if t is None:
        t = Tournament("ATP 1000 Demo", players, matches_per_page=8, policy=policy)
        TournamentRepo.save_tournament(t, TOUR_FILE)

    while True:
        clear_screen()
        print_page(t)
        key = read_key()
        if key is None:
            continue

        if key == 'q':
            # award if finished; archive; always save players
            if t.winner is not None:
                t.award_to_players()
                PlayerRepo.save_players(players)
                TournamentRepo.archive_tournament(TOUR_FILE)
            else:
                TournamentRepo.save_tournament(t, TOUR_FILE)
            break

        elif key == 'p':
            if t.winner is not None:
                # already done: ensure awarded & saved
                t.award_to_players()
                PlayerRepo.save_players(players)
                continue

            if t.you_alive and t.my_match_index is not None:
                if not t.pre_simulated:
                    t.simulate_until_my_match()
                    TournamentRepo.save_tournament(t, TOUR_FILE)
                else:
                    # jump to your page then ask
                    t.view_round = t.active_round
                    t.view_page = t.my_match_index // t.matches_per_page
                    clear_screen()
                    print_page(t)
                    t.play_my_match()
                    t.simulate_rest_of_active_round()
                    if t.you_alive:
                        t.advance_active_round()
                    TournamentRepo.save_tournament(t, TOUR_FILE)
            else:
                # finish now, save, but allow browsing (user must press q to leave)
                t.auto_finish_to_champion()
                TournamentRepo.save_tournament(t, TOUR_FILE)

        elif key == 'UP':
            t.view_page = max(0, t.view_page - 1)
            TournamentRepo.save_tournament(t, TOUR_FILE)
        elif key == 'DOWN':
            t.view_page = min(total_pages_for_round(t, t.view_round) - 1, t.view_page + 1)
            TournamentRepo.save_tournament(t, TOUR_FILE)
        elif key == 'LEFT':
            if t.view_round > 0:
                t.view_round -= 1
                t.view_page = 0
                TournamentRepo.save_tournament(t, TOUR_FILE)
        elif key == 'RIGHT':
            if t.view_round < len(t.rounds) - 1:
                t.view_round += 1
                t.view_page = 0
                TournamentRepo.save_tournament(t, TOUR_FILE)

def main_menu():
    while True:
        clear_screen()
        print("Tennis Career — Main Menu\n")
        print("1) Play ATP 1000 Demo")
        print("2) View Rankings (Top 20)")
        print("q) Quit")
        choice = input("\nSelect: ").strip().lower()
        if choice == '1':
            tournament_menu()
        elif choice == '2':
            show_leaderboard(ensure_players(), top_n=20)
        elif choice == 'q':
            break
