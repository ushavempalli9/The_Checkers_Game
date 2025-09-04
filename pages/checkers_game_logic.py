import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException


class CheckersGameLogic:
    """Handles the game logic and piece movement for the checkers game"""
    
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)
        
    def get_board_state(self):
        """Get the current state of the checkers board"""
        try:
            # Get all pieces on the board
            orange_pieces = self.driver.find_elements(By.CSS_SELECTOR, "img[src*='you1.gif']")
            blue_pieces = self.driver.find_elements(By.CSS_SELECTOR, "img[src*='me1.gif']")
            
            return {
                'orange': len(orange_pieces),
                'blue': len(blue_pieces),
                'orange_positions': [self._get_piece_position(piece) for piece in orange_pieces],
                'blue_positions': [self._get_piece_position(piece) for piece in blue_pieces]
            }
        except Exception as e:
            print(f"Error getting board state: {e}")
            return None
    
    def _get_piece_position(self, piece):
        """Get the position of a piece on the board"""
        try:
            # Get the parent element (cell) and extract position information
            cell = piece.find_element(By.XPATH, "./..")
            # You might need to adjust this based on the actual HTML structure
            return cell.get_attribute("id") or "unknown"
        except:
            return "unknown"
    
    def find_legal_moves(self, piece):
        """Find all legal moves for a given piece"""
        try:
            # Click on the piece to see available moves
            piece.click()
            time.sleep(0.5)
            
            # Look for highlighted squares (legal moves)
            legal_squares = self.driver.find_elements(By.CSS_SELECTOR, "img[src*='you2.gif']")
            
            # Also look for other indicators of legal moves
            # This might need adjustment based on the actual game implementation
            additional_moves = self.driver.find_elements(By.CSS_SELECTOR, "[class*='highlight'], [class*='legal']")
            
            return legal_squares + additional_moves
        except Exception as e:
            print(f"Error finding legal moves: {e}")
            return []
    
    def is_capture_move(self, piece, destination):
        """Determine if a move is a capture move"""
        try:
            # Get current board state
            initial_state = self.get_board_state()
            if not initial_state:
                return False
            
            # Make the move
            piece.click()
            time.sleep(0.2)
            destination.click()
            time.sleep(0.5)
            
            # Check if a piece was captured
            new_state = self.get_board_state()
            if not new_state:
                return False
            
            # If blue pieces decreased, it was a capture
            return new_state['blue'] < initial_state['blue']
            
        except Exception as e:
            print(f"Error checking capture move: {e}")
            return False
    
    def make_safe_move(self, piece, destination):
        """Make a move with error handling and validation"""
        try:
            # Store initial state
            initial_state = self.get_board_state()
            
            # Select the piece
            piece.click()
            time.sleep(0.3)
            
            # Click destination
            destination.click()
            time.sleep(0.5)
            
            # Verify the move was made
            new_state = self.get_board_state()
            if new_state and new_state != initial_state:
                return True, "Move successful"
            else:
                return False, "Move did not change board state"
                
        except Exception as e:
            return False, f"Error making move: {e}"
    
    def wait_for_game_update(self, timeout=5):
        """Wait for the game to update after a move"""
        start_time = time.time()
        initial_state = self.get_board_state()
        
        while time.time() - start_time < timeout:
            current_state = self.get_board_state()
            if current_state and current_state != initial_state:
                return True
            time.sleep(0.2)
        
        return False
    
    def get_game_message(self):
        """Get the current game message/status"""
        try:
            message_element = self.driver.find_element(By.ID, "message")
            return message_element.text.strip()
        except NoSuchElementException:
            return ""
    
    def is_game_over(self):
        """Check if the game is over"""
        message = self.get_game_message()
        return any(keyword in message.lower() for keyword in ['won', 'lost', 'game over', 'draw'])
    
    def can_continue_playing(self):
        """Check if the game can continue"""
        return not self.is_game_over()
    
    def reset_game_if_needed(self):
        """Reset the game if it's over or stuck"""
        if self.is_game_over():
            try:
                # Look for restart/new game button
                restart_button = self.driver.find_element(By.CSS_SELECTOR, "a[href*='checkers'], button[onclick*='reset'], input[value*='New Game']")
                restart_button.click()
                time.sleep(2)
                return True
            except NoSuchElementException:
                return False
        return True
