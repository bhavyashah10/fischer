# ========================================
# FILE: board.py
# Core board representation and game state
# ========================================

class ChessBoard:
    """
    Main chess board class that handles the game state.
    We use a 2D list (array) to represent the board.
    """
    
    # Piece representation using integers
    # Positive = White, Negative = Black, 0 = Empty
    EMPTY = 0
    PAWN = 1
    KNIGHT = 2
    BISHOP = 3
    ROOK = 4
    QUEEN = 5
    KING = 6
    
    # Unicode symbols for pretty printing
    PIECE_SYMBOLS = {
        6: '♔', 5: '♕', 4: '♖', 3: '♗', 2: '♘', 1: '♙',  # White pieces
        -6: '♚', -5: '♛', -4: '♜', -3: '♝', -2: '♞', -1: '♟',  # Black pieces
        0: '·'  # Empty square
    }
    
    def __init__(self):
        """
        Initialize the chess board with starting position.
        Board is 8x8, indexed as board[row][col].
        Row 0 = Black's back rank (8th rank in chess notation)
        Row 7 = White's back rank (1st rank in chess notation)
        """
        self.board = [[self.EMPTY for _ in range(8)] for _ in range(8)]
        self.white_to_move = True
        self.move_count = 0
        self.move_history = []  # Stack for move history
        
        # Castling rights - we track if king/rooks have moved
        self.white_king_moved = False
        self.black_king_moved = False
        self.white_rook_queenside_moved = False
        self.white_rook_kingside_moved = False
        self.black_rook_queenside_moved = False
        self.black_rook_kingside_moved = False
        
        # En passant target square (row, col) or None
        self.en_passant_possible = None
        
        # Set up the starting position
        self.setup_initial_position()
        
    def setup_initial_position(self):
        """
        Set up pieces in their starting positions.
        Using our integer representation system.
        """
        # Black pieces (negative values) on rows 0-1
        self.board[0] = [-self.ROOK, -self.KNIGHT, -self.BISHOP, -self.QUEEN,
                         -self.KING, -self.BISHOP, -self.KNIGHT, -self.ROOK]
        self.board[1] = [-self.PAWN] * 8
        
        # Empty squares in the middle (rows 2-5)
        for row in range(2, 6):
            self.board[row] = [self.EMPTY] * 8
        
        # White pieces (positive values) on rows 6-7
        self.board[6] = [self.PAWN] * 8
        self.board[7] = [self.ROOK, self.KNIGHT, self.BISHOP, self.QUEEN,
                         self.KING, self.BISHOP, self.KNIGHT, self.ROOK]
    
    def display(self):
        """
        Display the board in a human-readable format.
        """
        print("\n  a b c d e f g h")
        print(" ┌─────────────────┐")
        
        for row in range(8):
            rank = 8 - row
            print(f"{rank}│", end=" ")
            
            for col in range(8):
                piece = self.board[row][col]
                symbol = self.PIECE_SYMBOLS.get(piece, '?')
                print(symbol, end=" ")
            
            print(f"│{rank}")
        
        print(" └─────────────────┘")
        print("  a b c d e f g h\n")
        print(f"Turn: {'White' if self.white_to_move else 'Black'}")
        print(f"Move: {self.move_count}")
    
    def get_piece_at(self, row, col):
        """Get the piece at a specific position."""
        if self.is_valid_position(row, col):
            return self.board[row][col]
        return 0
    
    def set_piece_at(self, row, col, piece):
        """Place a piece at a specific position."""
        if self.is_valid_position(row, col):
            self.board[row][col] = piece
    
    def is_valid_position(self, row, col):
        """Check if a position is within the board boundaries."""
        return 0 <= row < 8 and 0 <= col < 8
    
    def is_white_piece(self, piece):
        """Check if a piece belongs to white (positive value)"""
        return piece > 0
    
    def is_black_piece(self, piece):
        """Check if a piece belongs to black (negative value)"""
        return piece < 0
    
    def is_empty(self, row, col):
        """Check if a square is empty"""
        return self.get_piece_at(row, col) == self.EMPTY
    
    def is_enemy_piece(self, row, col, is_white_turn):
        """Check if there's an enemy piece at the position."""
        piece = self.get_piece_at(row, col)
        if piece == 0:
            return False
        return (is_white_turn and piece < 0) or (not is_white_turn and piece > 0)
    
    def is_friendly_piece(self, row, col, is_white_turn):
        """Check if there's a friendly piece at the position."""
        piece = self.get_piece_at(row, col)
        if piece == 0:
            return False
        return (is_white_turn and piece > 0) or (not is_white_turn and piece < 0)
    
    def make_move(self, move):
        """
        Execute a move on the board.
        This is where we'll handle special moves too.
        """
        # Move the piece
        self.board[move.end_row][move.end_col] = move.piece_moved
        self.board[move.start_row][move.start_col] = self.EMPTY
        
        # Add to move history (stack push operation)
        self.move_history.append(move)
        
        # Switch turns
        self.white_to_move = not self.white_to_move
        self.move_count += 1
    
    def undo_move(self):
        """
        Undo the last move (stack pop operation).
        Essential for the search algorithm.
        """
        if not self.move_history:
            return None
        
        move = self.move_history.pop()
        
        # Restore the board
        self.board[move.start_row][move.start_col] = move.piece_moved
        self.board[move.end_row][move.end_col] = move.piece_captured
        
        # Switch turns back
        self.white_to_move = not self.white_to_move
        self.move_count -= 1
        
        return move

