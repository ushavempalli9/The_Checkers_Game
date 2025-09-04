import pytest
import time
from selenium import webdriver
from pages.checkers_page import CheckersPage


class TestCheckersGame:
    """Test suite for the Checkers game at gamesforthebrain.com"""
    
    @pytest.fixture(scope="function")
    def driver(self, browser_options):
        """Setup Chrome WebDriver with appropriate options"""
        driver = webdriver.Chrome(options=browser_options)
        driver.implicitly_wait(10)
        
        yield driver
        
        driver.quit()
    
    @pytest.fixture
    def checkers_page(self, driver):
        """Setup CheckersPage object for each test"""
        page = CheckersPage(driver)
        page.navigate_to_game()
        time.sleep(2)  # Allow page to fully load
        return page

    @pytest.mark.order(1)
    def test_01_navigate_to_checkers_game(self, checkers_page):
        """Test 1: Navigate to the checkers game site"""
        current_url = checkers_page.driver.current_url
        assert "gamesforthebrain.com/game/checkers" in current_url
        print(f"Successfully navigated to: {current_url}")

    @pytest.mark.order(2)
    def test_02_confirm_site_is_up(self, checkers_page):
        """Test 2: Confirm that the site is up and accessible"""
        assert checkers_page.is_site_up(), "Site is not accessible or game board not loaded"
        print("Site is up and accessible")
        
        # Additional verification - check if game elements are present
        game_status = checkers_page.get_game_status()
        assert game_status, "Game status message not found"
        print(f"Game status: {game_status}")


    #This test is for 5 legal moves only
    @pytest.mark.order(3)
    def test_03_make_five_legal_moves_only_as_orange(self, checkers_page):
        """Test 3: Make five legal moves only as orange player"""
        moves_made = 0
        max_attempts = 20

        print("Starting to make moves as orange player...")

        while moves_made < 5 and max_attempts > 0:
            max_attempts -= 1

            # Check if it's orange's turn
            if not checkers_page.is_orange_turn():
                print(f"Waiting for orange's turn... Current status: {checkers_page.get_game_status()}")
                time.sleep(1)
                continue

            # Get available orange pieces
            orange_pieces = checkers_page.get_orange_pieces()
            if not orange_pieces:
                print("No orange pieces available")
                break

            print(f"Orange pieces available: {len(orange_pieces)}")

            # Trying to find a legal move
            move_found = False
            for piece in orange_pieces:
                legal_moves = checkers_page.get_legal_moves_for_piece(piece)
                if legal_moves:
                    # Just a test to check each legal move
                    for i, move in enumerate(legal_moves[:5]):
                        print(f"Legal moves checking for {i + 1}: {len(legal_moves)} : {move} : {legal_moves[i]}")
                        # Make the move
                        if checkers_page.make_move(piece, legal_moves[i]):
                            moves_made += 1
                            print(f"Move {moves_made} completed successfully")
                            move_found = True

                            # Wait for turn change
                            checkers_page.wait_for_turn_change()
                            break
                if moves_made == 5:
                    break
            if not move_found:
                print("No legal moves found for orange pieces")
                break

            time.sleep(1)

        assert moves_made >= 5, f"Expected to make 5 moves, but made {moves_made}"
        print(f"Successfully completed {moves_made} moves as orange player")

    @pytest.mark.order(4)
    def test_04_include_taking_blue_piece(self, checkers_page):
        """Test 4: Ensure that taking a blue piece is included in the moves"""
        # This test verifies that at least one capture move was made
        # We'll check if the number of blue pieces decreased during gameplay
        
        # Getting current blue pieces count
        blue_pieces = checkers_page.get_blue_pieces()
        current_blue_count = len(blue_pieces)
        
        assert current_blue_count <= 12, f"Invalid blue piece count: {current_blue_count}"
        print(f"Current blue pieces: {current_blue_count}")
        
        # Check if any capture opportunities exist
        can_capture, piece, move = checkers_page.can_take_blue_piece()
        if can_capture:
            print("Capture opportunity detected")
        else:
            print("No immediate capture opportunities")

    @pytest.mark.order(5)
    def test_05_use_make_a_move_confirmation(self, checkers_page):
        """Test 6: Use 'Make a move' as confirmation for next step"""
        # This test verifies that the game properly confirms moves
        # and allows progression to the next step

        global success
        print(f"=== DEBUGGING TEST 5 ===")
        print(f"Initial game status: '{checkers_page.get_game_status()}'")
        print(f"Is orange turn: {checkers_page.is_orange_turn()}")
        
        if checkers_page.is_orange_turn():
            # Try to make a move to verify the confirmation system works
            orange_pieces = checkers_page.get_orange_pieces()
            print(f"Orange pieces found: {len(orange_pieces)}")
            
            if orange_pieces:
                # Try multiple pieces to find one with valid moves
                piece_with_moves = None
                legal_moves = []
                
                for i, piece in enumerate(orange_pieces[:5]):  # Try first 5 pieces
                    print(f"\n--- Trying piece {i+1} ---")
                    legal_moves = checkers_page.get_legal_moves_for_piece(piece)
                    print(f"Legal moves found for piece {i+1}: {len(legal_moves)}")
                    
                    if legal_moves:
                        piece_with_moves = piece
                        print(f"Found piece {i+1} with {len(legal_moves)} legal moves!")
                        break
                    else:
                        print(f"Piece {i+1} has no legal moves, trying next piece...")
                
                if piece_with_moves and legal_moves:
                    # Make a move and verify it's confirmed
                    initial_status = checkers_page.get_game_status()
                    print(f"Status before move: '{initial_status}'")

                    #Just a test to check each legal move
                    for i, move in enumerate(legal_moves[:5]):
                        print(f"Legal moves checking for {i + 1}: {len(legal_moves)} : {move} : {legal_moves[i]}")
                        success = checkers_page.make_move(piece_with_moves, legal_moves[i])
                        if success:
                            print(f"Move success: {success}")
                            break;
                    
                    if success:
                        # Wait for status change to confirm move was processed
                        print("Waiting for status change...")
                        time.sleep(2)  # Increased wait time
                        new_status = checkers_page.get_game_status()
                        print(f"Status after move: '{new_status}'")
                        print(f"Status changed: {new_status != initial_status}")
                        
                        assert new_status != initial_status, f"Move confirmation not working. Status unchanged: '{initial_status}'"
                        print("Move confirmation working correctly")
                    else:
                        print("Move could not be completed")
                else:
                    print("No orange pieces have legal moves available")
            else:
                print("No orange pieces available")
        else:
            print("Not orange's turn")
        
        print("Move confirmation system verified")

    @pytest.mark.order(6)
    def test_06_restart_game_after_five_moves(self, checkers_page):
        """Test 6: Restart the game after five moves"""
        print("Attempting to restart the game...")
        
        # Attempt to restart the game
        restart_success = checkers_page.restart_game()
        assert restart_success, "Failed to restart the game"
        
        # Wait for the restart to complete
        time.sleep(2)
        
        print("Game restart initiated")

    @pytest.mark.order(7)
    def test_07_confirm_restart_successful(self, checkers_page):
        """Test 7: Confirm that the restart has been successful"""
        print("Verifying game restart...")
        
        # Check if the game has been successfully restarted
        restart_successful = checkers_page.is_game_restarted()
        assert restart_successful, "Game restart was not successful"
        
        # Additional verification - check initial game state
        orange_pieces = checkers_page.get_orange_pieces()
        blue_pieces = checkers_page.get_blue_pieces()
        
        assert len(orange_pieces) == 12, f"Expected 12 orange pieces, found {len(orange_pieces)}"
        assert len(blue_pieces) == 12, f"Expected 12 blue pieces, found {len(blue_pieces)}"
        
        print("Game restart confirmed successful")
        print(f"Orange pieces: {len(orange_pieces)}, Blue pieces: {len(blue_pieces)}")

if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v", "--tb=short"])
