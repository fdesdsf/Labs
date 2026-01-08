"""
Platformer Game
In-class lab for Dec 16, 2025.
"""
import arcade

# Constants
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
WINDOW_TITLE = "Platformer"

# Movement speed of player, in pixels per frame
PLAYER_MOVEMENT_SPEED = 5
GRAVITY = 1
PLAYER_JUMP_SPEED = 20
CRATE_MOVEMENT_SPEED = 5
CRATE_GROUND_SPEED = 3  # Slower speed on ground for friction effect
CRATE_VERTICAL_SPEED = 5

# Constants used to scale our sprites from their original size
TILE_SCALING = 0.5

# Game constants
MAX_CRATES = 8


class GameView(arcade.Window):
    """
    Main application class.
    """

    # helper function
    def add_crate(self, position):
        """Add a crate at the given position with selection highlighting"""
        if len(self.crate_list) >= MAX_CRATES:
            return False  # Don't add more than MAX_CRATES
        
        crate = arcade.Sprite(
            ":resources:images/tiles/boxCrate_double.png", 
            scale=TILE_SCALING
        )
        crate.position = position
        crate.is_selected = False  # Add selection flag
        crate.id = len(self.crate_list)  # Give each crate a unique ID
        self.crate_list.append(crate)
        return True

    def select_crate(self, index):
        """Select a crate by index"""
        if 0 <= index < len(self.crate_list):
            # Deselect all crates first
            for crate in self.crate_list:
                crate.is_selected = False
            # Select the new crate
            self.crate_list[index].is_selected = True
            self.selected_crate_index = index
            return True
        return False
    
    def __init__(self):
        # Call the parent class and set up the window
        super().__init__(WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_TITLE)

        # Variable to hold our texture for our player
        self.player_texture = arcade.load_texture(
            ":resources:images/animated_characters/female_adventurer/femaleAdventurer_idle.png"
        )

        # Separate variable that holds the player sprite
        self.player_sprite = arcade.Sprite(self.player_texture)
        self.player_sprite.center_x = 64
        self.player_sprite.center_y = 128

        # SpriteList for our player
        self.player_list = arcade.SpriteList()
        self.player_list.append(self.player_sprite)

        # SpriteList for our boxes and ground
        self.wall_list = arcade.SpriteList(use_spatial_hash=True)

        # Explore platforms vs. walls
        self.crate_list = arcade.SpriteList()
        self.selected_crate_index = 0  # Track currently selected crate
        
        # Collision tracking variables
        self.collision_count = 0
        self.previous_collisions = set()  # Only track collisions from previous frame
        
        # Task 2: Overlap tracking for selected crate
        self.selected_crate_collisions = []  # List of overlap areas for selected crate
        self.selected_crate_colliding = False  # Is selected crate colliding?

        # Create the ground
        for x in range(0, 1250, 64):
            wall = arcade.Sprite(":resources:images/tiles/grassMid.png", scale=TILE_SCALING)
            wall.center_x = x
            wall.center_y = 32
            if x < 512 or x > 640:
                self.wall_list.append(wall)

        # Put some crates on the ground
        coordinate_list = [
            [256, 96],  # work with one crate for now
            # [512, 96], [768, 96]
        ]

        for coordinate in coordinate_list:
            # Add a crate on the ground
            self.add_crate(coordinate)
        
        # Select the first crate by default
        if len(self.crate_list) > 0:
            self.select_crate(0)

        self.background_color = arcade.csscolor.CORNFLOWER_BLUE

        # Use Platformer Physics Engine
        self.physics_engine = arcade.PhysicsEnginePlatformer(
            self.player_sprite,
            walls=self.wall_list,
            platforms=self.crate_list,
            gravity_constant=GRAVITY
        )

    def setup(self):
        """Set up the game here. Call this function to restart the game."""
        pass

    def on_draw(self):
        """Render the screen."""
        # Clear the screen to the background color
        self.clear()

        # Draw our sprites
        self.wall_list.draw()
        self.crate_list.draw()
        self.player_list.draw()

        # Draw selection highlight around selected crate
        if len(self.crate_list) > 0 and self.selected_crate_index < len(self.crate_list):
            selected_crate = self.crate_list[self.selected_crate_index]
            
            # Draw a yellow rectangle around the selected crate using draw_lrbt_rectangle_outline
            # Calculate rectangle coordinates
            left = selected_crate.center_x - selected_crate.width/2 - 5
            right = selected_crate.center_x + selected_crate.width/2 + 5
            bottom = selected_crate.center_y - selected_crate.height/2 - 5
            top = selected_crate.center_y + selected_crate.height/2 + 5
            
            # Draw the outline - Note: function name is draw_lrbt_rectangle_outline (not lrtb)
            arcade.draw_lrbt_rectangle_outline(
                left=left,
                right=right,
                bottom=bottom,
                top=top,
                color=arcade.color.YELLOW,
                border_width=3
            )

        # Task 2: Draw overlap bounding box(es) for selected crate if colliding
        if self.selected_crate_colliding and len(self.selected_crate_collisions) > 0:
            for overlap in self.selected_crate_collisions:
                # Draw filled red rectangle showing overlap area
                # CORRECTED: Using draw_lrbt_rectangle_filled with proper parameter order
                arcade.draw_lrbt_rectangle_filled(
                    left=overlap['left'],
                    right=overlap['right'],
                    bottom=overlap['bottom'],  # BOTTOM comes before TOP
                    top=overlap['top'],
                    color=(255, 0, 0, 150)  # Red with transparency
                )
                # Draw red outline around overlap area
                # CORRECTED: Using draw_lrbt_rectangle_outline with proper parameter order
                arcade.draw_lrbt_rectangle_outline(
                    left=overlap['left'],
                    right=overlap['right'],
                    bottom=overlap['bottom'],  # BOTTOM comes before TOP
                    top=overlap['top'],
                    color=arcade.color.RED,
                    border_width=2
                )

        # Draw crate count
        arcade.draw_text(
            f"Crates: {len(self.crate_list)}/{MAX_CRATES}",
            10, WINDOW_HEIGHT - 30,
            arcade.color.WHITE, 16
        )
        
        # Draw selection info
        if len(self.crate_list) > 0:
            arcade.draw_text(
                f"Selected Crate: {self.selected_crate_index + 1}",
                10, WINDOW_HEIGHT - 50,
                arcade.color.WHITE, 16
            )
        
        # Draw collision count in top-right corner (as shown in the lab image)
        arcade.draw_text(
            f"Collisions: {self.collision_count}",
            WINDOW_WIDTH - 200, WINDOW_HEIGHT - 40,
            arcade.color.YELLOW, 24
        )

    def calculate_overlap(self, rect1, rect2):
        """Calculate overlap rectangle between two rectangles"""
        # rect format: (left, right, bottom, top)
        left = max(rect1[0], rect2[0])
        right = min(rect1[1], rect2[1])
        bottom = max(rect1[2], rect2[2])
        top = min(rect1[3], rect2[3])
        
        # Check if there's actual overlap
        if left < right and bottom < top:
            return {
                'left': left,
                'right': right,
                'bottom': bottom,
                'top': top,
                'width': right - left,
                'height': top - bottom
            }
        return None

    def on_update(self, delta_time):
        """Movement and Game Logic"""
        # Move the player using our physics engine
        self.physics_engine.update()
        
        # Reset collision tracking for this frame
        current_collisions = set()
        self.selected_crate_colliding = False
        self.selected_crate_collisions = []
        
        # Get selected crate if exists
        selected_crate = None
        if len(self.crate_list) > 0 and self.selected_crate_index < len(self.crate_list):
            selected_crate = self.crate_list[self.selected_crate_index]
        
        # Check collisions between crates and walls
        for crate in self.crate_list:
            # Check collision with walls
            wall_collisions = arcade.check_for_collision_with_list(crate, self.wall_list)
            if wall_collisions:
                # For each wall collision, create a unique identifier
                for wall in wall_collisions:
                    # Create a unique pair ID (crate id + wall position)
                    pair_id = (crate.id, f"wall_{wall.center_x}_{wall.center_y}")
                    current_collisions.add(pair_id)
                    
                    # Task 2: Calculate overlap for selected crate
                    if selected_crate and crate.id == selected_crate.id:
                        self.selected_crate_colliding = True
                        # Calculate overlap rectangle
                        crate_rect = (
                            crate.center_x - crate.width/2,
                            crate.center_x + crate.width/2,
                            crate.center_y - crate.height/2,
                            crate.center_y + crate.height/2
                        )
                        wall_rect = (
                            wall.center_x - wall.width/2,
                            wall.center_x + wall.width/2,
                            wall.center_y - wall.height/2,
                            wall.center_y + wall.height/2
                        )
                        overlap = self.calculate_overlap(crate_rect, wall_rect)
                        if overlap:
                            self.selected_crate_collisions.append(overlap)
            
            # Check collisions with other crates
            for other_crate in self.crate_list:
                if crate.id < other_crate.id:  # Only check each pair once (avoid duplicates)
                    if arcade.check_for_collision(crate, other_crate):
                        # Create a pair with sorted IDs
                        pair = (crate.id, other_crate.id)
                        current_collisions.add(pair)
                        
                        # Task 2: Calculate overlap for selected crate
                        if selected_crate and (crate.id == selected_crate.id or other_crate.id == selected_crate.id):
                            self.selected_crate_colliding = True
                            # Determine which crate is the selected one
                            if crate.id == selected_crate.id:
                                crate1, crate2 = crate, other_crate
                            else:
                                crate1, crate2 = other_crate, crate
                            
                            # Calculate overlap rectangle
                            crate1_rect = (
                                crate1.center_x - crate1.width/2,
                                crate1.center_x + crate1.width/2,
                                crate1.center_y - crate1.height/2,
                                crate1.center_y + crate1.height/2
                            )
                            crate2_rect = (
                                crate2.center_x - crate2.width/2,
                                crate2.center_x + crate2.width/2,
                                crate2.center_y - crate2.height/2,
                                crate2.center_y + crate2.height/2
                            )
                            overlap = self.calculate_overlap(crate1_rect, crate2_rect)
                            if overlap:
                                self.selected_crate_collisions.append(overlap)
        
        # Find NEW collisions that STARTED in this frame
        # These are collisions that exist now but didn't exist in the previous frame
        new_collisions = current_collisions - self.previous_collisions
        
        # Count each new collision
        for _ in new_collisions:
            self.collision_count += 1
            print(f"New collision! Total: {self.collision_count}")
        
        # Update previous collisions for next frame
        self.previous_collisions = current_collisions

        # (1) & (4.i) Keep player within screen bounds
        if self.player_sprite.left < 0:
            self.player_sprite.left = 0
            self.player_sprite.change_x = 0
        if self.player_sprite.right > WINDOW_WIDTH:
            self.player_sprite.right = WINDOW_WIDTH
            self.player_sprite.change_x = 0
        if self.player_sprite.top > WINDOW_HEIGHT:
            self.player_sprite.top = WINDOW_HEIGHT
            self.player_sprite.change_y = 0
        if self.player_sprite.bottom < 0:
            self.player_sprite.bottom = 0
            self.player_sprite.change_y = 0

        # Update crate positions and apply bounds
        for crate in self.crate_list:
            # (4.ii) Keep crates above ground
            if crate.center_y < 96:
                crate.center_y = 96
                crate.change_y = 0
            
            # Keep crates within screen bounds
            if crate.left < 0:
                crate.left = 0
                crate.change_x = 0
            if crate.right > WINDOW_WIDTH:
                crate.right = WINDOW_WIDTH
                crate.change_x = 0
            if crate.top > WINDOW_HEIGHT:
                crate.top = WINDOW_HEIGHT
                crate.change_y = 0

    def on_key_press(self, key, modifiers):
        """Called whenever a key is pressed."""
        # Player movement
        if key == arcade.key.UP or key == arcade.key.W:
            speed = PLAYER_MOVEMENT_SPEED
            if self.physics_engine.can_jump():
                speed = PLAYER_JUMP_SPEED
            self.player_sprite.change_y = speed
        elif key == arcade.key.DOWN or key == arcade.key.S:
            self.player_sprite.change_y = -PLAYER_MOVEMENT_SPEED
        elif key == arcade.key.LEFT or key == arcade.key.A:
            self.player_sprite.change_x = -PLAYER_MOVEMENT_SPEED
        elif key == arcade.key.RIGHT or key == arcade.key.D:
            self.player_sprite.change_x = PLAYER_MOVEMENT_SPEED
        
        # Crate movement
        if len(self.crate_list) > 0 and self.selected_crate_index < len(self.crate_list):
            selected_crate = self.crate_list[self.selected_crate_index]
            
            # (5) Apply friction effect: slower movement when on ground
            current_speed = CRATE_GROUND_SPEED if selected_crate.center_y <= 96 else CRATE_MOVEMENT_SPEED
            
            if key == arcade.key.M:  # Right
                selected_crate.change_x = current_speed
            elif key == arcade.key.N:  # Left
                selected_crate.change_x = -current_speed
            elif key == arcade.key.J:  # (2) Up
                selected_crate.change_y = CRATE_VERTICAL_SPEED
            elif key == arcade.key.K:  # (2) Down
                selected_crate.change_y = -CRATE_VERTICAL_SPEED
        
        # (3) Crate selection
        if key == arcade.key.KEY_1:
            self.select_crate(0)
        elif key == arcade.key.KEY_2:
            self.select_crate(1)
        elif key == arcade.key.KEY_3:
            self.select_crate(2)
        elif key == arcade.key.KEY_4:
            self.select_crate(3)
        elif key == arcade.key.KEY_5:
            self.select_crate(4)
        elif key == arcade.key.KEY_6:
            self.select_crate(5)
        elif key == arcade.key.KEY_7:
            self.select_crate(6)
        elif key == arcade.key.KEY_8:
            self.select_crate(7)
        
        # Cycle through crates with TAB key
        elif key == arcade.key.TAB:
            if len(self.crate_list) > 0:
                new_index = (self.selected_crate_index + 1) % len(self.crate_list)
                self.select_crate(new_index)
        
        # Add new crate
        elif key == arcade.key.SPACE:
            # (1) Limit to MAX_CRATES
            if len(self.crate_list) < MAX_CRATES:
                position = self.crate_list[-1].position
                position = list(position)
                position[1] += self.crate_list[-1].height
                if self.add_crate(position):
                    # Select the new crate
                    self.select_crate(len(self.crate_list) - 1)
        
        # Reset collision counter (optional for testing)
        elif key == arcade.key.R:
            self.collision_count = 0
            self.previous_collisions.clear()
            print("Collision counter reset to 0")

    def on_key_release(self, key, modifiers):
        """Called whenever a key is released."""
        # Player movement
        if key == arcade.key.UP or key == arcade.key.W:
            self.player_sprite.change_y = 0
        elif key == arcade.key.DOWN or key == arcade.key.S:
            self.player_sprite.change_y = 0
        elif key == arcade.key.LEFT or key == arcade.key.A:
            self.player_sprite.change_x = 0
        elif key == arcade.key.RIGHT or key == arcade.key.D:
            self.player_sprite.change_x = 0

        # Crate movement
        if len(self.crate_list) > 0 and self.selected_crate_index < len(self.crate_list):
            selected_crate = self.crate_list[self.selected_crate_index]
            if key == arcade.key.M or key == arcade.key.N:
                selected_crate.change_x = 0
            elif key == arcade.key.J or key == arcade.key.K:
                selected_crate.change_y = 0


def main():
    """Main function"""
    window = GameView()
    window.setup()
    arcade.run()  # game loop // infinite

if __name__ == "__main__":
    main()
    
    '''
    Here's a summary of what was implemented:

Implemented TODOs:
(1) Limit crates to 8 max - Added MAX_CRATES = 8 constant and check in add_crate() method

(2) Vertical crate movement - Added 'J' key for up and 'K' key for down movement

(3) Crate selection system - Added:

Number keys 1-8 to select specific crates

TAB key to cycle through crates

selected_crate_index to track selection

Visual crate count and selection info display

(4.i) Player screen bounds - Player can't leave the screen

(4.ii) Crate ground bounds - Crates can't go below y=96 (ground level)

(5) Friction effect - Crates move slower on ground (3 pixels/frame) vs air (5 pixels/frame)

(6) Selection highlighting - Selected crate has a yellow glowing border

Additional improvements:
Added crate count display

Added selection info display

Ensured all array bounds are checked to prevent crashes

Added proper cleanup of movement when releasing keys

Made sure crates also respect screen bounds

Controls:
Player movement: W/A/S/D or Arrow keys

Crate movement: M (right), N (left), J (up), K (down)

Crate selection: Number keys 1-8 or TAB to cycle

Add crate: SPACE (max 8 crates)

Selection highlighting: Yellow border around selected crate
    '''