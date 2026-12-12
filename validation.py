from grid import GridMap, Position, EMPTY, OBSTACLE


def is_inside(grid: GridMap, position: Position) -> bool:
    row, col = position
    return 0 <= row < grid.rows and 0 <= col < grid.cols


def is_safe_cell(grid: GridMap, position: Position, arrival_time: int) -> bool:
    if not is_inside(grid, position):
        return False
    row, col = position
    if grid.cells[row][col] == OBSTACLE:
        return False
    if arrival_time < 0:
        return False
    return arrival_time < grid.flood_times[row][col]


def validate_grid(grid: GridMap) -> list[str]:
    errors: list[str] = []
    if not (isinstance(grid.rows, int) and isinstance(grid.cols, int)
            and grid.rows > 0 and grid.cols > 0):
        return ["Grid dimensions must be positive integers."]
    shape_ok = (len(grid.cells) == grid.rows
                and all(len(r) == grid.cols for r in grid.cells))
    flood_ok = (len(grid.flood_times) == grid.rows
                and all(len(r) == grid.cols for r in grid.flood_times))
    if not shape_ok:
        errors.append("cells matrix size does not match rows x cols.")
    if not flood_ok:
        errors.append("flood_times matrix size does not match rows x cols.")
    if shape_ok:
        for row in grid.cells:
            for v in row:
                if v not in (EMPTY, OBSTACLE):
                    errors.append(f"Invalid cell value: {v}.")
    if flood_ok:
        for row in grid.flood_times:
            for v in row:
                if (not isinstance(v, (int, float)) or isinstance(v, bool)
                        or v != v or v < 0):
                    errors.append(f"Invalid flood time: {v}.")
    start_ok = False
    for name, pos in (("Start", grid.start), ("Exit", grid.exit_pos)):
        if pos is None:
            errors.append(f"{name} position is not set.")
        elif not is_inside(grid, pos):
            errors.append(f"{name} position is outside the grid.")
        elif shape_ok and grid.cells[pos[0]][pos[1]] == OBSTACLE:
            errors.append(f"{name} position is on an obstacle.")
        elif name == "Start":
            start_ok = True
    if start_ok and flood_ok:
        r, c = grid.start
        ft = grid.flood_times[r][c]
        if isinstance(ft, (int, float)) and not (0 < ft):
            errors.append("Start cell is already flooded at t = 0.")
    return errors
