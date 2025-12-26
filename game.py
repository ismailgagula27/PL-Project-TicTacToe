#!/usr/bin/env python3
"""
Tic-Tac-Toe console game
- Single player (AI: Easy / Normal / Hard with minimax)
- Multiplayer (two humans on same machine)
- Colored X and O (ANSI, optional)
- Input: 1–9 or row,col
"""

import os
import random
import sys

# --------------------------
# Terminal color handling
# --------------------------
USE_COLOR = True
try:
    import colorama
    colorama.init()
except Exception:
    pass

def colored(text, code):
    return f"\033[{code}m{text}\033[0m" if USE_COLOR else text

def color_x(s): return colored(s, "1;31")
def color_o(s): return colored(s, "1;36")

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")

# --------------------------
# Game logic
# --------------------------
WIN_LINES = [
    (0,1,2),(3,4,5),(6,7,8),
    (0,3,6),(1,4,7),(2,5,8),
    (0,4,8),(2,4,6)
]

def empty_board():
    return [" "] * 9

def board_display(board):
    cells = []
    for i,v in enumerate(board,1):
        if v == "X": cells.append(color_x("X"))
        elif v == "O": cells.append(color_o("O"))
        else: cells.append(str(i))
    return (
        f" {cells[0]} | {cells[1]} | {cells[2]} \n"
        "---+---+---\n"
        f" {cells[3]} | {cells[4]} | {cells[5]} \n"
        "---+---+---\n"
        f" {cells[6]} | {cells[7]} | {cells[8]} "
    )

def check_winner(board):
    for a,b,c in WIN_LINES:
        if board[a] != " " and board[a] == board[b] == board[c]:
            return board[a]
    if all(cell != " " for cell in board):
        return "Draw"
    return None

def available_moves(board):
    return [i for i,v in enumerate(board) if v == " "]

# --------------------------
# AI
# --------------------------
def ai_easy(board, symbol):
    return random.choice(available_moves(board))

def ai_normal(board, symbol):
    opponent = "O" if symbol == "X" else "X"

    for m in available_moves(board):
        b = board.copy(); b[m] = symbol
        if check_winner(b) == symbol:
            return m

    for m in available_moves(board):
        b = board.copy(); b[m] = opponent
        if check_winner(b) == opponent:
            return m

    if board[4] == " ": return 4

    corners = [c for c in [0,2,6,8] if board[c] == " "]
    if corners: return random.choice(corners)

    edges = [e for e in [1,3,5,7] if board[e] == " "]
    return random.choice(edges)

def minimax(board, turn, ai):
    winner = check_winner(board)
    if winner == ai: return 1, None
    if winner == "Draw": return 0, None
    if winner: return -1, None

    best = -999 if turn == ai else 999
    best_move = None

    for m in available_moves(board):
        board[m] = turn
        score,_ = minimax(board, "O" if turn=="X" else "X", ai)
        board[m] = " "

        if turn == ai and score > best:
            best, best_move = score, m
        elif turn != ai and score < best:
            best, best_move = score, m

    return best, best_move

def ai_hard(board, symbol):
    _, move = minimax(board, symbol, symbol)
    return move

AI = {"easy": ai_easy, "normal": ai_normal, "hard": ai_hard}

# --------------------------
# Input
# --------------------------
def parse_move(raw):
    raw = raw.strip()
    if raw.isdigit() and 1 <= int(raw) <= 9:
        return int(raw) - 1
    if "," in raw:
        try:
            r,c = map(int, raw.split(","))
            if 1<=r<=3 and 1<=c<=3:
                return (r-1)*3 + (c-1)
        except:
            pass
    return None

# --------------------------
# Game loop
# --------------------------
def play_game(state):
    board = state["board"]
    turn = "X"

    while True:
        clear_screen()
        print(board_display(board))

        result = check_winner(board)
        if result:
            if result == "Draw":
                print(colored("\nIt's a draw!", "1;33"))
            else:
                winner = state["p1"] if state["p1"]["symbol"] == result else state["p2"]
                print(colored(f"\n{winner['name']} ({result}) wins!", "1;32"))

            while True:
                c = input("\n(r) Play again  |  (m) Main menu  |  (e) Exit: ").lower()
                if c == "r":
                    state["board"] = empty_board()
                    return "replay"
                if c == "m": return "menu"
                if c == "e": sys.exit()

        player = state["p1"] if state["p1"]["symbol"] == turn else state["p2"]

        if state["mode"] == "single" and player["name"] == "Computer":
            move = AI[state["difficulty"]](board.copy(), player["symbol"])
        else:
            while True:
                move = parse_move(input(f"{player['name']} ({player['symbol']}): "))
                if move is not None and board[move] == " ":
                    break
                print("Invalid move.")

        board[move] = turn
        turn = "O" if turn == "X" else "X"

# --------------------------
# Setup & Menu
# --------------------------
def setup_new_game():
    clear_screen()
    first = input("Play as X or O [X]: ").upper() or "X"
    mode = input("Mode: (1) Single  (2) Multi [1]: ") or "1"

    if mode == "2":
        return {
            "board": empty_board(),
            "mode": "multi",
            "p1": {"name": input("Player 1 name: ") or "Player 1", "symbol": "X"},
            "p2": {"name": input("Player 2 name: ") or "Player 2", "symbol": "O"}
        }

    diff = input("Difficulty: (1) Easy (2) Normal (3) Hard [2]: ") or "2"
    diff_map = {"1":"easy","2":"normal","3":"hard"}

    human = {"name": input("Your name: ") or "You", "symbol": first}
    ai = {"name": "Computer", "symbol": "O" if first=="X" else "X"}

    return {
        "board": empty_board(),
        "mode": "single",
        "difficulty": diff_map[diff],
        "p1": human if human["symbol"]=="X" else ai,
        "p2": ai if human["symbol"]=="X" else human
    }

def main_menu():
    while True:
        clear_screen()
        print(colored("=== TIC TAC TOE ===", "1;35"))
        print("1) New Game")
        print("2) Exit")
        c = input("Choose [1]: ") or "1"

        if c == "1":
            state = setup_new_game()
            while True:
                action = play_game(state)
                if action == "menu": break
        elif c == "2":
            sys.exit()

if __name__ == "__main__":
    main_menu()
