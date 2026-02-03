# ========================================
# FILE: moves.py
# Move generation and representation
# ========================================
from board import ChessBoard

class Move:
    """
    Represents a chess move with all necessary information.
    """
    
    def __init__(self, start_row, start_col, end_row, end_col, board):
        self.start_row = start_row
        self.start_col = start_col
        self.end_row = end_row
        self.end_col = end_col
        
        # Store what piece is moving and what it's capturing
        self.piece_moved = board.get_piece_at(start_row, start_col)
        self.piece_captured = board.get_piece_at(end_row, end_col)
        
        # Special move flags
        self.is_castle = False
        self.is_en_passant = False
        self.is_promotion = False
        self.promotion_piece = None
    
    def __eq__(self, other):
        """Check if two moves are the same."""
        if not isinstance(other, Move):
            return False
        return (self.start_row == other.start_row and 
                self.start_col == other.start_col and
                self.end_row == other.end_row and 
                self.end_col == other.end_col)
    
    def __str__(self):
        """String representation for debugging"""
        return f"({self.start_row},{self.start_col})->({self.end_row},{self.end_col})"


class MoveGenerator:
    """
    Generates all legal moves for a position.
    This is where we implement the movement rules for each piece.
    """
    
    def __init__(self, board):
        self.board = board
    
    def get_all_possible_moves(self):
        """
        Generate all possible moves for the current position.
        Returns a list of Move objects.
        
        Algorithm: Loop through all squares, find friendly pieces,
        generate moves for each piece based on its type.
        """
        moves = []
        
        for row in range(8):
            for col in range(8):
                piece = self.board.get_piece_at(row, col)
                
                # Skip empty squares and enemy pieces
                if piece == 0:
                    continue
                if (self.board.white_to_move and piece < 0) or \
                   (not self.board.white_to_move and piece > 0):
                    continue
                
                # Generate moves based on piece type
                piece_type = abs(piece)
                
                if piece_type == ChessBoard.PAWN:
                    moves.extend(self.get_pawn_moves(row, col))
                elif piece_type == ChessBoard.KNIGHT:
                    moves.extend(self.get_knight_moves(row, col))
                elif piece_type == ChessBoard.BISHOP:
                    moves.extend(self.get_bishop_moves(row, col))
                elif piece_type == ChessBoard.ROOK:
                    moves.extend(self.get_rook_moves(row, col))
                elif piece_type == ChessBoard.QUEEN:
                    moves.extend(self.get_queen_moves(row, col))
                elif piece_type == ChessBoard.KING:
                    moves.extend(self.get_king_moves(row, col))
        
        return moves
    
    def get_pawn_moves(self, row, col):
        """
        Generate pawn moves.
        Pawns are complex: they move forward but capture diagonally.
        """
        moves = []
        piece = self.board.get_piece_at(row, col)
        is_white = piece > 0
        
        # Direction: white pawns move up (-1), black pawns move down (+1)
        direction = -1 if is_white else 1
        start_row = 6 if is_white else 1
        
        # One square forward
        new_row = row + direction
        if self.board.is_valid_position(new_row, col) and \
           self.board.is_empty(new_row, col):
            moves.append(Move(row, col, new_row, col, self.board))
            
            # Two squares forward from starting position
            if row == start_row:
                new_row_double = row + 2 * direction
                if self.board.is_empty(new_row_double, col):
                    moves.append(Move(row, col, new_row_double, col, self.board))
        
        # Diagonal captures
        for new_col in [col - 1, col + 1]:
            new_row = row + direction
            if self.board.is_valid_position(new_row, new_col) and \
               self.board.is_enemy_piece(new_row, new_col, is_white):
                moves.append(Move(row, col, new_row, new_col, self.board))
        
        return moves
    
    def get_knight_moves(self, row, col):
        """
        Generate knight moves.
        Knights move in an L-shape: 2 squares in one direction, 1 in the perpendicular.
        """
        moves = []
        # All 8 possible knight moves (L-shapes)
        knight_moves = [
            (-2, -1), (-2, 1), (-1, -2), (-1, 2),
            (1, -2), (1, 2), (2, -1), (2, 1)
        ]
        
        for row_offset, col_offset in knight_moves:
            new_row = row + row_offset
            new_col = col + col_offset
            
            if self.board.is_valid_position(new_row, new_col):
                # Can move to empty square or capture enemy
                if self.board.is_empty(new_row, new_col) or \
                   self.board.is_enemy_piece(new_row, new_col, self.board.white_to_move):
                    moves.append(Move(row, col, new_row, new_col, self.board))
        
        return moves
    
    def get_sliding_moves(self, row, col, directions):
        """
        Generate moves for sliding pieces (bishop, rook, queen).
        These pieces move in straight lines until they hit something.
        
        This is a key algorithm - we slide in a direction until we hit:
        1. Board edge (stop)
        2. Enemy piece (capture and stop)
        3. Friendly piece (stop before it)
        """
        moves = []
        
        for row_dir, col_dir in directions:
            # Start sliding in this direction
            new_row = row + row_dir
            new_col = col + col_dir
            
            while self.board.is_valid_position(new_row, new_col):
                if self.board.is_empty(new_row, new_col):
                    # Empty square - can move here and continue
                    moves.append(Move(row, col, new_row, new_col, self.board))
                elif self.board.is_enemy_piece(new_row, new_col, self.board.white_to_move):
                    # Enemy piece - can capture but can't go further
                    moves.append(Move(row, col, new_row, new_col, self.board))
                    break
                else:
                    # Friendly piece - can't move here
                    break
                
                # Continue sliding in this direction
                new_row += row_dir
                new_col += col_dir
        
        return moves
    
    def get_bishop_moves(self, row, col):
        """
        Generate bishop moves.
        Bishops move diagonally.
        """
        # Diagonal directions: up-left, up-right, down-left, down-right
        directions = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
        return self.get_sliding_moves(row, col, directions)
    
    def get_rook_moves(self, row, col):
        """
        Generate rook moves.
        Rooks move horizontally and vertically.
        """
        # Straight directions: up, down, left, right
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        return self.get_sliding_moves(row, col, directions)
    
    def get_queen_moves(self, row, col):
        """
        Generate queen moves.
        Queens combine rook and bishop movement (all 8 directions).
        """
        # All 8 directions
        directions = [
            (-1, 0), (1, 0), (0, -1), (0, 1),  # Rook-like
            (-1, -1), (-1, 1), (1, -1), (1, 1)  # Bishop-like
        ]
        return self.get_sliding_moves(row, col, directions)
    
    def get_king_moves(self, row, col):
        """
        Generate king moves.
        Kings move one square in any direction.
        """
        moves = []
        # All 8 adjacent squares
        directions = [
            (-1, -1), (-1, 0), (-1, 1),
            (0, -1),           (0, 1),
            (1, -1),  (1, 0),  (1, 1)
        ]
        
        for row_dir, col_dir in directions:
            new_row = row + row_dir
            new_col = col + col_dir
            
            if self.board.is_valid_position(new_row, new_col):
                # Can move to empty square or capture enemy
                if self.board.is_empty(new_row, new_col) or \
                   self.board.is_enemy_piece(new_row, new_col, self.board.white_to_move):
                    moves.append(Move(row, col, new_row, new_col, self.board))
        
        return moves
