
class Globals:

    running = True
    FRAMES_PER_SECOND = 30

    SCREEN_WIDTH = 600
    SCREEN_HEIGHT = 800

    SCORE = 0

    # - Set the starting number of lives - #
    LIVES = 3

    # - Set the Window display name - #
    window_name = 'Battle of Midway'

    # - Set the order of the rooms - #
    levels = ['Title', 'Menu', 'GameLevel']

    # - Set the starting level - #
    start_level = 0

    # - Set this number to the level you want to jump to when the game ends - #
    end_game_level = 1
    
    # - This variable keeps track of the room that will follow the current room - #
    # - Change this value to move through rooms in a non-sequential manner - #
    next_level = 0

    # - Change variable to True to exit the program - #
    exiting = False


# ############################################################# #
# ###### User Defined Global Variables below this line ######## #
# ############################################################# #
    expected_enemies = 0
    total_count = 0
    destroyed_count = 0
    BattleshipDocked = False
    LevelSelected = 1
    destroyed_planes = 0
    destroyed_helis = 0
    destroyed_bosses = 0
    return_to_menu_after_level = False

    # DATA RELATED VARS.
    DATA_FILE = "data.txt"

    vc = 0
    highscore = 0
    jet_fragments = 0
    ship_fragments = 0
    levels_unlocked = {1: True}
    Jet_Unlocked = False
    Ship_Unlocked = False