import random
import os
import json
import time
from colorama import Fore, Style, init

init(autoreset=True)

# --- Config ---
MONEY_FILE = "_money.json"
CARDS_FILE = "_cards.json"
STARTING_MONEY = 1000
COMMISSION = 0.05  # 5% tax on Banker wins
TIE_PAYOUT = 8  # 8:1 payout for Ties


# --- 1. Infrastructure (Money & Assets) ---
def load_json(filename, default):
    if not os.path.exists(filename):
        return default
    try:
        with open(filename, "r", encoding="utf-8") as f:
            content = f.read()
            return json.loads(content) if content else default
    except:
        return default


def save_money(amount):
    with open(MONEY_FILE, "w") as f:
        json.dump({"balance": amount}, f)


ASSETS = load_json(CARDS_FILE, {})


# --- 2. The Finite Shoe (8 Decks) ---
def create_shoe():
    """Baccarat uses 8 decks to prevent counting."""
    suits = ["Hearts", "Diamonds", "Clubs", "Spades"]
    ranks = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]
    shoe = []
    for _ in range(8):  # 8 Decks
        for suit in suits:
            for rank in ranks:
                shoe.append((rank, suit))
    random.shuffle(shoe)
    return shoe


def get_baccarat_value(rank):
    if rank in ["10", "J", "Q", "K"]:
        return 0
    if rank == "A":
        return 1
    return int(rank)


# --- 3. Visuals ---
def render_hand(hand, name):
    """Prints ASCII cards side-by-side."""
    if not ASSETS:
        print(f"{name}: {hand}")  # Fallback if JSON missing
        return

    lines = ["", "", "", "", ""]
    template = ASSETS["template"]

    for rank, suit in hand:
        symbol = ASSETS["suits"][suit]
        color = Fore.RED if suit in ["Hearts", "Diamonds"] else Fore.CYAN

        for i, line in enumerate(template):
            formatted = line.format(rank=rank, suit=symbol)
            lines[i] += f"{color}{formatted}{Style.RESET_ALL} "

    print(f"\n{Fore.YELLOW}{name}{Style.RESET_ALL}")
    for line in lines:
        print(line)


# --- 4. Core Logic ---
def get_score(hand):
    total = sum(get_baccarat_value(card[0]) for card in hand)
    return total % 10


def play_round(shoe, balance):
    os.system("cls" if os.name == "nt" else "clear")
    print(f"{Fore.GREEN}--- INTERMEDIATE BACCARAT ---{Style.RESET_ALL}")
    print(f"Balance: ${balance:.2f} | Cards in Shoe: {len(shoe)}")

    # 1. Betting
    while True:
        try:
            bet = int(input("Bet Amount: "))
            if 0 < bet <= balance:
                break
            print("Invalid amount.")
        except:
            pass

    print("Bet on: [P]layer (1:1), [B]anker (0.95:1), [T]ie (8:1)")
    choice = input("Choice: ").upper()
    if choice not in ["P", "B", "T"]:
        choice = "P"

    # 2. Dealing
    if len(shoe) < 10:
        shoe = create_shoe()  # Reshuffle if low

    player_hand = [shoe.pop(), shoe.pop()]
    banker_hand = [shoe.pop(), shoe.pop()]

    # 3. Natural Check
    p_score = get_score(player_hand)
    b_score = get_score(banker_hand)

    render_hand(player_hand, f"PLAYER ({p_score})")
    render_hand(banker_hand, f"BANKER ({b_score})")

    if p_score >= 8 or b_score >= 8:
        print(f"\n{Fore.MAGENTA}✨ NATURAL! ✨{Style.RESET_ALL}")
        finalize_game(p_score, b_score, bet, choice, balance)
        return shoe, update_balance(p_score, b_score, bet, choice, balance)

    # 4. Third Card Rules
    time.sleep(1)

    # Player Draws?
    p_3rd = None
    if p_score <= 5:
        p_3rd = shoe.pop()
        player_hand.append(p_3rd)
        p_score = get_score(player_hand)
        print("\nPlayer draws third card...")
        render_hand([p_3rd], "THIRD CARD")
    else:
        print("\nPlayer Stands.")

    # Banker Draws?
    should_draw = False
    if p_3rd is None:
        if b_score <= 5:
            should_draw = True
    else:
        p3_val = get_baccarat_value(p_3rd[0])
        if b_score <= 2:
            should_draw = True
        elif b_score == 3 and p3_val != 8:
            should_draw = True
        elif b_score == 4 and p3_val in [2, 3, 4, 5, 6, 7]:
            should_draw = True
        elif b_score == 5 and p3_val in [4, 5, 6, 7]:
            should_draw = True
        elif b_score == 6 and p3_val in [6, 7]:
            should_draw = True

    if should_draw:
        b_3rd = shoe.pop()
        banker_hand.append(b_3rd)
        b_score = get_score(banker_hand)
        print("\nBanker draws third card...")
        render_hand([b_3rd], "THIRD CARD")
    else:
        print("\nBanker Stands.")

    # 5. Finalize
    print(f"\n{Fore.YELLOW}FINAL: Player {p_score} - Banker {b_score}{Style.RESET_ALL}")
    return shoe, update_balance(p_score, b_score, bet, choice, balance)


def update_balance(p, b, bet, choice, balance):
    winner = "T"
    if p > b:
        winner = "P"
    elif b > p:
        winner = "B"

    winnings = 0

    if winner == "P":
        print(f"{Fore.GREEN}PLAYER WINS!{Style.RESET_ALL}")
        if choice == "P":
            winnings = bet
            print(f"You won ${winnings}!")
        elif choice == "B" or choice == "T":
            winnings = -bet
            print(f"You lost ${bet}.")

    elif winner == "B":
        print(f"{Fore.RED}BANKER WINS!{Style.RESET_ALL}")
        if choice == "B":
            # Commission Logic
            commission = bet * COMMISSION
            winnings = bet - commission
            print(f"You won ${bet} - ${commission:.2f} tax = ${winnings:.2f}")
        elif choice == "P" or choice == "T":
            winnings = -bet
            print(f"You lost ${bet}.")

    else:
        print(f"{Fore.CYAN}TIE GAME!{Style.RESET_ALL}")
        if choice == "T":
            winnings = bet * TIE_PAYOUT
            print(f"JACKPOT! You won ${winnings}!")
        else:
            winnings = 0
            print("Push. Bet returned.")

    new_balance = balance + winnings
    save_money(new_balance)
    return new_balance


if __name__ == "__main__":
    current_shoe = create_shoe()
    # Handle money loading safely
    data = load_json(MONEY_FILE, {"balance": STARTING_MONEY})
    current_balance = data.get("balance", STARTING_MONEY)

    while current_balance > 0:
        current_shoe, current_balance = play_round(current_shoe, current_balance)
        if input("\nPlay again? (y/n): ").lower() != "y":
            break
