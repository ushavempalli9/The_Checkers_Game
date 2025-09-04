## Checkers Game Test Suite

This project contains UI Test Automation Framework for the checkers game at [gamesforthebrain.com](https://www.gamesforthebrain.com/game/checkers/) using Python and Selenium.

## Test Requirements

The test suite covers the following requirements:

1. **Navigate to the checkers game site**
2. **Confirm that the site is up**
3. **Make five legal moves as orange player:**
   - Include taking a blue piece
   - Use "Make a move" as confirmation for next steps
   - Restart the game after five moves
   - Confirm that the restart was successful

## Project Structure

```
checkers_play/
├── README.md                 # This file
├── requirements.txt          # Python dependencies
├── conftest.py              # Pytest configuration and fixtures
├── pytest.ini              # Pytest settings
├── checkers_page.py         # Page Object Model for the checkers game
├── checkers_game_logic.py   # Game logic and piece movement handling
└── test_checkers_game.py    # Main test suite
```

## Prerequisites

- Python 3.7 or higher
- Chrome browser installed
- ChromeDriver (will be automatically managed by Selenium 4.x)

## Installation

1. **Clone or download the project files**

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify Chrome browser is installed**

## Running the Tests

### Run All Tests
```bash
pytest -v
```

### Run Individual Tests
```bash
# Run a specific test
pytest test_checkers_game.py::TestCheckersGame::test_01_navigate_to_checkers_game -v


# Run with visible browser (default)
set HEADLESS=false  # Windows
export HEADLESS=false  # Linux/Mac
pytest -v

# Run tests and View Test Report
pytest --html=reports/report.html
start reports/report.html # To view report



## Test Descriptions

### Test 1: Navigation
- Navigates to the checkers game URL
- Validates the correct page is loaded

### Test 2: Site Accessibility
- Confirms the site is up and accessible
- Validates the game board loads properly

### Test 3: Five Legal Moves
- Makes five legal moves as the orange player
- Handles turn-based gameplay
- Includes error handling and validation

### Test 4: Capture Moves
- Ensures that taking blue pieces is included
- Validates capture move detection

### Test 5: Move Confirmation
- Tests the "Make a move" confirmation system
- Verifies proper game progression

### Test 6: Game Restart
- Restarts the game after completing moves
- Handles restart button interaction

### Test 7: Restart Verification
- Confirms the game restart was successful
- Verifies the board returns to initial state

