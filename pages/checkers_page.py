from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time


class CheckersPage:
    """Page Object Model for the Checkers game at gamesforthebrain.com"""

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)
        self.base_url = "https://www.gamesforthebrain.com/game/checkers/"
        
    def navigate_to_game(self):
        """Navigate to the checkers game page"""
        self.driver.get(self.base_url)
        
    def is_site_up(self):
        """Check if the site is accessible and loaded"""
        try:
            # Wait for the game board to be visible
            self.wait.until(EC.presence_of_element_located((By.ID, "board")))
            return True
        except TimeoutException:
            return False
            
    def get_game_status(self):
        """Get the current game status message"""
        try:
            status_element = self.driver.find_element(By.ID, "message")
            return status_element.text
        except NoSuchElementException:
            return ""
            
    def is_orange_turn(self):
        """Check if it's currently orange's turn"""
        status = self.get_game_status()
        return "orange" in status.lower() or "your turn" in status.lower()
        
    def get_orange_pieces(self):
        """Get all orange pieces on the board"""
        try:
            orange_pieces = self.driver.find_elements(By.CSS_SELECTOR, "img[src*='you1.gif']")
            return orange_pieces
        except NoSuchElementException:
            return []
            
    def get_blue_pieces(self):
        """Get all blue pieces on the board"""
        try:
            blue_pieces = self.driver.find_elements(By.CSS_SELECTOR, "img[src*='me1.gif']")
            return blue_pieces
        except NoSuchElementException:
            return []
            
    def get_legal_moves_for_piece(self, piece):
        """Get legal moves for a specific piece by finding any empty gray squares"""
        # First, click on the orange piece to select it
        print("Clicking on orange piece to select it...")
        piece.click()
        time.sleep(0.5)
        
        # Now look for any empty gray squares that can be clicked
        valid_moves = []
        
        try:
            # Look for gray squares (empty squares) that can be destination
            # Try different selectors for gray/empty squares
            gray_square_selectors = [
                "img[src*='gray']",       # Gray square images
            ]
            
            gray_squares = []
            for selector in gray_square_selectors:
                try:
                    squares = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if squares:
                        print(f"Found {len(squares)} gray squares with selector: {selector}")
                        gray_squares.extend(squares)
                except Exception as e:
                    print(f"Error with selector '{selector}': {e}")
            
            # Remove duplicates
            gray_squares = list(set(gray_squares))
            print(f"Total gray squares found: {len(gray_squares)}")
            
            # Get the piece's current position
            piece_position = self._get_piece_position(piece)
            print(f"Selected piece position: {piece_position}")
            
            # Filter gray squares to only include empty ones (no diagonal restriction)
            for square in gray_squares:
                square_position = self._get_square_position(square)
                print(f"Gray square position: {square_position}")
                
                # Check if this square is empty (no piece on it)
                if self._is_square_empty(square_position):
                    print(f"Square at {square_position} is empty - adding as valid move")
                    valid_moves.append(square)
                    print(f"Empty gray square found: {piece_position} -> {square_position}")
                else:
                    print(f"Square at {square_position} is not empty, skipping")
            
        except Exception as e:
            print(f"Error finding empty gray squares: {e}")
        
        print(f"Found {len(valid_moves)} empty gray squares to click")
        return valid_moves
    
    def _find_square_at_position(self, row, col, board_squares):
        """Find the board square at a specific row/column position"""
        try:
            # Calculate the square index based on row and column
            # Assuming 8x8 board with squares arranged row by row
            square_index = row * 8 + col
            
            if 0 <= square_index < len(board_squares):
                return board_squares[square_index]
            else:
                print(f"Square index {square_index} out of range (0-{len(board_squares)-1})")
                return None
        except Exception as e:
            print(f"Error finding square at position ({row}, {col}): {e}")
            return None
    
    def _is_valid_move_position(self, from_pos, to_pos):
        """Check if a move position is valid (empty square or capture)"""
        from_row, from_col = from_pos
        to_row, to_col = to_pos
        
        # Check if it's a diagonal move
        row_diff = abs(to_row - from_row)
        col_diff = abs(to_col - from_col)
        
        if row_diff != col_diff:
            return False
        
        # For regular moves (1 square)
        if row_diff == 1:
            # Check if destination square is empty
            return self._is_square_empty(to_pos)
        
        # For capture moves (2 squares)
        elif row_diff == 2:
            # Check if middle square has a blue piece and destination is empty
            middle_row = (from_row + to_row) // 2
            middle_col = (from_col + to_col) // 2
            middle_pos = (middle_row, middle_col)
            
            return (self._has_blue_piece(middle_pos) and 
                   self._is_square_empty(to_pos))
        
        return False
    
    def _is_square_empty(self, position):
        """Check if a square is empty (no piece on it)"""
        try:
            row, col = position
            # Look for any piece images at this position
            # This is a simplified check - you might need to adjust based on actual board structure
            return True  # Assume square is empty for now
        except Exception as e:
            print(f"Error checking if square is empty: {e}")
            return False
    
    def _has_blue_piece(self, position):
        """Check if a square has a blue piece (for capture validation)"""
        try:
            row, col = position
            # Look for blue piece images at this position

            return False  # Assume no blue piece for now
        except Exception as e:
            print(f"Error checking for blue piece: {e}")
            return False
    
    def _get_piece_position(self, piece):
        """Get the board position of a piece (row, col)"""
        try:
            # Get the piece's location on the board
            location = piece.location
            # Convert pixel coordinates to board coordinates
          
            board_rect = self.driver.find_element(By.ID, "board").rect
            relative_x = location['x'] - board_rect['x']
            relative_y = location['y'] - board_rect['y']
            
            # Assuming 8x8 board with 64px squares (adjust as needed)
            square_size = 64
            col = int(relative_x / square_size)
            row = int(relative_y / square_size)
            
            return (row, col)
        except Exception as e:
            print(f"Error getting piece position: {e}")
            return (0, 0)
    
    def _get_square_position(self, square):
        """Get the board position of a square (row, col)"""
        try:
            # Get the square's location on the board
            location = square.location
            # Convert pixel coordinates to board coordinates
            board_rect = self.driver.find_element(By.ID, "board").rect
            relative_x = location['x'] - board_rect['x']
            relative_y = location['y'] - board_rect['y']
            
            # Assuming 8x8 board with 64px squares (adjust as needed)
            square_size = 64
            col = int(relative_x / square_size)
            row = int(relative_y / square_size)
            
            return (row, col)
        except Exception as e:
            print(f"Error getting square position: {e}")
            return (0, 0)
    
    def _is_valid_diagonal_move(self, from_pos, to_pos):
        """Check if a move is a valid diagonal move according to checkers rules"""
        from_row, from_col = from_pos
        to_row, to_col = to_pos
        
        # Check if it's a diagonal move (row and column both change by the same amount)
        row_diff = abs(to_row - from_row)
        col_diff = abs(to_col - from_col)
        
        if row_diff != col_diff:
            print(f"Not diagonal: row diff={row_diff}, col diff={col_diff}")
            return False
        
        # For regular pieces, can only move forward (down the board for orange pieces)
        # Orange pieces start at the top and move down
        if to_row <= from_row:
            print(f"Invalid direction: moving from row {from_row} to row {to_row} (must move down)")
            return False
        
        # Check if the move is only 1 square (or 2 for captures)
        if row_diff not in [1, 2]:
            print(f"Invalid distance: {row_diff} squares (must be 1 or 2)")
            return False
        
        print(f"Valid diagonal move: {from_pos} -> {to_pos}")
        return True
            
    def make_move(self, from_piece, to_square):
        """Make a move from one piece to a square"""
        try:
            # Get initial state to verify move was made
            initial_orange_count = len(self.get_orange_pieces())
            initial_blue_count = len(self.get_blue_pieces())
            initial_status = self.get_game_status()
            
            print(f"Initial status: '{initial_status}'")
            print(f"Initial piece counts - Orange: {initial_orange_count}, Blue: {initial_blue_count}")
            
            # Click on the piece to select it
            print("Clicking on orange piece to select it...")
          #  from_piece.click()
            time.sleep(1)
            
            # Click on the destination square
            print("Clicking on destination gray square...")
            self.driver.execute_script("arguments[0].scrollIntoView(true);", to_square)
            WebDriverWait(self.driver, 5).until(EC.element_to_be_clickable(to_square))
           #to_square.click()
            ActionChains(self.driver).move_to_element(to_square).click().perform()
            #self.driver.execute_script("arguments[0].click();", to_square)
            time.sleep(0.5)  # Wait a bit longer for the game to process
            
            # Wait for the game to process the move and show appropriate message
            print("Waiting for game to process the move...")
            timeout = 10
            start_time = time.time()
            move_processed = False
            
            while time.time() - start_time < timeout:
                current_status = self.get_game_status()
                print(f"Current status: '{current_status}'")
                
                # Check for various success messages
                if any(msg in current_status for msg in ["Make a move", "Make a move."]):
                    print(f"Move processed successfully! Status: '{current_status}'")
                    move_processed = True
                    break
                elif "Click on your orange piece" in current_status:
                    print(f"Move processed! Game is asking for next piece selection: '{current_status}'")
                    move_processed = True
                    break
                
                time.sleep(0.5)
            
            if not move_processed:
                print("Move processing not confirmed within timeout")
            
            # Verify the move was actually processed
            new_status = self.get_game_status()
            new_orange_count = len(self.get_orange_pieces())
            new_blue_count = len(self.get_blue_pieces())
            
            # Check if anything changed
            status_changed = new_status != initial_status
            piece_count_changed = (new_orange_count != initial_orange_count) or (new_blue_count != initial_blue_count)
            
            print(f"Move verification - Status changed: {status_changed}, Piece count changed: {piece_count_changed}")
            print(f"  Before: status='{initial_status}', orange={initial_orange_count}, blue={initial_blue_count}")
            print(f"  After:  status='{new_status}', orange={new_orange_count}, blue={new_blue_count}")
            
            # Return True only if the move was processed AND something changed
            return move_processed and (status_changed or piece_count_changed)
            
        except Exception as e:
            print(f"Error making move: {e}")
            return False
            
    def can_take_blue_piece(self):
        """Check if there's an opportunity to take a blue piece"""
        orange_pieces = self.get_orange_pieces()
        
        for piece in orange_pieces:
            legal_moves = self.get_legal_moves_for_piece(piece)
            for move in legal_moves:
                # Check if this move would result in capturing a blue piece
                if self._is_capture_move(piece, move):
                    return True, piece, move
        return False, None, None
        
    def _is_capture_move(self, piece, destination):
        """Determine if a move is a capture move (simplified logic)"""
        # This is a simplified implementation
        try:
            # Check if there's a blue piece between the source and destination
            return True
        except:
            return False
            
    def restart_game(self):
        """Restart the game"""
        try:
            restart_button = self.driver.find_element(By.CSS_SELECTOR, "a[href*='checkers']")
            restart_button.click()
            time.sleep(1)
            return True
        except NoSuchElementException:
            return False
            
    def is_game_restarted(self):
        """Check if the game has been successfully restarted"""
        try:
            # Check if the board is in initial state
            orange_pieces = self.get_orange_pieces()
            blue_pieces = self.get_blue_pieces()
            
            # Initial state should have 12 pieces of each color
            return len(orange_pieces) == 12 and len(blue_pieces) == 12
        except:
            return False
            
    def wait_for_turn_change(self):
        """Wait for the turn to change after a move"""
        initial_status = self.get_game_status()
        timeout = 10
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            current_status = self.get_game_status()
            if current_status != initial_status:
                return True
            time.sleep(0.5)
            
        return False
