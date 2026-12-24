# Orchestrator (game flow)
import pygame

import Game.settings as settings # Config file of the game (e.g resolution, fps, etc)
import Game.menu as menu # Menu logic
import Game.menu_settings as menu_settings # settings menu logic
import Game.Level_1.level_1 as level_1 # Level 1 logic
import Game.Level_2.level_2 as level_2 # Level 2 logic
import Game.Level_3.level_3 as level_3 # Level 3 logic
import Game.pause_menu as pause_menu
import Game.game_over as game_over
import Game.audio as audio
import Game.story_frames as story_frames
import Game.menu_controls as menu_controls # controls/rules menu settings
import Game.save_data as save_data # JSON save file (settings + progress)

pygame.init()
audio.init_audio()
audio.load_game_sfx()
save_data.load() # Load saved settings/progress before creating the window (resolution may change)

screen = pygame.display.set_mode(settings.CURRENT_SCREEN_SIZE)

# Functions to force resolution scale, to avoid bugs of resolution
menu.rebuild_layout()
menu.load_menu_assets()
menu_settings.rebuild_layout()
pause_menu.load_assets()
game_over.rebuild_layout()
story_frames.load_assets()

pygame.display.set_caption("Game name")
clock = pygame.time.Clock()

level_1.load_assets()
level_2.load_assets()
level_3.load_assets()

# Level cameras are created with the default size, re-scale them in case the save file changed the resolution
if settings.CURRENT_RESOLUTION != "HD":
    pause_menu.rebuild_layout()
    level_1.rebuild_layout()
    level_2.rebuild_layout()
    level_3.rebuild_layout()

running = True # boolean for the general game loop
state = "menu" # this will vary depending on the state of the game [menu, menu_settings, level, etc]
current_level = level_1
story_next_level = None
intro_story_seen = False


def set_state(new_state):
    global state

    state = new_state

    if new_state in ("menu", "menu_settings", "game_over"):
        audio.ensure_music("main-menu-sound.mp3") # 'main menu music' sfx call

    elif new_state == "level":
        audio.ensure_music("in-game.mp3") # 'in game music' sfx call

    elif new_state == "story_frame":
        audio.stop_music()

# Function to start level depending on the 'current last' level
# It initializes with level 1
def start_level(level_module):
    global current_level

    current_level = level_module
    current_level.start_level()
    set_state("level")


def start_story_frame(scene_name, level_module):
    global story_next_level

    story_next_level = level_module
    story_frames.start_scene(scene_name, "start_story_level")
    set_state("story_frame")

# Helper function to handle the 'final sequence' event to show the last storyboard
def start_final_story_frame():
    global story_next_level

    story_next_level = None
    story_frames.start_scene("scene_final", "menu")
    set_state("story_frame")


def start_level_with_intro(level_module):
    global intro_story_seen

    if level_module is level_1 and not intro_story_seen:
        intro_story_seen = True
        start_story_frame("scene_01", level_module)
    else:
        start_level(level_module)


set_state(state)

# Global loop of the Game
while running:
    dt = clock.tick(settings.FPS) / 1000.0
    keys = pygame.key.get_pressed() # listen to keys to be pressed
    events = pygame.event.get()
    for event in events:
        if event.type == pygame.QUIT:
            running = False

        # Handle options of the main menu
        if state == "menu":
            if event.type == pygame.MOUSEBUTTONDOWN:
                action = menu.menu_options_handler(event.pos)

                # Case when the 'new game' button is pressed | start from level 1
                if action == "new_game":
                    intro_story_seen = False
                    settings.LEVELS_COMPLETED.clear() # Clear all the completed levels to start a new game
                    save_data.save()
                    start_level_with_intro(level_1)
                
                # Case when the 'continue / start' button is pressed | start the game from the last level that was completed
                elif action == "continue":
                    if not settings.LEVELS_COMPLETED:
                        next_level = 1
                    else:
                        next_level = max(settings.LEVELS_COMPLETED) + 1 # get the last completed level + 1 = current level to be played

                    # Evalueate level execution based on next_level value
                    if next_level == 1:
                        start_level_with_intro(level_1)
                    elif next_level == 2:
                        start_level(level_2)
                    elif next_level == 3:
                        start_level(level_3)
                    else:
                        start_level(level_1)

                elif action == "settings":
                    set_state("menu_settings") # change state to menu_settings to display the settings menu

                elif action == "controls":
                    set_state("menu_controls") # change state to menu_settings to display the settings menu

                elif action == "exit":
                    running = False # Exit the while loop and terminate the game

        # Case where the button 'settings' is pressed -> jump to settings pannel to let the user modify values
        elif state == "menu_settings":
            action = menu_settings.handle_event(event)
            # Case of 'back' button inside settings menu
            if action == "back":
                save_data.save() # Persist volume/mute changes when leaving the settings menu
                set_state("menu")
            
            # Case of 'switch resolution' in settings menu
            elif action == "switch_resolution":
                save_data.save()
                screen = pygame.display.set_mode(settings.CURRENT_SCREEN_SIZE)

                # In the change of resolution, it can get wierd because the assets have fixed resolutions and sizes
                # If the 'switch resolution' settings is gonna be applied, we need to recreate the assets in the new size (HD and FHD for each used asset)
                menu.rebuild_layout()
                menu.load_menu_assets()
                menu_settings.rebuild_layout()
                pause_menu.rebuild_layout()
                game_over.rebuild_layout()
                level_1.rebuild_layout()
                level_2.rebuild_layout()
                level_3.rebuild_layout()
                story_frames.rebuild_layout()
        
        elif state == "menu_controls":
            action = menu_controls.handle_event(event)
            # Case of 'back' button inside settings menu
            if action == "back":
                set_state("menu")
        
        # Case where 'game_over' flag is returned
        # This triggers the game over screen to the user
        # TODO:  game over screen style needs to be improved Game/game_over.py
        elif state == "game_over":
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                action = game_over.overlay_action(event.pos)
                if action == "retry":
                    start_level(current_level)
                elif action == "menu":
                    set_state("menu")

        elif state == "story_frame":
            story_frames.handle_event(event)
            

    level_action = None
    if state == "level":
        level_action = current_level.update_level(dt, keys, events)
        if level_action == "menu":
            set_state("menu")
        elif level_action == "game_over":
            set_state("game_over")

        # Action to jump to the next level
        elif level_action == "level_complete":

            # The following, checks for the current level, and 'jumps' to its next
            # Also, verifies the list LEVELS_COMPLETED to save the progress for next time (Stat, vs New Game)
            if current_level is level_1:
                if 1 not in settings.LEVELS_COMPLETED:
                    settings.LEVELS_COMPLETED.append(1)
                save_data.save()
                start_story_frame("scene_02", level_2)
            elif current_level is level_2:
                if 2 not in settings.LEVELS_COMPLETED:
                    settings.LEVELS_COMPLETED.append(2)
                save_data.save()
                start_level(level_3)
            elif current_level is level_3:
                if 3 not in settings.LEVELS_COMPLETED:
                    settings.LEVELS_COMPLETED.append(3)
                save_data.save()
                start_final_story_frame()

    elif state == "story_frame":
        action = story_frames.update(dt)
        if action == "start_story_level" and story_next_level is not None:
            start_level(story_next_level)
            story_next_level = None
            events = []
        elif action == "menu":
            set_state("menu")
            events = []

    # draw current state depending on the event flag
    if state == "menu":
        menu.draw_main_screen(screen)
    elif state == "menu_settings":
        # screen.fill((10, 15, 30)) # placeholder for now | here should be the draw of the settings menu
        menu_settings.draw(screen)
    elif state == "level":
        current_level.draw_level(screen)
    elif state == "game_over":
        game_over.draw_overlay(screen)
    elif state == "story_frame":
        story_frames.draw(screen)
    elif state == "menu_controls":
        menu_controls.draw(screen)

    pygame.display.update()

save_data.save() # Save one last time when closing the game
audio.stop_all_sfx()
audio.stop_music()
pygame.quit()
