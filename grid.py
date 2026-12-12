from dataclasses import dataclass

Position = tuple[int,int]
EMPTY = 0
OBSTACLE = 1
@dataclass 
class GridMap:
    rows :int
    cols :int
    cells :list[list[int]] # 2d list 
    flood_times: list[list[float]]
    start: Position | None = None
    exit_pos: Position | None = None

def create_grid(rows,cols):
    if rows <=0 or cols <=0 :
        raise ValueError("Grid dimensions must be positive integers.")
    
    cells = []
    for _ in range(rows):
        row_cells: list[int] = []
        for _ in range(cols):
            row_cells.append(EMPTY)
        cells.append(row_cells)
    
    
    flood_times: list[list[float]] = []
    for _ in range(rows):
        row_flood: list[float] = []
        for _ in range(cols):
            row_flood.append(float("inf"))
        flood_times.append(row_flood)
        
    return GridMap(
        rows=rows,
        cols=cols,
        cells=cells,
        flood_times=flood_times,
        start=None,
        exit_pos=None,
    )
    