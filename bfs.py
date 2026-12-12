from collections import deque
from dataclasses import dataclass
from time import perf_counter
from grid import GridMap,Position
from validation import is_safe_cell

@dataclass
class SearchResult:
    path: None | list[Position] # (its datatype is None or list of Position "sequence cells")
    explored_states : int
    execution_time : float


def reconstruct_path(parent:dict[Position,Position|None], target : Position):
    reversed_path : list[Position] = []
    current = target
    while current is not None:
        reversed_path.append(current)
        current = parent[current]
    reversed_path.reverse()
    return reversed_path

def find_shortest_safe_path(grid:GridMap):
    if grid.start is None:
        return SearchResult(None,0,0)
    start_time = perf_counter()
    
    queue = deque([grid.start])
    earliest_arrival : dict[Position,int] = {grid.start:0}
    parent : dict[Position,Position|None] = {grid.start : None}
    """
    parent is a dict where the key is the current cell (neighbors)
    and the value is the parent of this cell (the prevues cell)
    """
    explored_states = 0
    directions = [(-1,0),(1,0),(0,-1),(0,1)] # up ,down, left, right 
    
    while queue:
        current = queue.popleft()
        explored_states += 1 
        
        if current == grid.exit_pos:
            elapsed_time = perf_counter() - start_time
            path = reconstruct_path(parent , current)
            return SearchResult(path,explored_states,elapsed_time)
        next_time = earliest_arrival[current] + 1
        
        for dr,dc in directions:
            neighbor = (current[0] + dr , current[1] + dc)
            if neighbor not in earliest_arrival and is_safe_cell(grid, neighbor, next_time):
                earliest_arrival[neighbor] = next_time
                parent[neighbor] = current
                queue.append(neighbor)
    elapsed_time = perf_counter() - start_time
    return SearchResult(
        path=None,
        explored_states=explored_states,
        execution_time=elapsed_time,
    )