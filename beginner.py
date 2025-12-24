import random
import time
import os


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def get_card_value():
    """Returns a random card value from an infinite deck."""
    # 0 represents 10, J, Q, K
    cards = [1, 2, 3, 4, 5, 6, 7, 8, 9, 0, 0, 0, 0]
    return random.choice(cards)


def calc_baccarat_score(hand):
    return sum(hand) % 10


def play_hand(balance):
    print(f"\n--- NEW HAND (Balance: ${balance}) ---")

    # 1. Place Bet
    while True:
        try:
            bet = int(input("Place your bet: "))
            if 0 < bet <= balance:
                break
            print("Invalid amount.")
        except ValueError:
            print("Enter a number.")

    choice = input("Bet on [P]layer or [B]anker? ").upper()
    if choice not in ["P", "B"]:
        choice = "P"  # Default to Player

    # 2. Deal
    player_hand = [get_card_value(), get_card_value()]
    banker_hand = [get_card_value(), get_card_value()]

    p_score = calc_baccarat_score(player_hand)
    b_score = calc_baccarat_score(banker_hand)

    print(f"Player dealt: {player_hand} -> Score: {p_score}")
    print(f"Banker dealt: {banker_hand} -> Score: {b_score}")
    time.sleep(1)

    # 3. Check for 'Natural' (Immediate Win)
    if p_score >= 8 or b_score >= 8:
        print("Natural! Game Over.")
        # No more cards are drawn.
        return determine_winner(p_score, b_score, bet, choice, balance)

    # 4. Player Third Card Rule
    player_third_card = None  # Initialize variable

    if p_score <= 5:
        player_third_card = get_card_value()
        player_hand.append(player_third_card)
        p_score = calc_baccarat_score(player_hand)
        print(f"Player draws: {player_third_card} -> New Score: {p_score}")
        time.sleep(1)
    else:
        print("Player Stands.")

    # 5. Banker Third Card Rule
    should_banker_draw = False

    if player_third_card is None:
        # If Player stood, Banker draws on 0-5
        if b_score <= 5:
            should_banker_draw = True
    else:
        # Complex Tableau
        if b_score <= 2:
            should_banker_draw = True
        elif b_score == 3:
            if player_third_card != 8:
                should_banker_draw = True
        elif b_score == 4:
            if player_third_card in [2, 3, 4, 5, 6, 7]:
                should_banker_draw = True
        elif b_score == 5:
            if player_third_card in [4, 5, 6, 7]:
                should_banker_draw = True
        elif b_score == 6:
            if player_third_card in [6, 7]:
                should_banker_draw = True
        # b_score 7 always stands

    if should_banker_draw:
        new_card = get_card_value()
        banker_hand.append(new_card)
        b_score = calc_baccarat_score(banker_hand)
        print(f"Banker draws: {new_card} -> New Score: {b_score}")
    else:
        print("Banker Stands.")

    # 6. Final Result
    return determine_winner(p_score, b_score, bet, choice, balance)


def determine_winner(p_score, b_score, bet, choice, balance):
    clear_screen()
    print("\n--- RESULT ---")
    print(f"Player Final: {p_score}")
    print(f"Banker Final: {b_score}")

    winner = "T"
    if p_score > b_score:
        winner = "P"
    elif b_score > p_score:
        winner = "B"

    if winner == "P":
        print("PLAYER WINS!")
        if choice == "P":
            balance += bet
            print(f"You won ${bet}!")
        elif choice == "B":
            balance -= bet
            print(f"You lost ${bet}.")

    elif winner == "B":
        print("BANKER WINS!")
        if choice == "B":
            # Banker commission (usually 5%, but we'll keep it simple for Beginner)
            balance += bet
            print(f"You won ${bet}!")
        elif choice == "P":
            balance -= bet
            print(f"You lost ${bet}.")

    else:
        print("TIE!")
        print("Push. Money returned.")

    return balance


if __name__ == "__main__":
    money = 1000
    while money > 0:
        money = play_hand(money)
        if input("\nPlay again? (Enter = yes, q = quit): ") == "q":
            break
    print("Game Over!")
