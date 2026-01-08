import arcade
from arcade import camera

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 650
SCREEN_TITLE = "Platformer with 4-Crate Stack"

# Constants used to scale our sprites from their original size
CHARACTER_SCALING = 1
TILE_SCALING = 0.5
COIN_SCALING = 0.5

# Player movement speed
PLAYER_MOVEMENT_SPEED = 5
GRAVITY = 1
PLAYER_JUMP_SPEED = 25


class MyGame(arcade.Window):
    """
    Main application class.
    """

    def __init__(self):
        # Call the parent class and set up the window
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)

        # These are 'lists' that keep track of our sprites
        self.coin_list = None
        self.wall_list = None
        self.player_list = None

        # Separate variable that holds the player sprite
        self.player_sprite = None

        # Our physics engine
        self.physics_engine = None

        # Cameras (Arcade 3.x style)
        self.camera = camera.Camera2D()
        self.gui_camera = camera.Camera2D()

        # Keep track of the score
        self.score = 0

        # Load sounds
        self.collect_coin_sound = arcade.load_sound(":resources:sounds/coin1.wav")
        self.jump_sound = arcade.load_sound(":resources:sounds/jump1.wav")

        arcade.set_background_color(arcade.csscolor.CORNFLOWER_BLUE)

    def setup(self):
        """Set up the game here. Call this function to restart the game."""
        # Reset the score
        self.score = 0

        # Create the Sprite lists
        self.player_list = arcade.SpriteList()
        self.wall_list = arcade.SpriteList(use_spatial_hash=True)
        self.coin_list = arcade.SpriteList(use_spatial_hash=True)

        # Set up the player, specifically placing it at these coordinates.
        image_source = ":resources:images/animated_characters/female_adventurer/femaleAdventurer_idle.png"
        self.player_sprite = arcade.Sprite(image_source, CHARACTER_SCALING)
        self.player_sprite.center_x = 64
        self.player_sprite.center_y = 128
        self.player_list.append(self.player_sprite)

        # Create the ground
        # This shows using a loop to place multiple sprites horizontally
        for x in range(0, 1250, 64):
            wall = arcade.Sprite(":resources:images/tiles/grassMid.png", TILE_SCALING)
            wall.center_x = x
            wall.center_y = 32
            self.wall_list.append(wall)

        # Put some crates on the ground
        # This shows using a coordinate list to place sprites
        
        # FIRST CRATE: Single crate at position 256
        single_crate_position = [[256, 96]]
        
        for coordinate in single_crate_position:
            crate = arcade.Sprite(":resources:images/tiles/boxCrate_double.png", TILE_SCALING)
            crate.position = coordinate
            self.wall_list.append(crate)

        # SECOND CRATE: Stack of 4 crates at position 512
        # The scaled crate height is 128 * TILE_SCALING (0.5) = 64 pixels.
        # We need a 64-pixel vertical difference between centers for them to stack perfectly.
        
        base_y = 96
        crate_height = 64
        
        crate_stack_positions = [
            [512, base_y],                       # Bottom crate (Center Y = 96)
            [512, base_y + crate_height],        # Middle crate 1 (Center Y = 160)
            [512, base_y + 2 * crate_height],    # Middle crate 2 (Center Y = 224)
            [512, base_y + 3 * crate_height]     # Top crate (Center Y = 288)
        ]
        
        for pos in crate_stack_positions:
            crate = arcade.Sprite(":resources:images/tiles/boxCrate_double.png", TILE_SCALING)
            crate.position = pos
            self.wall_list.append(crate)

        # THIRD CRATE: Single crate at position 768
        single_crate_position2 = [[768, 96]]
        
        for coordinate in single_crate_position2:
            crate = arcade.Sprite(":resources:images/tiles/boxCrate_double.png", TILE_SCALING)
            crate.position = coordinate
            self.wall_list.append(crate)

        # Use a loop to place coins for the player to collect
        for x in range(128, 1250, 256):
            coin = arcade.Sprite(":resources:images/items/coinGold.png", COIN_SCALING)
            coin.center_x = x
            coin.center_y = 96
            self.coin_list.append(coin)

        # Create the 'physics engine' (Arcade 3.x style)
        self.physics_engine = arcade.PhysicsEnginePlatformer(
            player_sprite=self.player_sprite,
            platforms=self.wall_list,
            gravity_constant=GRAVITY,
        )

    def center_camera_to_player(self):
        """Center the camera on the player"""
        self.camera.position = (
            self.player_sprite.center_x,
            self.player_sprite.center_y,
        )

    def on_draw(self):
        """Render the screen."""
        self.clear()

        # Draw world with camera
        with self.camera.activate():
            self.wall_list.draw()
            self.coin_list.draw()
            self.player_list.draw()

        # Draw UI with GUI camera (fixed position)
        with self.gui_camera.activate():
            score_text = f"Score: {self.score}"
            arcade.draw_text(score_text, 10, 10, arcade.csscolor.WHITE, 18)

    def on_key_press(self, key, modifiers):
        """Called whenever a key is pressed."""
        if key == arcade.key.UP or key == arcade.key.W:
            if self.physics_engine.can_jump():
                self.player_sprite.change_y = PLAYER_JUMP_SPEED
                arcade.play_sound(self.jump_sound)
        elif key == arcade.key.LEFT or key == arcade.key.A:
            self.player_sprite.change_x = -PLAYER_MOVEMENT_SPEED
        elif key == arcade.key.RIGHT or key == arcade.key.D:
            self.player_sprite.change_x = PLAYER_MOVEMENT_SPEED

    def on_key_release(self, key, modifiers):
        """Called when the user releases a key."""
        if key == arcade.key.LEFT or key == arcade.key.A:
            self.player_sprite.change_x = 0
        elif key == arcade.key.RIGHT or key == arcade.key.D:
            self.player_sprite.change_x = 0

    def on_update(self, delta_time):
        """Movement and game logic"""
        # Move the player with the physics engine
        self.physics_engine.update()

        # See if we hit any coins
        coin_hit_list = arcade.check_for_collision_with_list(self.player_sprite, self.coin_list)

        # Loop through each coin we hit (if any) and remove it
        for coin in coin_hit_list:
            # Remove the coin
            coin.remove_from_sprite_lists()
            # Play a sound
            arcade.play_sound(self.collect_coin_sound)
            # Add one to the score
            self.score += 1

        # Update camera to follow player
        self.center_camera_to_player()


def main():
    """Main method"""
    window = MyGame()
    window.setup()
    arcade.run()


if __name__ == "__main__":
    main()