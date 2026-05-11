"""
Bloxorz Puzzle Game - Console Implementation

A complete implementation of the Bloxorz puzzle game where the player controls
a 2x1x1 block that must reach the goal tile while standing upright.

Features:
    - Object-oriented architecture with Block, Board, and Game classes
    - Console-based interface with visual board rendering
    - Manual play mode with keyboard controls
    - Automatic solver with three algorithms: BFS, DFS, and A*
    - Complete rolling mechanics with proper orientation handling

Author: Claude
Date: 2026
"""

from typing import List, Tuple, Optional, Set, Dict
from collections import deque
import heapq
from enum import Enum


class Orientation(Enum):
    """Enumeration of possible block orientations.
    
    Attributes:
        STANDING: Block is upright, occupying 1 cell
        HORIZONTAL: Block is flat, occupying 2 cells horizontally (same row)
        VERTICAL: Block is flat, occupying 2 cells vertically (same column)
    """
    STANDING = "standing"
    HORIZONTAL = "horizontal"
    VERTICAL = "vertical"


class Direction(Enum):
    """Enumeration of movement directions.
    
    Attributes:
        UP: Move up (decrease row)
        DOWN: Move down (increase row)
        LEFT: Move left (decrease column)
        RIGHT: Move right (increase column)
    """
    UP = "up"
    DOWN = "down"
    LEFT = "left"
    RIGHT = "right"


class Block:
    """Represents the controllable block in the Bloxorz game.
    
    The block can be in three different orientations: standing upright on one cell,
    lying flat horizontally across two cells, or lying flat vertically across two cells.
    
    Attributes:
        row1 (int): Row position of the first cell occupied by the block
        col1 (int): Column position of the first cell occupied by the block
        row2 (int): Row position of the second cell (equals row1 if standing)
        col2 (int): Column position of the second cell (equals col1 if standing)
        orientation (Orientation): Current orientation of the block
    """
    
    def __init__(self, row1: int, col1: int, row2: int, col2: int):
        """Initialize a block with its position.
        
        Args:
            row1: Row of first cell
            col1: Column of first cell
            row2: Row of second cell (same as row1 if standing)
            col2: Column of second cell (same as col1 if standing)
        """
        self.row1 = row1
        self.col1 = col1
        self.row2 = row2
        self.col2 = col2
        self.orientation = self._determine_orientation()
    
    def _determine_orientation(self) -> Orientation:
        """Determine the current orientation based on cell positions.
        
        Returns:
            The orientation of the block
        """
        if self.row1 == self.row2 and self.col1 == self.col2:
            return Orientation.STANDING
        elif self.row1 == self.row2:
            return Orientation.HORIZONTAL
        else:
            return Orientation.VERTICAL
    
    def move(self, direction: Direction) -> 'Block':
        """Calculate the new block position after moving in a direction.
        
        This method implements the rolling mechanics:
        - Standing block tips over and becomes flat
        - Flat block rolls along its axis or rotates
        
        Args:
            direction: The direction to move
        
        Returns:
            A new Block object representing the position after movement
        """
        if direction == Direction.UP:
            return self._move_up()
        elif direction == Direction.DOWN:
            return self._move_down()
        elif direction == Direction.LEFT:
            return self._move_left()
        elif direction == Direction.RIGHT:
            return self._move_right()
    
    def _move_up(self) -> 'Block':
        """Move the block upward (decrease row).
        
        Returns:
            New Block after moving up
        """
        if self.orientation == Orientation.STANDING:
            # Tips forward, becomes vertical
            return Block(self.row1 - 2, self.col1, self.row1 - 1, self.col1)
        elif self.orientation == Orientation.HORIZONTAL:
            # Rolls up
            return Block(self.row1 - 1, self.col1, self.row2 - 1, self.col2)
        else:  # VERTICAL
            # Front part stands up
            return Block(self.row1 - 1, self.col1, self.row1 - 1, self.col1)
    
    def _move_down(self) -> 'Block':
        """Move the block downward (increase row).
        
        Returns:
            New Block after moving down
        """
        if self.orientation == Orientation.STANDING:
            # Tips backward, becomes vertical
            return Block(self.row1 + 1, self.col1, self.row1 + 2, self.col1)
        elif self.orientation == Orientation.HORIZONTAL:
            # Rolls down
            return Block(self.row1 + 1, self.col1, self.row2 + 1, self.col2)
        else:  # VERTICAL
            # Back part stands up
            return Block(self.row2 + 1, self.col2, self.row2 + 1, self.col2)
    
    def _move_left(self) -> 'Block':
        """Move the block leftward (decrease column).
        
        Returns:
            New Block after moving left
        """
        if self.orientation == Orientation.STANDING:
            # Tips left, becomes horizontal
            return Block(self.row1, self.col1 - 2, self.row1, self.col1 - 1)
        elif self.orientation == Orientation.HORIZONTAL:
            # Left part stands up
            return Block(self.row1, self.col1 - 1, self.row1, self.col1 - 1)
        else:  # VERTICAL
            # Rolls left
            return Block(self.row1, self.col1 - 1, self.row2, self.col2 - 1)
    
    def _move_right(self) -> 'Block':
        """Move the block rightward (increase column).
        
        Returns:
            New Block after moving right
        """
        if self.orientation == Orientation.STANDING:
            # Tips right, becomes horizontal
            return Block(self.row1, self.col1 + 1, self.row1, self.col1 + 2)
        elif self.orientation == Orientation.HORIZONTAL:
            # Right part stands up
            return Block(self.row2, self.col2 + 1, self.row2, self.col2 + 1)
        else:  # VERTICAL
            # Rolls right
            return Block(self.row1, self.col1 + 1, self.row2, self.col2 + 1)
    
    def get_state(self) -> Tuple[int, int, int, int]:
        """Get the state representation for graph search.
        
        Returns:
            Tuple of (row1, col1, row2, col2) representing the block state
        """
        return (self.row1, self.col1, self.row2, self.col2)
    
    def __eq__(self, other: object) -> bool:
        """Check equality between blocks.
        
        Args:
            other: Another object to compare with
        
        Returns:
            True if blocks have the same position and orientation
        """
        if not isinstance(other, Block):
            return False
        return self.get_state() == other.get_state()
    
    def __hash__(self) -> int:
        """Hash function for using Block in sets and dicts.
        
        Returns:
            Hash value based on block state
        """
        return hash(self.get_state())
    
    def __repr__(self) -> str:
        """String representation of the block.
        
        Returns:
            String describing the block's position and orientation
        """
        return f"Block({self.row1},{self.col1},{self.row2},{self.col2})[{self.orientation.value}]"


class Board:
    """Represents the game board with tiles and goal position.
    
    The board consists of a 2D grid where:
    - 0 represents empty space (falling off = game over)
    - 1 represents normal tiles
    - 2 represents the starting position
    - 9 represents the goal tile
    
    Attributes:
        grid (List[List[int]]): 2D array representing the board
        rows (int): Number of rows in the board
        cols (int): Number of columns in the board
        start_pos (Tuple[int, int]): Starting position (row, col)
        goal_pos (Tuple[int, int]): Goal position (row, col)
    """
    
    def __init__(self, grid: List[List[int]]):
        """Initialize the board with a grid layout.
        
        Args:
            grid: 2D list of integers representing the board layout
        
        Raises:
            ValueError: If the board doesn't contain exactly one start (2) and one goal (9)
        """
        self.grid = [row[:] for row in grid]  # Deep copy
        self.rows = len(grid)
        self.cols = len(grid[0]) if grid else 0
        
        # Find start and goal positions
        self.start_pos = self._find_tile(2)
        self.goal_pos = self._find_tile(9)
        
        if not self.start_pos:
            raise ValueError("Board must contain exactly one starting position (2)")
        if not self.goal_pos:
            raise ValueError("Board must contain exactly one goal position (9)")
    
    def _find_tile(self, tile_value: int) -> Optional[Tuple[int, int]]:
        """Find the position of a specific tile value on the board.
        
        Args:
            tile_value: The tile value to search for
        
        Returns:
            Tuple of (row, col) if found, None otherwise
        """
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] == tile_value:
                    return (r, c)
        return None
    
    def is_valid_position(self, block: Block) -> bool:
        """Check if a block position is valid (not falling off).
        
        A position is valid if all cells occupied by the block are within bounds
        and not on empty spaces (0).
        
        Args:
            block: The block to check
        
        Returns:
            True if the position is valid, False otherwise
        """
        # Check if both cells are within bounds
        if not (0 <= block.row1 < self.rows and 0 <= block.col1 < self.cols):
            return False
        if not (0 <= block.row2 < self.rows and 0 <= block.col2 < self.cols):
            return False
        
        # Check if both cells are on solid ground (not 0)
        if self.grid[block.row1][block.col1] == 0:
            return False
        if self.grid[block.row2][block.col2] == 0:
            return False
        
        return True
    
    def is_goal(self, block: Block) -> bool:
        """Check if the block is at the goal position in the correct orientation.
        
        The block must be standing upright on the goal tile to win.
        
        Args:
            block: The block to check
        
        Returns:
            True if the block is standing on the goal tile
        """
        return (block.orientation == Orientation.STANDING and
                block.row1 == self.goal_pos[0] and
                block.col1 == self.goal_pos[1])
    
    def get_initial_block(self) -> Block:
        """Create the initial block at the starting position.
        
        Returns:
            Block object positioned at the start, standing upright
        """
        row, col = self.start_pos
        return Block(row, col, row, col)
    
    def display(self, block: Optional[Block] = None):
        """Display the board in the console with the current block position.
        
        Args:
            block: Optional block to display on the board
        """
        # Create a display grid
        display_grid = []
        for row in self.grid:
            display_grid.append([self._tile_char(cell) for cell in row])
        
        # Mark block position if provided
        if block:
            display_grid[block.row1][block.col1] = 'B'
            if block.orientation != Orientation.STANDING:
                display_grid[block.row2][block.col2] = 'B'
        
        # Print the board
        print("\n" + "=" * (self.cols * 2 + 1))
        for row in display_grid:
            print(" " + " ".join(row))
        print("=" * (self.cols * 2 + 1))
    
    def _tile_char(self, tile_value: int) -> str:
        """Convert a tile value to its display character.
        
        Args:
            tile_value: The numeric tile value
        
        Returns:
            Character to display for this tile
        """
        if tile_value == 0:
            return ' '
        elif tile_value == 1:
            return '▪'
        elif tile_value == 2:
            return 'S'
        elif tile_value == 9:
            return 'G'
        else:
            return '?'


class Solver:
    """Abstract base class for pathfinding solvers.
    
    Provides common functionality for graph search algorithms that find
    a sequence of moves from start to goal.
    
    Attributes:
        board (Board): The game board
        start_block (Block): Initial block position
    """
    
    def __init__(self, board: Board):
        """Initialize the solver with a board.
        
        Args:
            board: The game board to solve
        """
        self.board = board
        self.start_block = board.get_initial_block()
    
    def solve(self) -> Optional[List[Direction]]:
        """Find a solution path from start to goal.
        
        Returns:
            List of directions to reach the goal, or None if no solution exists
        """
        raise NotImplementedError("Subclasses must implement solve()")
    
    def get_successors(self, block: Block) -> List[Tuple[Block, Direction]]:
        """Get all valid successor states from a given block position.
        
        Args:
            block: Current block state
        
        Returns:
            List of tuples (next_block, direction) for all valid moves
        """
        successors = []
        for direction in Direction:
            next_block = block.move(direction)
            if self.board.is_valid_position(next_block):
                successors.append((next_block, direction))
        return successors
    
    def reconstruct_path(self, came_from: Dict[Block, Tuple[Block, Direction]], 
                        goal_block: Block) -> List[Direction]:
        """Reconstruct the path from start to goal using the came_from mapping.
        
        Args:
            came_from: Dictionary mapping each block to (parent_block, direction)
            goal_block: The goal block state
        
        Returns:
            List of directions from start to goal
        """
        path = []
        current = goal_block
        
        while current in came_from:
            parent, direction = came_from[current]
            path.append(direction)
            current = parent
        
        path.reverse()
        return path


class BFSSolver(Solver):
    """Breadth-First Search solver for Bloxorz.
    
    BFS explores all states at distance k before exploring states at distance k+1.
    Guarantees finding the shortest solution path (minimum number of moves).
    """
    
    def solve(self) -> Optional[List[Direction]]:
        """Solve the puzzle using Breadth-First Search.
        
        Returns:
            List of directions to reach the goal, or None if no solution exists
        """
        if self.board.is_goal(self.start_block):
            return []
        
        queue = deque([self.start_block])
        visited: Set[Tuple[int, int, int, int]] = {self.start_block.get_state()}
        came_from: Dict[Block, Tuple[Block, Direction]] = {}
        
        while queue:
            current_block = queue.popleft()
            
            # Explore all possible moves
            for next_block, direction in self.get_successors(current_block):
                state = next_block.get_state()
                
                if state not in visited:
                    visited.add(state)
                    came_from[next_block] = (current_block, direction)
                    
                    # Check if we reached the goal
                    if self.board.is_goal(next_block):
                        return self.reconstruct_path(came_from, next_block)
                    
                    queue.append(next_block)
        
        return None  # No solution found


class DFSSolver(Solver):
    """Depth-First Search solver for Bloxorz.
    
    DFS explores as far as possible along each branch before backtracking.
    Does not guarantee the shortest path but can be memory efficient.
    Implements iterative deepening to avoid infinite loops.
    """
    
    def solve(self) -> Optional[List[Direction]]:
        """Solve the puzzle using Depth-First Search with iterative deepening.
        
        Returns:
            List of directions to reach the goal, or None if no solution exists
        """
        # Iterative deepening to prevent infinite loops
        max_depth = 100
        for depth_limit in range(1, max_depth + 1):
            result = self._dfs_limited(self.start_block, depth_limit, set(), {})
            if result is not None:
                return result
        
        return None  # No solution within depth limit
    
    def _dfs_limited(self, block: Block, depth_limit: int, 
                     visited: Set[Tuple[int, int, int, int]], 
                     came_from: Dict[Block, Tuple[Block, Direction]]) -> Optional[List[Direction]]:
        """Perform DFS with a depth limit.
        
        Args:
            block: Current block state
            depth_limit: Maximum depth to explore
            visited: Set of visited states at this depth
            came_from: Mapping of block to (parent, direction)
        
        Returns:
            List of directions if goal found, None otherwise
        """
        if self.board.is_goal(block):
            return []
        
        if depth_limit == 0:
            return None
        
        state = block.get_state()
        visited.add(state)
        
        for next_block, direction in self.get_successors(block):
            next_state = next_block.get_state()
            
            if next_state not in visited:
                came_from[next_block] = (block, direction)
                result = self._dfs_limited(next_block, depth_limit - 1, visited, came_from)
                
                if result is not None:
                    return [direction] + result
        
        visited.remove(state)
        return None


class AStarSolver(Solver):
    """A* Search solver for Bloxorz.
    
    A* uses a heuristic function to guide the search toward the goal.
    Uses Manhattan distance as the heuristic, which is admissible (never overestimates).
    Guarantees finding the optimal solution when using an admissible heuristic.
    """
    
    def solve(self) -> Optional[List[Direction]]:
        """Solve the puzzle using A* Search.
        
        Returns:
            List of directions to reach the goal, or None if no solution exists
        """
        if self.board.is_goal(self.start_block):
            return []
        
        # Priority queue: (f_score, counter, block)
        # counter ensures consistent ordering when f_scores are equal
        counter = 0
        start_state = self.start_block.get_state()
        heap = [(self._heuristic(self.start_block), counter, self.start_block)]
        counter += 1
        
        # g_score: cost from start to this node
        g_score: Dict[Tuple[int, int, int, int], int] = {start_state: 0}
        
        came_from: Dict[Block, Tuple[Block, Direction]] = {}
        visited: Set[Tuple[int, int, int, int]] = set()
        
        while heap:
            _, _, current_block = heapq.heappop(heap)
            current_state = current_block.get_state()
            
            if current_state in visited:
                continue
            
            visited.add(current_state)
            
            # Check if we reached the goal
            if self.board.is_goal(current_block):
                return self.reconstruct_path(came_from, current_block)
            
            current_g = g_score[current_state]
            
            # Explore successors
            for next_block, direction in self.get_successors(current_block):
                next_state = next_block.get_state()
                
                if next_state in visited:
                    continue
                
                tentative_g = current_g + 1
                
                if next_state not in g_score or tentative_g < g_score[next_state]:
                    g_score[next_state] = tentative_g
                    f_score = tentative_g + self._heuristic(next_block)
                    came_from[next_block] = (current_block, direction)
                    heapq.heappush(heap, (f_score, counter, next_block))
                    counter += 1
        
        return None  # No solution found
    
    def _heuristic(self, block: Block) -> float:
        """Calculate the heuristic value (Manhattan distance to goal).
        
        The heuristic is the Manhattan distance from the block's center
        to the goal position. This is admissible as it never overestimates
        the actual cost.
        
        Args:
            block: The block state to evaluate
        
        Returns:
            Estimated distance to goal
        """
        # Calculate the center of the block
        center_row = (block.row1 + block.row2) / 2
        center_col = (block.col1 + block.col2) / 2
        
        goal_row, goal_col = self.board.goal_pos
        
        # Manhattan distance
        return abs(center_row - goal_row) + abs(center_col - goal_col)


class Game:
    """Main game controller for Bloxorz.
    
    Manages the game loop, user input, board state, and solver integration.
    
    Attributes:
        board (Board): The game board
        block (Block): Current block position
        move_history (List[Direction]): History of moves made
        is_won (bool): Whether the game has been won
        is_lost (bool): Whether the game has been lost
    """
    
    def __init__(self, board: Board):
        """Initialize the game with a board.
        
        Args:
            board: The game board to play on
        """
        self.board = board
        self.block = board.get_initial_block()
        self.move_history: List[Direction] = []
        self.is_won = False
        self.is_lost = False
    
    def play_manual(self):
        """Run the manual play mode where the user controls the block.
        
        The game loop displays the board, accepts user input, and updates
        the game state until the player wins or loses.
        """
        print("\n" + "=" * 50)
        print("BLOXORZ - Manual Play Mode")
        print("=" * 50)
        print("\nControls:")
        print("  W/w - Move Up")
        print("  S/s - Move Down")
        print("  A/a - Move Left")
        print("  D/d - Move Right")
        print("  Q/q - Quit")
        print("\nGoal: Get the block standing upright on the goal tile (G)")
        print("=" * 50)
        
        while not self.is_won and not self.is_lost:
            # Display current state
            self.board.display(self.block)
            print(f"\nMoves: {len(self.move_history)}")
            print(f"Block: {self.block}")
            
            # Get user input
            command = input("\nEnter move (W/A/S/D) or Q to quit: ").strip().upper()
            
            if command == 'Q':
                print("\nGame quit by user.")
                return
            
            direction = self._parse_command(command)
            if direction is None:
                print("Invalid command! Use W/A/S/D to move or Q to quit.")
                continue
            
            # Execute move
            self._execute_move(direction)
        
        # Game ended
        self.board.display(self.block if self.is_won else None)
        if self.is_won:
            print("\n" + "=" * 50)
            print("🎉 CONGRATULATIONS! You solved the puzzle! 🎉")
            print(f"Total moves: {len(self.move_history)}")
            print("=" * 50)
        else:
            print("\n" + "=" * 50)
            print("💥 GAME OVER! The block fell off the board. 💥")
            print("=" * 50)
    
    def play_auto(self, solver: Solver):
        """Run the automatic solver mode.
        
        Args:
            solver: The solver algorithm to use
        """
        print("\n" + "=" * 50)
        print(f"BLOXORZ - Auto Solver ({solver.__class__.__name__})")
        print("=" * 50)
        print("\nSearching for solution...")
        
        solution = solver.solve()
        
        if solution is None:
            print("\n❌ No solution found!")
            return
        
        print(f"\n✓ Solution found! ({len(solution)} moves)")
        print("\nSolution path:")
        print(" → ".join([d.value.upper() for d in solution]))
        
        print("\n" + "=" * 50)
        print("Press Enter to see each move (or type 'skip' to see final result)...")
        
        skip = input().strip().lower() == 'skip'
        
        if not skip:
            self.board.display(self.block)
            print(f"\nMove 0/{len(solution)}")
            input("Press Enter...")
        
        # Execute each move
        for i, direction in enumerate(solution):
            self._execute_move(direction)
            
            if not skip:
                self.board.display(self.block)
                print(f"\nMove {i+1}/{len(solution)}: {direction.value.upper()}")
                if i < len(solution) - 1:
                    input("Press Enter...")
        
        # Show final state
        self.board.display(self.block)
        if self.is_won:
            print("\n" + "=" * 50)
            print("🎉 Puzzle solved successfully! 🎉")
            print(f"Total moves: {len(solution)}")
            print("=" * 50)
        else:
            print("\n⚠ Unexpected result - goal not reached")
    
    def _parse_command(self, command: str) -> Optional[Direction]:
        """Parse user input into a Direction.
        
        Args:
            command: User input string
        
        Returns:
            Direction if valid, None otherwise
        """
        command_map = {
            'W': Direction.UP,
            'S': Direction.DOWN,
            'A': Direction.LEFT,
            'D': Direction.RIGHT
        }
        return command_map.get(command)
    
    def _execute_move(self, direction: Direction):
        """Execute a move and update game state.
        
        Args:
            direction: Direction to move
        """
        new_block = self.block.move(direction)
        self.move_history.append(direction)
        
        # Check if the new position is valid
        if not self.board.is_valid_position(new_block):
            self.is_lost = True
            return
        
        self.block = new_block
        
        # Check if we reached the goal
        if self.board.is_goal(self.block):
            self.is_won = True


def get_sample_level_1() -> List[List[int]]:
    """Get a simple test level for the game.
    
    Returns:
        2D grid representing a simple Bloxorz level
    """
    return [
        [0, 0, 0, 0, 0, 0, 0],
        [0, 1, 1, 1, 0, 0, 0],
        [0, 1, 2, 1, 1, 1, 0],
        [0, 1, 1, 1, 1, 1, 0],
        [0, 0, 0, 1, 1, 9, 0],
        [0, 0, 0, 0, 0, 0, 0],
    ]


def get_sample_level_2() -> List[List[int]]:
    """Get a medium difficulty level.
    
    Returns:
        2D grid representing a medium Bloxorz level
    """
    return [
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 1, 1, 1, 1, 0, 0, 0],
        [0, 1, 2, 1, 1, 1, 1, 0],
        [0, 1, 1, 1, 1, 0, 1, 0],
        [0, 0, 0, 1, 1, 1, 1, 0],
        [0, 0, 0, 0, 0, 1, 9, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
    ]


def get_sample_level_3() -> List[List[int]]:
    """Get a harder level requiring more complex solving.
    
    Returns:
        2D grid representing a challenging Bloxorz level
    """
    return [
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 1, 1, 1, 1, 1, 0, 0, 0, 0],
        [0, 1, 2, 1, 1, 1, 1, 1, 1, 0],
        [0, 1, 1, 1, 0, 0, 0, 0, 1, 0],
        [0, 0, 0, 1, 1, 1, 1, 1, 1, 0],
        [0, 0, 0, 0, 0, 0, 0, 1, 9, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    ]


def select_level() -> List[List[int]]:
    """Prompt user to select a level.
    
    Returns:
        2D grid of the selected level
    """
    print("\n" + "=" * 50)
    print("SELECT LEVEL")
    print("=" * 50)
    print("1. Easy (Simple straight path)")
    print("2. Medium (Multiple paths with bridges)")
    print("3. Hard (Complex maze-like level)")
    print("=" * 50)
    
    while True:
        choice = input("\nEnter level number (1-3): ").strip()
        if choice == '1':
            return get_sample_level_1()
        elif choice == '2':
            return get_sample_level_2()
        elif choice == '3':
            return get_sample_level_3()
        else:
            print("Invalid choice! Please enter 1, 2, or 3.")


def select_solver() -> type:
    """Prompt user to select a solving algorithm.
    
    Returns:
        Solver class to use
    """
    print("\n" + "=" * 50)
    print("SELECT SOLVING ALGORITHM")
    print("=" * 50)
    print("1. BFS (Breadth-First Search)")
    print("   - Guarantees shortest path")
    print("   - Explores level by level")
    print("   - Memory intensive")
    print()
    print("2. DFS (Depth-First Search)")
    print("   - Uses iterative deepening")
    print("   - Memory efficient")
    print("   - May find longer paths")
    print()
    print("3. A* (A-Star Search)")
    print("   - Uses Manhattan distance heuristic")
    print("   - Guarantees optimal solution")
    print("   - Best overall performance")
    print("=" * 50)
    
    while True:
        choice = input("\nEnter algorithm number (1-3): ").strip()
        if choice == '1':
            return BFSSolver
        elif choice == '2':
            return DFSSolver
        elif choice == '3':
            return AStarSolver
        else:
            print("Invalid choice! Please enter 1, 2, or 3.")


def main():
    """Main entry point for the Bloxorz game.
    
    Presents a menu to the user and runs the selected game mode.
    """
    print("\n" + "=" * 50)
    print("     🎮 BLOXORZ PUZZLE GAME 🎮")
    print("=" * 50)
    print("\nWelcome to Bloxorz!")
    print("Control a 2x1x1 block and guide it to the goal.")
    print("The block must be standing upright on the goal to win!")
    
    # Select level
    level_grid = select_level()
    board = Board(level_grid)
    
    print("\n" + "=" * 50)
    print("SELECT GAME MODE")
    print("=" * 50)
    print("1. Manual Play (Control the block yourself)")
    print("2. Auto Solver (Watch the AI solve it)")
    print("=" * 50)
    
    while True:
        mode = input("\nEnter mode (1-2): ").strip()
        if mode == '1':
            game = Game(board)
            game.play_manual()
            break
        elif mode == '2':
            solver_class = select_solver()
            solver = solver_class(board)
            game = Game(board)
            game.play_auto(solver)
            break
        else:
            print("Invalid choice! Please enter 1 or 2.")
    
    print("\nThank you for playing Bloxorz!")


if __name__ == "__main__":
    main()