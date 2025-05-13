from queue import PriorityQueue

def main():
    AstarSearch([[0,0]], 0, 0, 3, 3)

def AstarSearch(Grid->[][], start_i, start_j, goal_i, goal_j):
    startNode = Grid[start_i][start_j]
    goalNode = Grid[goal_i][goal_j]
    neighbors = expand(Grid, start_i, start_j)


def expand(Grid, start_i, start_j):
    