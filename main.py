# ========================================
# FILE: main.py
# Main program to test our chess engine
# ========================================
from board import ChessBoard
from moves import Move, MoveGenerator
def test_move_generation():
    """Test the move generation system"""
    board = ChessBoard()
    move_gen = MoveGenerator(board)
    
    # Display starting position
    print("Starting Position:")
    board.display()
    
    # Generate all possible moves
    moves = move_gen.get_all_possible_moves()
    print(f"\nNumber of legal moves in starting position: {len(moves)}")
    print("(Should be 20: 16 pawn moves + 4 knight moves)")
    
    # Test making a move
    print("\nLet's play e2-e4 (King's pawn opening):")
    e2e4 = Move(6, 4, 4, 4, board)  # e2 to e4
    board.make_move(e2e4)
    board.display()
    
    # Generate moves for black
    moves = move_gen.get_all_possible_moves()
    print(f"\nNumber of legal moves for Black: {len(moves)}")
    
    # Test undo
    print("\nUndo the move:")
    board.undo_move()
    board.display()
    
    return board, move_gen
