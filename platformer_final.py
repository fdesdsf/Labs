"""
COMPLETE 2D PLATFORMER GAME
Final Lab Submission
Professional, polished version with improved UI, visuals, and sounds.
"""

import arcade
import random
import os

# ========== GAME CONSTANTS ==========
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
SCREEN_TITLE = "Platform Adventure"

# Game states
MENU = 0
PLAYING = 1
GAME_OVER = 2
LEVEL_COMPLETE = 3
GAME_WIN = 4
LEVEL_SELECT = 5
INSTRUCTIONS = 6
PAUSED = 7

# Player
PLAYER_SCALE = 0.5
PLAYER_SPEED = 5
PLAYER_JUMP = 15
GRAVITY = 1

# Level
LEVEL_1_COINS = 10
LEVEL_2_COINS = 15
STARTING_HEALTH = 100

# Sprites
TILE_SCALE = 0.5
COIN_SCALE = 0.3
ENEMY_SCALE = 0.5
ENEMY_SPEED = 2

# Colors
UI_BACKGROUND = (0, 0, 0, 180)  # Semi-transparent black
UI_HIGHLIGHT = (100, 200, 255, 200)  # Light blue
UI_GREEN = (0, 150, 0, 200)
UI_ORANGE = (200, 100, 0, 200)
UI_RED = (150, 0, 0, 200)
UI_PURPLE = (100, 0, 150, 200)
UI_GOLD = (255, 215, 0, 200)

# Sound paths
SOUND_DIR = r"C:\Users\lenovo\Desktop\Y4 Assignment\SEM 1\Computer Game Programming\Labs"
WIN_SOUND = os.path.join(SOUND_DIR, "win.wav")
LOSE_SOUND = os.path.join(SOUND_DIR, "lose.wav")


class GameView(arcade.Window):
    def __init__(self):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
        
        # Game state
        self.state = MENU
        self.level = 1
        self.score = 0
        self.health = STARTING_HEALTH
        self.coins_collected = 0
        self.total_coins = LEVEL_1_COINS
        
        # Sprite lists
        self.player_list = arcade.SpriteList()
        self.wall_list = arcade.SpriteList()
        self.coin_list = arcade.SpriteList()
        self.enemy_list = arcade.SpriteList()
        self.decoration_list = arcade.SpriteList()
        
        # Player
        self.player = None
        self.physics_engine = None
        
        # Animation
        self.facing_right = True
        self.idle_texture = None
        self.walk_textures = []
        self.jump_texture = None
        self.current_texture = 0
        self.animation_timer = 0
        
        # Viewport for scrolling
        self.view_left = 0
        self.view_bottom = 0
        
        # Background color
        arcade.set_background_color(arcade.color.CORNFLOWER_BLUE)
        
        # Sound effects
        self.coin_sound = None
        self.jump_sound = None
        self.enemy_hit_sound = None
        self.win_sound = None
        self.lose_sound = None
        self.menu_music = None
        self.game_music = None
        self.level_complete_sound = None
        
        # Menu animation
        self.menu_particles = []
        self.menu_timer = 0
        
        self.setup_menu()
        self.load_sounds()
        
        # Pause state
        self.was_playing = False
        
    def load_sounds(self):
        """Load all sound effects and music"""
        try:
            # Coin sound
            self.coin_sound = arcade.load_sound(":resources:sounds/coin1.wav")
            # Jump sound
            self.jump_sound = arcade.load_sound(":resources:sounds/jump1.wav")
            # Enemy hit sound
            self.enemy_hit_sound = arcade.load_sound(":resources:sounds/hit2.wav")
            # Level complete sound
            self.level_complete_sound = arcade.load_sound(":resources:sounds/upgrade1.wav")
            
            # Try to load custom win/lose sounds
            if os.path.exists(WIN_SOUND):
                self.win_sound = arcade.load_sound(WIN_SOUND)
            else:
                self.win_sound = arcade.load_sound(":resources:sounds/win2.wav")
                
            if os.path.exists(LOSE_SOUND):
                self.lose_sound = arcade.load_sound(LOSE_SOUND)
            else:
                self.lose_sound = arcade.load_sound(":resources:sounds/gameover3.wav")
                
        except Exception as e:
            print(f"Could not load some sounds: {e}")
            # Use fallback sounds
            self.coin_sound = arcade.load_sound(":resources:sounds/coin1.wav")
            self.jump_sound = arcade.load_sound(":resources:sounds/jump1.wav")
            self.enemy_hit_sound = arcade.load_sound(":resources:sounds/hit2.wav")
            self.win_sound = arcade.load_sound(":resources:sounds/win2.wav")
            self.lose_sound = arcade.load_sound(":resources:sounds/gameover3.wav")
            self.level_complete_sound = arcade.load_sound(":resources:sounds/upgrade1.wav")
    
    # ========== SETUP METHODS ==========
    def setup_menu(self):
        """Setup main menu"""
        self.state = MENU
        self.level = 1
        self.score = 0
        self.health = STARTING_HEALTH
        self.coins_collected = 0
        self.total_coins = LEVEL_1_COINS
        
        # Clear everything
        self.player_list = arcade.SpriteList()
        self.wall_list = arcade.SpriteList()
        self.coin_list = arcade.SpriteList()
        self.enemy_list = arcade.SpriteList()
        self.decoration_list = arcade.SpriteList()
        
        # Reset viewport for menu
        self.view_left = 0
        self.view_bottom = 0
        
        # Create menu particles
        self.menu_particles = []
        for _ in range(50):
            particle = {
                'x': random.randint(0, SCREEN_WIDTH),
                'y': random.randint(0, SCREEN_HEIGHT),
                'dx': random.uniform(-1, 1),
                'dy': random.uniform(-1, 1),
                'size': random.randint(2, 6),
                'color': random.choice([
                    arcade.color.GOLD,
                    arcade.color.SKY_BLUE,
                    arcade.color.LIGHT_GREEN,
                    arcade.color.LIGHT_PINK,
                    arcade.color.LAVENDER
                ]),
                'alpha': random.randint(100, 200)
            }
            self.menu_particles.append(particle)
    
    def setup_game(self, level):
        """Setup game for specific level"""
        self.state = PLAYING
        self.level = level
        self.coins_collected = 0
        self.health = STARTING_HEALTH
        
        if level == 1:
            self.total_coins = LEVEL_1_COINS
        else:
            self.total_coins = LEVEL_2_COINS
        
        # Clear sprite lists
        self.player_list = arcade.SpriteList()
        self.wall_list = arcade.SpriteList(use_spatial_hash=True)
        self.coin_list = arcade.SpriteList()
        self.enemy_list = arcade.SpriteList()
        self.decoration_list = arcade.SpriteList()
        
        # Load player textures
        self.load_player_textures()
        
        # Create player
        self.player = arcade.Sprite(scale=PLAYER_SCALE)
        self.player.center_x = 100
        self.player.center_y = 200
        self.player.texture = self.idle_texture
        self.player_list.append(self.player)
        
        # Create level
        self.create_level(level)
        
        # Physics engine
        self.physics_engine = arcade.PhysicsEnginePlatformer(
            self.player,
            gravity_constant=GRAVITY,
            walls=self.wall_list
        )
        
        # Reset viewport
        self.view_left = 0
        self.view_bottom = 0
    
    def load_player_textures(self):
        """Load player animation textures"""
        # Idle
        self.idle_texture = arcade.load_texture(
            ":resources:images/animated_characters/female_adventurer/femaleAdventurer_idle.png"
        )
        
        # Walk (just use 2 frames for simplicity)
        for i in [0, 3, 6]:
            texture = arcade.load_texture(
                f":resources:images/animated_characters/female_adventurer/femaleAdventurer_walk{i}.png"
            )
            self.walk_textures.append(texture)
        
        # Jump
        self.jump_texture = arcade.load_texture(
            ":resources:images/animated_characters/female_adventurer/femaleAdventurer_jump.png"
        )
    
    def create_level(self, level):
        """Create the level layout"""
        # Ground
        for x in range(0, 2000, 64):
            wall = arcade.Sprite(":resources:images/tiles/grassMid.png", scale=TILE_SCALE)
            wall.center_x = x
            wall.center_y = 32
            self.wall_list.append(wall)
        
        if level == 1:
            # Level 1: Simple platforms - MOVED THE LAST PLATFORM CLOSER
            platforms = [
                (256, 96, 3),
                (512, 160, 2),
                (768, 96, 3),
                (1024, 224, 4),
                (1408, 160, 3),
                (1000, 288, 2)  # End platform - MOVED MUCH CLOSER (was 1664)
            ]
            
            for x, y, length in platforms:
                for i in range(length):
                    platform = arcade.Sprite(":resources:images/tiles/boxCrate.png", scale=TILE_SCALE)
                    platform.center_x = x + (i * 64)
                    platform.center_y = y
                    self.wall_list.append(platform)
            
            # Coins for level 1 - placed ABOVE platforms
            coin_positions = [
                # Ground coins
                (150, 96), (300, 96), (450, 96), (600, 96), (750, 96),
                # Platform 1 coins
                (256, 160), (320, 160), (384, 160),
                # Platform 2 coins
                (512, 224), (576, 224),
                # Platform 3 coins
                (768, 160), (832, 160), (896, 160),
                # Platform 4 coins
                (1024, 288), (1088, 288), (1152, 288), (1216, 288),
                # Platform 5 coins
                (1408, 224), (1472, 224), (1536, 224),
                # End platform coin
                (1000, 352)  # Adjusted position
            ]
            
            # Add coins
            for x, y in coin_positions[:self.total_coins]:
                coin = arcade.Sprite(":resources:images/items/coinGold.png", scale=COIN_SCALE)
                coin.center_x = x
                coin.center_y = y + 40
                self.coin_list.append(coin)
            
            # End flag - LARGE and VISIBLE - MOVED CLOSER
            flag = arcade.Sprite(":resources:images/items/flagRed2.png", scale=TILE_SCALE * 1.5)
            flag.center_x = 1000 + 32  # Center on the platform (was 1664 + 32)
            flag.center_y = 288 + 100  # Higher so it's visible
            flag.is_flag = True
            self.wall_list.append(flag)
            
            # Add arrows pointing to flag - MOVED CLOSER
            arrow_positions = [
                (900, 150), (950, 250), (850, 200)
            ]
            for x, y in arrow_positions:
                arrow = arcade.Sprite(":resources:images/tiles/signRight.png", scale=TILE_SCALE * 0.6)
                arrow.center_x = x
                arrow.center_y = y
                self.wall_list.append(arrow)
            
            # Add decorative trees
            for x in [200, 500, 800, 1100, 1400]:
                tree = arcade.Sprite(":resources:images/tiles/tree.png", scale=TILE_SCALE * 0.8)
                tree.center_x = x
                tree.center_y = 100
                self.decoration_list.append(tree)
        
        else:
            # Level 2: More challenging with enemies
            platforms = [
                (256, 128, 2),
                (448, 224, 2),
                (640, 160, 2),
                (832, 288, 3),
                (1088, 192, 2),
                (1280, 320, 3),
                (1536, 224, 2),
                (1728, 352, 2)  # End platform
            ]
            
            for x, y, length in platforms:
                for i in range(length):
                    platform = arcade.Sprite(":resources:images/tiles/boxCrate_double.png", scale=TILE_SCALE)
                    platform.center_x = x + (i * 64)
                    platform.center_y = y
                    self.wall_list.append(platform)
            
            # Coins for level 2
            coin_positions = []
            
            # Ground coins
            for x in range(150, 1800, 150):
                coin_positions.append((x, 96))
            
            # Platform coins
            for i, (x, y, length) in enumerate(platforms):
                platform_coin_x = x + (length * 64) // 2
                coin_positions.append((platform_coin_x, y + 50))
            
            # Extra coins
            extra_coins = [
                (400, 200), (600, 250), (900, 350),
                (1100, 250), (1300, 380), (1500, 280)
            ]
            coin_positions.extend(extra_coins)
            
            for x, y in coin_positions[:self.total_coins]:
                coin = arcade.Sprite(":resources:images/items/coinGold.png", scale=COIN_SCALE)
                coin.center_x = x
                coin.center_y = y
                self.coin_list.append(coin)
            
            # Enemies for level 2
            enemy_positions = [
                (400, 96, ENEMY_SPEED),
                (800, 96, -ENEMY_SPEED),
                (1200, 96, ENEMY_SPEED),
                (1600, 96, -ENEMY_SPEED)
            ]
            
            for x, y, speed in enemy_positions:
                enemy = arcade.Sprite(":resources:images/enemies/slimeBlock.png", scale=ENEMY_SCALE)
                enemy.center_x = x
                enemy.center_y = y + 32
                enemy.change_x = speed
                self.enemy_list.append(enemy)
            
            # Warning signs
            for x in [350, 750, 1150, 1550]:
                sign = arcade.Sprite(":resources:images/tiles/signExit.png", scale=TILE_SCALE * 0.7)
                sign.center_x = x
                sign.center_y = 150
                self.wall_list.append(sign)
            
            # End flag - VERY LARGE
            flag = arcade.Sprite(":resources:images/items/flagRed2.png", scale=TILE_SCALE * 2)
            flag.center_x = 1728 + 64
            flag.center_y = 352 + 120
            flag.is_flag = True
            self.wall_list.append(flag)
            
            # Multiple arrows
            for i in range(5):
                arrow = arcade.Sprite(":resources:images/tiles/signRight.png", scale=TILE_SCALE * 0.7)
                arrow.center_x = 1600 + i * 60
                arrow.center_y = 200 + (i % 2) * 30
                self.wall_list.append(arrow)
            
            # Add torches for decoration
            for x in [300, 700, 1100, 1500]:
                torch = arcade.Sprite(":resources:images/items/torch.png", scale=TILE_SCALE * 0.6)
                torch.center_x = x
                torch.center_y = 120
                self.decoration_list.append(torch)
    
    # ========== UPDATE LOGIC ==========
    def update_animation(self, delta_time):
        """Update player animation"""
        self.animation_timer += delta_time
        
        # Jumping/falling
        if abs(self.player.change_y) > 0.1:
            self.player.texture = self.jump_texture
        # Walking
        elif abs(self.player.change_x) > 0.1:
            if self.animation_timer > 0.1:
                self.animation_timer = 0
                self.current_texture = (self.current_texture + 1) % len(self.walk_textures)
                self.player.texture = self.walk_textures[self.current_texture]
            
            # Update facing direction
            if self.player.change_x > 0:
                self.facing_right = True
            elif self.player.change_x < 0:
                self.facing_right = False
        # Idle
        else:
            self.player.texture = self.idle_texture
        
        # Flip texture if facing left
        if not self.facing_right:
            self.player.texture = self.player.texture.flip_left_right()
    
    def update_menu_particles(self, delta_time):
        """Update menu particle animation"""
        self.menu_timer += delta_time
        
        for particle in self.menu_particles:
            particle['x'] += particle['dx']
            particle['y'] += particle['dy']
            particle['dy'] -= 0.1  # Gravity effect
            
            # Bounce off walls
            if particle['x'] < 0 or particle['x'] > SCREEN_WIDTH:
                particle['dx'] *= -1
            if particle['y'] < 0:
                particle['y'] = SCREEN_HEIGHT
                particle['dy'] = random.uniform(0.5, 2)
    
    def check_collisions(self):
        """Check for all collisions"""
        # Coin collisions
        coins_hit = arcade.check_for_collision_with_list(self.player, self.coin_list)
        for coin in coins_hit:
            coin.remove_from_sprite_lists()
            self.coins_collected += 1
            self.score += 10
            # Play coin sound
            if self.coin_sound:
                arcade.play_sound(self.coin_sound, volume=0.5)
        
        # Enemy collisions (only in level 2)
        if self.level == 2:
            enemies_hit = arcade.check_for_collision_with_list(self.player, self.enemy_list)
            for enemy in enemies_hit:
                self.health -= 5
                
                # Play enemy hit sound
                if self.enemy_hit_sound:
                    arcade.play_sound(self.enemy_hit_sound, volume=0.3)
                
                # Knockback
                if self.player.center_x < enemy.center_x:
                    self.player.change_x = -8
                    self.player.change_y = 5
                else:
                    self.player.change_x = 8
                    self.player.change_y = 5
        
        # Flag collision - WIN CONDITION
        for wall in self.wall_list:
            if hasattr(wall, 'is_flag'):
                if arcade.check_for_collision(self.player, wall):
                    if self.coins_collected >= self.total_coins:
                        if self.level == 1:
                            self.state = LEVEL_COMPLETE
                            # Play level complete sound
                            if self.level_complete_sound:
                                arcade.play_sound(self.level_complete_sound, volume=0.5)
                        else:
                            self.state = GAME_WIN
                            # Play win sound
                            if self.win_sound:
                                arcade.play_sound(self.win_sound, volume=0.7)
    
    def update_enemies(self):
        """Update enemy movement"""
        for enemy in self.enemy_list:
            enemy.center_x += enemy.change_x
            
            # Simple boundary check
            if enemy.left < 100 or enemy.right > 1900:
                enemy.change_x *= -1
    
    def on_update(self, delta_time):
        """Game logic update"""
        if self.state == MENU:
            self.update_menu_particles(delta_time)
        elif self.state == PLAYING:
            # Update animation
            self.update_animation(delta_time)
            
            # Update physics
            self.physics_engine.update()
            
            # Update enemies
            if self.level == 2:
                self.update_enemies()
            
            # Check collisions
            self.check_collisions()
            
            # Check game over
            if self.health <= 0:
                self.health = 0
                self.state = GAME_OVER
                # Play lose sound
                if self.lose_sound:
                    arcade.play_sound(self.lose_sound, volume=0.7)
    
    # ========== DRAWING METHODS ==========
    def draw_menu(self):
        """Draw main menu with enhanced visuals"""
        # Gradient background
        for y in range(0, SCREEN_HEIGHT, 10):
            color_factor = y / SCREEN_HEIGHT
            color = (
                int(10 + color_factor * 40),
                int(20 + color_factor * 60),
                int(100 + color_factor * 100),
                255
            )
            arcade.draw_lrbt_rectangle_filled(0, SCREEN_WIDTH, y, y + 10, color)
        
        # Draw animated particles
        for particle in self.menu_particles:
            arcade.draw_circle_filled(
                particle['x'], particle['y'],
                particle['size'],
                particle['color'] + (particle['alpha'],)
            )
        
        # Title with glow effect
        title_text = "PLATFORM ADVENTURE"
        title_x = SCREEN_WIDTH // 2
        title_y = SCREEN_HEIGHT - 150
        
        # Glow effect
        for i in range(5, 0, -1):
            glow_size = 64 + i * 2
            glow_alpha = 30 * i
            self.draw_text(title_text, title_x, title_y, 
                          (255, 255, 200, glow_alpha), glow_size, 
                          align="center", bold=True)
        
        # Main title
        self.draw_text(title_text, title_x, title_y, 
                      arcade.color.GOLD, 64, align="center", bold=True)
        
        # Subtitle
        self.draw_text("Final Lab Platformer Game", 
                      SCREEN_WIDTH // 2, SCREEN_HEIGHT - 210,
                      arcade.color.LIGHT_GRAY, 28, align="center")
        
        # Central menu box with gradient
        box_y = SCREEN_HEIGHT // 2
        self.draw_gradient_box(SCREEN_WIDTH // 2, box_y,
                              SCREEN_WIDTH - 200, 320,
                              UI_BACKGROUND)
        
        # Menu options
        options = [
            ("🎮 PLAY GAME (ENTER)", LEVEL_SELECT),
            ("📖 INSTRUCTIONS (I)", INSTRUCTIONS),
            ("❌ EXIT (ESC)", None)
        ]
        
        for i, (text, target_state) in enumerate(options):
            button_y = box_y + 80 - (i * 80)
            color = UI_GREEN if i == 0 else UI_HIGHLIGHT if i == 1 else UI_RED
            
            # Button hover effect
            mouse_x, mouse_y = self.get_mouse_position()
            button_rect = (SCREEN_WIDTH//2 - 200, button_y - 25, 
                          SCREEN_WIDTH//2 + 200, button_y + 25)
            if (button_rect[0] < mouse_x < button_rect[2] and 
                button_rect[1] < mouse_y < button_rect[3]):
                color = (color[0] + 30, color[1] + 30, color[2] + 30, color[3])
            
            self.draw_rounded_box(SCREEN_WIDTH // 2, button_y, 400, 50, color)
            self.draw_text(text, SCREEN_WIDTH // 2, button_y,
                          arcade.color.WHITE, 24, align="center", bold=True)
        
        # Version info
        self.draw_text("v1.0 • Final Lab Submission", 
                      SCREEN_WIDTH // 2, 40,
                      (150, 150, 150, 200), 16, align="center")
    
    def draw_level_select(self):
        """Draw level selection screen"""
        # Background
        self.draw_menu_background()
        
        # Title
        self.draw_text_with_shadow("SELECT LEVEL", 
                                  SCREEN_WIDTH // 2, SCREEN_HEIGHT - 150,
                                  arcade.color.LIGHT_BLUE, 56, align="center")
        
        # Level 1 card
        level1_y = SCREEN_HEIGHT // 2 + 80
        self.draw_rounded_box(SCREEN_WIDTH // 2 - 300, level1_y, 500, 400, UI_GREEN)
        
        # Level 1 icon
        arcade.draw_circle_filled(SCREEN_WIDTH // 2 - 300, level1_y + 120, 60, arcade.color.LIGHT_GREEN)
        self.draw_text("1", SCREEN_WIDTH // 2 - 300, level1_y + 120,
                      arcade.color.DARK_GREEN, 48, align="center", bold=True)
        
        self.draw_text("LEVEL 1", SCREEN_WIDTH // 2 - 300, level1_y + 40,
                      arcade.color.WHITE, 32, align="center", bold=True)
        
        self.draw_text("BEGINNER", SCREEN_WIDTH // 2 - 300, level1_y,
                      arcade.color.LIGHT_GREEN, 24, align="center")
        
        self.draw_text("• Easy platforms", SCREEN_WIDTH // 2 - 300, level1_y - 40,
                      arcade.color.LIGHT_YELLOW, 20, align="center")
        self.draw_text("• No enemies", SCREEN_WIDTH // 2 - 300, level1_y - 70,
                      arcade.color.LIGHT_YELLOW, 20, align="center")
        self.draw_text("• " + str(LEVEL_1_COINS) + " coins", SCREEN_WIDTH // 2 - 300, level1_y - 100,
                      arcade.color.GOLD, 20, align="center")
        
        # Level 1 button
        button_color = UI_GREEN
        mouse_x, mouse_y = self.get_mouse_position()
        if SCREEN_WIDTH//2 - 300 - 250 < mouse_x < SCREEN_WIDTH//2 - 300 + 250 and level1_y - 150 < mouse_y < level1_y - 100:
            button_color = (button_color[0] + 30, button_color[1] + 30, button_color[2] + 30, button_color[3])
        
        self.draw_rounded_box(SCREEN_WIDTH // 2 - 300, level1_y - 125, 300, 50, button_color)
        self.draw_text("PLAY (1 or Click)", SCREEN_WIDTH // 2 - 300, level1_y - 125,
                      arcade.color.WHITE, 22, align="center", bold=True)
        
        # Level 2 card
        level2_y = SCREEN_HEIGHT // 2 + 80
        self.draw_rounded_box(SCREEN_WIDTH // 2 + 300, level2_y, 500, 400, UI_ORANGE)
        
        # Level 2 icon with enemy symbol
        arcade.draw_circle_filled(SCREEN_WIDTH // 2 + 300, level2_y + 120, 60, arcade.color.ORANGE)
        self.draw_text("2", SCREEN_WIDTH // 2 + 300, level2_y + 120,
                      arcade.color.DARK_RED, 48, align="center", bold=True)
        
        self.draw_text("LEVEL 2", SCREEN_WIDTH // 2 + 300, level2_y + 40,
                      arcade.color.WHITE, 32, align="center", bold=True)
        
        self.draw_text("ADVANCED", SCREEN_WIDTH // 2 + 300, level2_y,
                      arcade.color.ORANGE_RED, 24, align="center")
        
        self.draw_text("• Moving enemies", SCREEN_WIDTH // 2 + 300, level2_y - 40,
                      arcade.color.LIGHT_YELLOW, 20, align="center")
        self.draw_text("• More challenging", SCREEN_WIDTH // 2 + 300, level2_y - 70,
                      arcade.color.LIGHT_YELLOW, 20, align="center")
        self.draw_text("• " + str(LEVEL_2_COINS) + " coins", SCREEN_WIDTH // 2 + 300, level2_y - 100,
                      arcade.color.GOLD, 20, align="center")
        
        # Level 2 button
        button_color = UI_ORANGE
        if SCREEN_WIDTH//2 + 300 - 250 < mouse_x < SCREEN_WIDTH//2 + 300 + 250 and level2_y - 150 < mouse_y < level2_y - 100:
            button_color = (button_color[0] + 30, button_color[1] + 30, button_color[2] + 30, button_color[3])
        
        self.draw_rounded_box(SCREEN_WIDTH // 2 + 300, level2_y - 125, 300, 50, button_color)
        self.draw_text("PLAY (2 or Click)", SCREEN_WIDTH // 2 + 300, level2_y - 125,
                      arcade.color.WHITE, 22, align="center", bold=True)
        
        # Back button
        self.draw_rounded_box(SCREEN_WIDTH // 2, 100, 200, 50, UI_BACKGROUND)
        self.draw_text("BACK (ESC)", SCREEN_WIDTH // 2, 100,
                      arcade.color.LIGHT_GRAY, 22, align="center")
    
    def draw_instructions(self):
        """Draw instructions screen"""
        # Background
        self.draw_menu_background()
        
        # Title
        self.draw_text_with_shadow("HOW TO PLAY", 
                                  SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100,
                                  arcade.color.LIGHT_GREEN, 56, align="center")
        
        # Instructions box
        self.draw_rounded_box(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2,
                             800, 400, UI_BACKGROUND)
        
        instructions = [
            ("🎯 OBJECTIVE", "Collect ALL coins and reach the GIANT RED FLAG!"),
            ("🕹️ CONTROLS", "Arrow Keys = Move, Space = Jump"),
            ("⭐ COINS", f"Level 1: {LEVEL_1_COINS} coins, Level 2: {LEVEL_2_COINS} coins"),
            ("⚠️ DANGERS", "Level 2 has enemies! Avoid them or lose health!"),
            ("❤️ HEALTH", f"Start with {STARTING_HEALTH} HP. Enemies reduce it."),
            ("🎮 GAME STATES", "Menu → Level Select → Play → Win/Lose"),
            ("⏸️ PAUSE", "Press P during gameplay to pause")
        ]
        
        for i, (title, text) in enumerate(instructions):
            y_pos = SCREEN_HEIGHT // 2 + 120 - (i * 50)
            self.draw_text(title, SCREEN_WIDTH // 2 - 300, y_pos,
                          arcade.color.YELLOW, 22, align="left", bold=True)
            self.draw_text(text, SCREEN_WIDTH // 2 + 100, y_pos,
                          arcade.color.LIGHT_GRAY, 20, align="left")
        
        # Key visuals
        keys_y = SCREEN_HEIGHT // 2 - 150
        key_colors = [UI_GREEN, UI_HIGHLIGHT, UI_ORANGE]
        key_labels = ["←→ Move", "SPACE Jump", "P Pause"]
        
        for i, (label, color) in enumerate(zip(key_labels, key_colors)):
            x_pos = SCREEN_WIDTH // 2 - 100 + (i * 200)
            self.draw_rounded_box(x_pos, keys_y, 180, 50, color)
            self.draw_text(label, x_pos, keys_y,
                          arcade.color.WHITE, 20, align="center", bold=True)
        
        # Back button
        self.draw_rounded_box(SCREEN_WIDTH // 2, 100, 200, 50, UI_BACKGROUND)
        self.draw_text("BACK (ESC)", SCREEN_WIDTH // 2, 100,
                      arcade.color.LIGHT_GRAY, 22, align="center")
    
    def draw_game(self):
        """Draw the game world"""
        # Sky background with gradient
        for y in range(0, SCREEN_HEIGHT, 2):
            color_factor = y / SCREEN_HEIGHT
            color = (
                int(100 + color_factor * 100),
                int(150 + color_factor * 100),
                int(255 - color_factor * 100),
                255
            )
            arcade.draw_lrbt_rectangle_filled(0, 2000, y, y + 2, color)
        
        # Draw decorations first (background elements)
        self.decoration_list.draw()
        
        # Draw all game sprites
        self.wall_list.draw()
        self.coin_list.draw()
        self.enemy_list.draw()
        self.player_list.draw()
        
        # Draw coin glow effects
        for coin in self.coin_list:
            # Add a pulsing glow effect
            pulse = (arcade.get_frames_count() % 60) / 60.0
            glow_size = coin.width // 3 + pulse * 5
            arcade.draw_circle_filled(coin.center_x, coin.center_y, 
                                     glow_size, (255, 255, 200, 50))
    
    def draw_ui(self):
        """Draw user interface"""
        # Top UI bar with gradient
        self.draw_gradient_box(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 40,
                             SCREEN_WIDTH - 40, 60, UI_BACKGROUND)
        
        # Health section (left)
        self.draw_text("❤️ HEALTH", 100, SCREEN_HEIGHT - 50,
                      arcade.color.WHITE, 20, bold=True)
        
        # Health bar with border
        health_width = 200
        health_percent = self.health / STARTING_HEALTH
        current_health = health_width * health_percent
        
        # Bar background
        arcade.draw_lrbt_rectangle_filled(100, 100 + health_width,
                                         SCREEN_HEIGHT - 70, SCREEN_HEIGHT - 60,
                                         arcade.color.DARK_RED)
        
        # Bar fill with gradient
        if health_percent > 0.6:
            color = arcade.color.GREEN
        elif health_percent > 0.3:
            color = arcade.color.YELLOW
        else:
            color = arcade.color.RED
            
        arcade.draw_lrbt_rectangle_filled(100, 100 + current_health,
                                         SCREEN_HEIGHT - 70, SCREEN_HEIGHT - 60,
                                         color)
        
        # Bar border
        arcade.draw_lrbt_rectangle_outline(100, 100 + health_width,
                                          SCREEN_HEIGHT - 70, SCREEN_HEIGHT - 60,
                                          arcade.color.WHITE, 2)
        
        # Health text
        health_text = f"{self.health}/{STARTING_HEALTH}"
        self.draw_text(health_text, 100 + health_width + 10, SCREEN_HEIGHT - 65,
                      arcade.color.WHITE, 18)
        
        # Score section (center-left)
        self.draw_text("⭐ SCORE", SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT - 50,
                      arcade.color.WHITE, 20, bold=True)
        self.draw_text(f"{self.score:06d}", SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT - 70,
                      arcade.color.YELLOW, 28, bold=True)
        
        # Coins section (center-right) - IMPORTANT: Shows progress
        self.draw_text("💰 COINS", SCREEN_WIDTH // 2 + 100, SCREEN_HEIGHT - 50,
                      arcade.color.WHITE, 20, bold=True)
        coin_text = f"{self.coins_collected}/{self.total_coins}"
        coin_color = arcade.color.GOLD if self.coins_collected >= self.total_coins else arcade.color.YELLOW
        self.draw_text(coin_text, SCREEN_WIDTH // 2 + 100, SCREEN_HEIGHT - 70,
                      coin_color, 28, bold=True)
        
        # Add visual indicator when all coins are collected
        if self.coins_collected >= self.total_coins:
            # Draw a pulsing effect
            pulse = abs(int(self.score % 60) - 30) / 30.0  # 0 to 1 pulse
            self.draw_text("✓ READY FOR FLAG!", SCREEN_WIDTH // 2 + 100, SCREEN_HEIGHT - 100,
                          (0, 255, 0, int(200 + pulse * 55)), 16, align="center", bold=True)
        
        # Level section (right)
        level_name = "📘 LEVEL 1" if self.level == 1 else "📗 LEVEL 2"
        level_color = arcade.color.LIGHT_GREEN if self.level == 1 else arcade.color.ORANGE
        self.draw_text(level_name, SCREEN_WIDTH - 150, SCREEN_HEIGHT - 65,
                      level_color, 24, bold=True)
        
        # Bottom UI bar
        self.draw_rounded_box(SCREEN_WIDTH // 2, 40,
                             SCREEN_WIDTH - 40, 60, UI_BACKGROUND)
        
        # Controls reminder
        controls_text = "🕹️ CONTROLS: ARROWS=MOVE, SPACE=JUMP, R=RESTART, P=PAUSE, ESC=MENU"
        self.draw_text(controls_text, SCREEN_WIDTH // 2, 40,
                      arcade.color.LIGHT_GRAY, 18, align="center")
        
        # WIN CONDITION REMINDER
        win_condition = "🎯 WIN: Collect ALL coins then reach the GIANT RED FLAG!"
        self.draw_text(win_condition, SCREEN_WIDTH // 2, 15,
                      arcade.color.LIGHT_GREEN, 16, align="center", bold=True)
        
        # Level-specific warnings
        if self.level == 2:
            warning_text = "⚠️ WARNING: ENEMIES AHEAD! They damage you on contact!"
            self.draw_text(warning_text, SCREEN_WIDTH // 2, -5,
                          arcade.color.RED, 16, align="center", bold=True)
    
    def draw_paused(self):
        """Draw pause screen"""
        # Draw game behind with dark overlay
        self.draw_game()
        self.draw_ui()
        arcade.draw_lrbt_rectangle_filled(0, SCREEN_WIDTH, 0, SCREEN_HEIGHT,
                                         (0, 0, 0, 150))
        
        # Pause box
        self.draw_rounded_box(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2,
                             600, 300, (0, 0, 100, 200))
        
        # Pause text
        self.draw_text_with_shadow("⏸️ GAME PAUSED", 
                                  SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 80,
                                  arcade.color.LIGHT_BLUE, 60, align="center")
        
        # Options
        options = [
            ("▶️ RESUME (P)", PLAYING),
            ("🔄 RESTART (R)", None),
            ("🏠 MAIN MENU (ESC)", MENU)
        ]
        
        for i, (text, action) in enumerate(options):
            y_pos = SCREEN_HEIGHT // 2 - 20 - (i * 70)
            color = UI_GREEN if i == 0 else UI_ORANGE if i == 1 else UI_HIGHLIGHT
            
            self.draw_rounded_box(SCREEN_WIDTH // 2, y_pos, 350, 50, color)
            self.draw_text(text, SCREEN_WIDTH // 2, y_pos,
                          arcade.color.WHITE, 24, align="center", bold=True)
    
    def draw_game_over(self):
        """Draw game over screen"""
        # Draw game behind with dark overlay
        self.draw_game()
        arcade.draw_lrbt_rectangle_filled(0, SCREEN_WIDTH, 0, SCREEN_HEIGHT,
                                         (0, 0, 0, 200))
        
        # Game over box
        self.draw_rounded_box(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50,
                             700, 300, UI_RED)
        
        # Game over text
        self.draw_text_with_shadow("💀 GAME OVER", 
                                  SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 120,
                                  arcade.color.RED, 72, align="center",
                                  shadow_offset=4)
        
        # Stats
        self.draw_text(f"Final Score: {self.score}", 
                      SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 40,
                      arcade.color.WHITE, 36, align="center")
        
        self.draw_text(f"Coins Collected: {self.coins_collected}/{self.total_coins}", 
                      SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2,
                      arcade.color.GOLD, 28, align="center")
        
        # Win condition reminder
        if self.coins_collected < self.total_coins:
            self.draw_text("❌ You didn't collect all coins!", 
                          SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 40,
                          arcade.color.YELLOW, 22, align="center")
        
        # Options
        self.draw_rounded_box(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 100,
                             400, 60, UI_HIGHLIGHT)
        self.draw_text("🔄 RESTART (ENTER)", 
                      SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 100,
                      arcade.color.WHITE, 24, align="center", bold=True)
        
        self.draw_rounded_box(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 180,
                             350, 60, UI_BACKGROUND)
        self.draw_text("🏠 MAIN MENU (ESC)", 
                      SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 180,
                      arcade.color.LIGHT_GRAY, 22, align="center")
    
    def draw_level_complete(self):
        """Draw level complete screen"""
        # Draw game behind with semi-transparent overlay
        self.draw_game()
        arcade.draw_lrbt_rectangle_filled(0, SCREEN_WIDTH, 0, SCREEN_HEIGHT,
                                         (0, 100, 0, 150))
        
        # Level complete box
        self.draw_rounded_box(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50,
                             800, 350, (0, 150, 0, 200))
        
        # Title
        level_text = "🎉 LEVEL 1 COMPLETE!" if self.level == 1 else "🎊 LEVEL 2 COMPLETE!"
        self.draw_text_with_shadow(level_text, 
                                  SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 150,
                                  arcade.color.GOLD, 60, align="center",
                                  shadow_offset=3)
        
        # Stats
        self.draw_text(f"⭐ Score: {self.score}", 
                      SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 70,
                      arcade.color.WHITE, 40, align="center")
        
        self.draw_text(f"💰 Coins: {self.coins_collected}/{self.total_coins}", 
                      SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20,
                      arcade.color.GOLD, 32, align="center")
        
        # Next level warning for level 1
        if self.level == 1:
            self.draw_rounded_box(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50,
                                 600, 60, UI_ORANGE)
            self.draw_text("⚠️ NEXT LEVEL HAS ENEMIES!", 
                          SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50,
                          arcade.color.RED, 24, align="center", bold=True)
        
        # Continue button
        button_text = "➡️ CONTINUE TO LEVEL 2" if self.level == 1 else "🏆 VICTORY!"
        button_color = UI_GREEN if self.level == 1 else UI_HIGHLIGHT
        self.draw_rounded_box(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 140,
                             450, 70, button_color)
        self.draw_text(button_text, 
                      SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 140,
                      arcade.color.WHITE, 28, align="center", bold=True)
        
        # Menu button
        self.draw_rounded_box(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 230,
                             350, 60, UI_BACKGROUND)
        self.draw_text("🏠 MAIN MENU (ESC)", 
                      SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 230,
                      arcade.color.LIGHT_GRAY, 22, align="center")
    
    def draw_game_win(self):
        """Draw game win screen"""
        # Draw game behind with celebration overlay
        self.draw_game()
        arcade.draw_lrbt_rectangle_filled(0, SCREEN_WIDTH, 0, SCREEN_HEIGHT,
                                         (255, 255, 255, 50))
        
        # Add celebration particles
        for _ in range(20):
            x = random.randint(100, SCREEN_WIDTH - 100)
            y = random.randint(100, SCREEN_HEIGHT - 100)
            color = random.choice([arcade.color.GOLD, arcade.color.SILVER, 
                                  arcade.color.PURPLE, arcade.color.BLUE])
            arcade.draw_circle_filled(x, y, 8, color)
        
        # Victory box
        self.draw_rounded_box(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50,
                             900, 400, (100, 0, 100, 200))
        
        # Victory text
        self.draw_text_with_shadow("🏆 VICTORY!", 
                                  SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 180,
                                  arcade.color.GOLD, 80, align="center",
                                  shadow_offset=5)
        
        self.draw_text("🎉 CONGRATULATIONS!", 
                      SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100,
                      arcade.color.LIGHT_BLUE, 40, align="center", bold=True)
        
        # Final score
        self.draw_text(f"⭐ FINAL SCORE: {self.score}", 
                      SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 30,
                      arcade.color.WHITE, 44, align="center", bold=True)
        
        self.draw_text(f"💰 Total Coins Collected: {self.coins_collected}", 
                      SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30,
                      arcade.color.GOLD, 32, align="center")
        
        # Win summary
        self.draw_text("✅ You collected ALL coins and reached the flag!", 
                      SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 80,
                      arcade.color.LIGHT_GREEN, 28, align="center", bold=True)
        
        # Play again button
        self.draw_rounded_box(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 150,
                             400, 70, UI_GREEN)
        self.draw_text("🔄 PLAY AGAIN (ENTER)", 
                      SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 150,
                      arcade.color.WHITE, 28, align="center", bold=True)
        
        # Menu button
        self.draw_rounded_box(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 240,
                             350, 60, UI_BACKGROUND)
        self.draw_text("🏠 MAIN MENU (ESC)", 
                      SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 240,
                      arcade.color.LIGHT_GRAY, 24, align="center")
    
    def on_draw(self):
        """Render the screen"""
        self.clear()
        
        if self.state == MENU:
            self.draw_menu()
        elif self.state == LEVEL_SELECT:
            self.draw_level_select()
        elif self.state == INSTRUCTIONS:
            self.draw_instructions()
        elif self.state == PLAYING:
            self.draw_game()
            self.draw_ui()
        elif self.state == PAUSED:
            self.draw_paused()
        elif self.state == GAME_OVER:
            self.draw_game_over()
        elif self.state == LEVEL_COMPLETE:
            self.draw_level_complete()
        elif self.state == GAME_WIN:
            self.draw_game_win()
    
    # ========== HELPER DRAW FUNCTIONS ==========
    def draw_text(self, text, x, y, color, size, align="center", bold=False):
        """Improved text drawing with better positioning"""
        # Calculate y position to account for text height
        if align == "center":
            arcade.draw_text(text, x, y, color, size, 
                           anchor_x="center", anchor_y="center",
                           bold=bold)
        elif align == "left":
            arcade.draw_text(text, x, y, color, size,
                           anchor_y="center", bold=bold)
        else:  # right
            arcade.draw_text(text, x, y, color, size,
                           anchor_x="right", anchor_y="center",
                           bold=bold)
    
    def draw_text_with_shadow(self, text, x, y, color, size, align="center", shadow_offset=2):
        """Draw text with a shadow for better readability"""
        # Shadow
        shadow_color = (0, 0, 0, 200)
        self.draw_text(text, x + shadow_offset, y - shadow_offset, 
                      shadow_color, size, align)
        # Main text
        self.draw_text(text, x, y, color, size, align, bold=True)
    
    def draw_rounded_box(self, center_x, center_y, width, height, color):
        """Draw a box with rounded appearance"""
        # Main rectangle
        arcade.draw_rectangle_filled(center_x, center_y, width, height, color)
        
        # Border
        arcade.draw_rectangle_outline(center_x, center_y, width, height, arcade.color.WHITE, 2)
        
        # Rounded corners
        corner_radius = 10
        corners = [
            (center_x - width//2 + corner_radius, center_y + height//2 - corner_radius),
            (center_x + width//2 - corner_radius, center_y + height//2 - corner_radius),
            (center_x + width//2 - corner_radius, center_y - height//2 + corner_radius),
            (center_x - width//2 + corner_radius, center_y - height//2 + corner_radius)
        ]
        
        for cx, cy in corners:
            arcade.draw_circle_filled(cx, cy, corner_radius, color)
    
    def draw_gradient_box(self, center_x, center_y, width, height, color):
        """Draw a box with gradient effect"""
        # Main rectangle with slight gradient
        top_color = (min(color[0] + 30, 255), 
                    min(color[1] + 30, 255), 
                    min(color[2] + 30, 255), 
                    color[3])
        bottom_color = (max(color[0] - 30, 0), 
                       max(color[1] - 30, 0), 
                       max(color[2] - 30, 0), 
                       color[3])
        
        arcade.draw_lrbt_rectangle_filled(
            center_x - width//2, center_x + width//2,
            center_y - height//2, center_y,
            bottom_color
        )
        arcade.draw_lrbt_rectangle_filled(
            center_x - width//2, center_x + width//2,
            center_y, center_y + height//2,
            top_color
        )
        
        # Border
        arcade.draw_rectangle_outline(center_x, center_y, width, height, arcade.color.WHITE, 2)
    
    def draw_menu_background(self):
        """Draw a nice background for menu screens"""
        # Gradient background
        for y in range(0, SCREEN_HEIGHT, 10):
            color_factor = y / SCREEN_HEIGHT
            color = (
                int(20 + color_factor * 50),
                int(40 + color_factor * 80),
                int(120 + color_factor * 100),
                255
            )
            arcade.draw_lrbt_rectangle_filled(0, SCREEN_WIDTH, y, y + 10, color)
        
        # Subtle pattern
        for _ in range(20):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            size = random.randint(20, 60)
            alpha = random.randint(10, 40)
            arcade.draw_circle_filled(x, y, size, (255, 255, 255, alpha))
    
    def get_mouse_position(self):
        """Get current mouse position"""
        return self._mouse_x, self._mouse_y
    
    # ========== INPUT HANDLING ==========
    def on_key_press(self, key, modifiers):
        """Handle key presses"""
        if self.state == MENU:
            if key == arcade.key.ENTER or key == arcade.key.SPACE:
                self.state = LEVEL_SELECT
            elif key == arcade.key.I:
                self.state = INSTRUCTIONS
            elif key == arcade.key.ESCAPE:
                arcade.close_window()
        
        elif self.state == LEVEL_SELECT:
            if key == arcade.key.KEY_1:
                self.setup_game(1)
            elif key == arcade.key.KEY_2:
                self.setup_game(2)
            elif key == arcade.key.ESCAPE:
                self.state = MENU
        
        elif self.state == INSTRUCTIONS:
            if key == arcade.key.ESCAPE:
                self.state = MENU
        
        elif self.state == PLAYING:
            # Movement
            if key == arcade.key.UP or key == arcade.key.W or key == arcade.key.SPACE:
                if self.physics_engine.can_jump():
                    self.player.change_y = PLAYER_JUMP
                    # Play jump sound
                    if self.jump_sound:
                        arcade.play_sound(self.jump_sound, volume=0.3)
            elif key == arcade.key.LEFT or key == arcade.key.A:
                self.player.change_x = -PLAYER_SPEED
            elif key == arcade.key.RIGHT or key == arcade.key.D:
                self.player.change_x = PLAYER_SPEED
            
            # Pause
            elif key == arcade.key.P:
                self.was_playing = True
                self.state = PAUSED
            
            # Restart
            elif key == arcade.key.R:
                self.setup_game(self.level)
            
            # Menu
            elif key == arcade.key.ESCAPE:
                self.setup_menu()
        
        elif self.state == PAUSED:
            if key == arcade.key.P:
                self.state = PLAYING
            elif key == arcade.key.R:
                self.setup_game(self.level)
            elif key == arcade.key.ESCAPE:
                self.setup_menu()
        
        elif self.state == GAME_OVER:
            if key == arcade.key.ENTER or key == arcade.key.R:
                self.setup_game(self.level)
            elif key == arcade.key.ESCAPE:
                self.setup_menu()
        
        elif self.state == LEVEL_COMPLETE:
            if key == arcade.key.ENTER:
                if self.level == 1:
                    self.setup_game(2)  # Go to level 2
                else:
                    self.state = GAME_WIN  # Shouldn't happen, but just in case
            elif key == arcade.key.ESCAPE:
                self.setup_menu()
        
        elif self.state == GAME_WIN:
            if key == arcade.key.ENTER or key == arcade.key.R:
                self.setup_game(1)  # Restart from level 1
            elif key == arcade.key.ESCAPE:
                self.setup_menu()
    
    def on_key_release(self, key, modifiers):
        """Handle key releases"""
        if self.state == PLAYING:
            if key == arcade.key.LEFT or key == arcade.key.A:
                if self.player.change_x < 0:
                    self.player.change_x = 0
            elif key == arcade.key.RIGHT or key == arcade.key.D:
                if self.player.change_x > 0:
                    self.player.change_x = 0
    
    def on_mouse_press(self, x, y, button, modifiers):
        """Handle mouse clicks"""
        if button == arcade.MOUSE_BUTTON_LEFT:
            if self.state == MENU:
                # Check menu buttons
                if SCREEN_WIDTH//2 - 200 < x < SCREEN_WIDTH//2 + 200:
                    if SCREEN_HEIGHT//2 + 55 < y < SCREEN_HEIGHT//2 + 105:  # PLAY button
                        self.state = LEVEL_SELECT
                    elif SCREEN_HEIGHT//2 - 25 < y < SCREEN_HEIGHT//2 + 25:  # INSTRUCTIONS button
                        self.state = INSTRUCTIONS
                    elif SCREEN_HEIGHT//2 - 105 < y < SCREEN_HEIGHT//2 - 55:  # EXIT button
                        arcade.close_window()
            
            elif self.state == LEVEL_SELECT:
                # Check level 1 button
                if SCREEN_WIDTH//2 - 300 - 250 < x < SCREEN_WIDTH//2 - 300 + 250:
                    if SCREEN_HEIGHT//2 - 150 < y < SCREEN_HEIGHT//2 - 100:
                        self.setup_game(1)
                
                # Check level 2 button
                if SCREEN_WIDTH//2 + 300 - 250 < x < SCREEN_WIDTH//2 + 300 + 250:
                    if SCREEN_HEIGHT//2 - 150 < y < SCREEN_HEIGHT//2 - 100:
                        self.setup_game(2)
                
                # Check back button
                if SCREEN_WIDTH//2 - 100 < x < SCREEN_WIDTH//2 + 100:
                    if 75 < y < 125:
                        self.state = MENU
            
            elif self.state == INSTRUCTIONS:
                # Check back button
                if SCREEN_WIDTH//2 - 100 < x < SCREEN_WIDTH//2 + 100:
                    if 75 < y < 125:
                        self.state = MENU
            
            elif self.state == PAUSED:
                if SCREEN_WIDTH//2 - 175 < x < SCREEN_WIDTH//2 + 175:
                    if SCREEN_HEIGHT//2 - 45 < y < SCREEN_HEIGHT//2 + 5:  # RESUME
                        self.state = PLAYING
                    elif SCREEN_HEIGHT//2 - 115 < y < SCREEN_HEIGHT//2 - 65:  # RESTART
                        self.setup_game(self.level)
                    elif SCREEN_HEIGHT//2 - 185 < y < SCREEN_HEIGHT//2 - 135:  # MENU
                        self.setup_menu()
            
            elif self.state == GAME_OVER:
                if SCREEN_WIDTH//2 - 200 < x < SCREEN_WIDTH//2 + 200:
                    if SCREEN_HEIGHT//2 - 130 < y < SCREEN_HEIGHT//2 - 70:  # RESTART
                        self.setup_game(self.level)
                    elif SCREEN_HEIGHT//2 - 210 < y < SCREEN_HEIGHT//2 - 150:  # MENU
                        self.setup_menu()
            
            elif self.state == LEVEL_COMPLETE:
                if SCREEN_WIDTH//2 - 225 < x < SCREEN_WIDTH//2 + 225:
                    if SCREEN_HEIGHT//2 - 175 < y < SCREEN_HEIGHT//2 - 105:  # CONTINUE
                        if self.level == 1:
                            self.setup_game(2)
                    elif SCREEN_HEIGHT//2 - 260 < y < SCREEN_HEIGHT//2 - 200:  # MENU
                        self.setup_menu()
            
            elif self.state == GAME_WIN:
                if SCREEN_WIDTH//2 - 200 < x < SCREEN_WIDTH//2 + 200:
                    if SCREEN_HEIGHT//2 - 185 < y < SCREEN_HEIGHT//2 - 115:  # PLAY AGAIN
                        self.setup_game(1)
                    elif SCREEN_HEIGHT//2 - 270 < y < SCREEN_HEIGHT//2 - 210:  # MENU
                        self.setup_menu()


def main():
    """Main function"""
    window = GameView()
    arcade.run()


if __name__ == "__main__":
    main()