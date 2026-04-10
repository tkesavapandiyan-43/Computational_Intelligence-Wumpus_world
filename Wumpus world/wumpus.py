import random
import time

class WumpusWorld:
    def __init__(self, n, m, points):
        self.n = n
        self.m = m
        self.points = points
        self.grid = [[[] for j in range(m)] for i in range(n)]
        self.agent_row = n - 1
        self.agent_col = 0
        self.direction = "RIGHT"
        self.arrow = True
        self.scream = 0
        self.game_over = False
        self.setup_environment()
        self.configure_percepts()
        self.verified = [[False for j in range(m)] for i in range(n)]
        self.verified[self.agent_row][self.agent_col] = True

    def setup_environment(self):
        cells = [(i, j) for i in range(self.n) for j in range(self.m)]
        cells.remove((self.n - 1, 0))
        self.wumpus = random.choice(cells)
        self.grid[self.wumpus[0]][self.wumpus[1]].append('W')
        cells.remove(self.wumpus)
        self.gold = random.choice(cells)
        self.grid[self.gold[0]][self.gold[1]].append('G')
        cells.remove(self.gold)
        pits = int(0.2 * self.n * self.m)
        self.pit_locations = []
        for i in range(pits):
            p = random.choice(cells)
            self.grid[p[0]][p[1]].append('P')
            self.pit_locations.append(p)
            cells.remove(p)
        print("\nDEBUG POSITIONS")
        print("Wumpus:", (self.wumpus[0] + 1, self.wumpus[1] + 1))
        print("Gold:", (self.gold[0] + 1, self.gold[1] + 1))
        print("Pits:", [(x + 1, y + 1) for x, y in self.pit_locations])

    def neighbours(self, r, c):
        moves = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        nb = []
        for dr, dc in moves:
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.n and 0 <= nc < self.m:
                nb.append((nr, nc))
        return nb

    def configure_percepts(self):
        for r, c in self.neighbours(*self.wumpus):
            self.grid[r][c].append('S')
        for i in range(self.n):
            for j in range(self.m):
                if 'P' in self.grid[i][j]:
                    for r, c in self.neighbours(i, j):
                        self.grid[r][c].append('B')
        r, c = self.gold
        self.grid[r][c].append('GL')

    def show_worlds(self):
        print("\nWORLD MAP (Progress)")
        for i in range(self.n):
            for j in range(self.m):
                if i == self.agent_row and j == self.agent_col:
                    print("A", end=" ")
                elif self.verified[i][j]:
                    print("V", end=" ")
                else:
                    print(".", end=" ")
            print()

    def show_world(self):
        print("\nWORLD MAP (Full Reveal)")
        for i in range(self.n):
            for j in range(self.m):
                if i == self.agent_row and j == self.agent_col:
                    print("A", end=" ")
                elif self.verified[i][j]:
                    print("V", end=" ")
                elif len(self.grid[i][j]) > 0:
                    print(self.grid[i][j][0], end=" ")
                else:
                    print(".", end=" ")
            print()

    def show_sensors(self):
        print("\nSENSOR VALUES FOR ALL CELLS")
        for i in range(self.n):
            for j in range(self.m):
                cell = self.grid[i][j]
                stench = 1 if 'S' in cell else 0
                breeze = 1 if 'B' in cell else 0
                glitter = 1 if 'GL' in cell else 0
                print(f"Cell({i+1},{j+1}) -> Stench:{stench} Breeze:{breeze} Glitter:{glitter} Bump:0 Scream:{self.scream}")
        print()

    def percept(self):
        cell = self.grid[self.agent_row][self.agent_col]
        stench = 1 if 'S' in cell else 0
        breeze = 1 if 'B' in cell else 0
        glitter = 1 if 'GL' in cell else 0
        return stench, breeze, glitter, 0, self.scream

    def move_forward(self):
        self.points -= 1
        r, c = self.agent_row, self.agent_col
        if self.direction == "RIGHT": c += 1
        elif self.direction == "LEFT": c -= 1
        elif self.direction == "UP": r -= 1
        elif self.direction == "DOWN": r += 1
        if r < 0 or r >= self.n or c < 0 or c >= self.m:
            print("BUMP sensor = 1")
            return
        self.agent_row, self.agent_col = r, c
        self.verified[self.agent_row][self.agent_col] = True
        cell = self.grid[r][c]
        if 'W' in cell:
            print("Agent eaten by Wumpus")
            self.points -= 1000
            self.game_over = True
        if 'P' in cell:
            print("Agent fell into Pit")
            self.points -= 1000
            self.game_over = True

    def turn_left(self):
        self.points -= 1
        dirs = ["UP", "LEFT", "DOWN", "RIGHT"]
        idx = dirs.index(self.direction)
        self.direction = dirs[(idx + 1) % 4]

    def turn_right(self):
        self.points -= 1
        dirs = ["UP", "RIGHT", "DOWN", "LEFT"]
        idx = dirs.index(self.direction)
        self.direction = dirs[(idx + 1) % 4]

    def grab(self):
        cell = self.grid[self.agent_row][self.agent_col]
        if 'GL' in cell:
            print("Gold grabbed. You win!")
            self.points += 1000
            self.game_over = True
        else:
            print("No gold here")

    def shoot(self):
        if not self.arrow:
            print("Arrow already used")
            return
        self.points -= 10
        self.arrow = False
        wr, wc = self.wumpus
        hit = False
        if self.direction == "RIGHT" and self.agent_row == wr and wc > self.agent_col: hit = True
        elif self.direction == "LEFT" and self.agent_row == wr and wc < self.agent_col: hit = True
        elif self.direction == "UP" and self.agent_col == wc and wr < self.agent_row: hit = True
        elif self.direction == "DOWN" and self.agent_col == wc and wr > self.agent_row: hit = True
        if hit:
            print("Wumpus killed")
            self.scream = 1
            if 'W' in self.grid[wr][wc]: self.grid[wr][wc].remove('W')
            self.show_sensors()
        else:
            print("Arrow missed")

    def check_end(self):
        if self.points <= 0:
            print("Points finished")
            self.game_over = True

def main():
    n = int(input("Rows: "))
    m = int(input("Columns: "))
    p = int(input("Initial points: "))
    mode = input("Play Mode ([M]anual or [A]utomatic Random): ").upper()

    game = WumpusWorld(n, m, p)

    while not game.game_over:
        game.show_worlds()
        s, b, g, bu, sc = game.percept()
        print("Agent Position -> Row:", game.agent_row + 1, "Column:", game.agent_col + 1)
        print("Agent Facing Direction:", game.direction)
        print(f"Current Cell Sensors -> Stench:{s} Breeze:{b} Glitter:{g} Bump:{bu} Scream:{sc}")
        print("Points:", game.points)

        if mode == "A":
            time.sleep(0.5)
            # Truly random choices that don't consider the goal
            action = random.choice(["F", "L", "R", "G", "S"])
            print(f"Automatic Random Choice: {action}")
        else:
            action = input("Action (F=Forward L=Left R=Right G=Grab S=Shoot): ").upper()

        if action == "F": game.move_forward()
        elif action == "L": game.turn_left()
        elif action == "R": game.turn_right()
        elif action == "G": game.grab()
        elif action == "S": game.shoot()

        game.check_end()

    game.show_world()
    print("\nGAME OVER. Final Points:", game.points)

if __name__ == "__main__":
    main()
