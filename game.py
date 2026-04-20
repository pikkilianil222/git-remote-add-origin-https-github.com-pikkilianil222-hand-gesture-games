import pygame
import cv2
import numpy as np
import random
import math

# Initialize Pygame
pygame.init()
WIDTH, HEIGHT = 1200, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("�️ Hand Gesture Racing Game!")
clock = pygame.time.Clock()
font_large = pygame.font.Font(None, 70)
font_medium = pygame.font.Font(None, 45)
font_small = pygame.font.Font(None, 30)

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 100, 255)
YELLOW = (255, 255, 0)
CYAN = (0, 255, 255)
PURPLE = (200, 0, 255)
ORANGE = (255, 165, 0)
LIME = (50, 205, 50)
DARK_GRAY = (40, 40, 40)
ROAD_COLOR = (80, 80, 80)

# Camera setup
cap = None
camera_available = False
print("🔧 Initializing camera...")
try:
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
    ret, test_frame = cap.read()
    if ret:
        camera_available = True
        print("✅ Camera ready!")
    else:
        cap.release()
except:
    pass

if not camera_available:
    print("⚠️  Camera not available - using keyboard mode")
    cap = None

# Hand detection function
def detect_hand_gesture(frame):
    """Detect hand position and gesture"""
    if frame is None:
        return None, None, None
    
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    
    # Skin color ranges in HSV
    lower_red1 = np.array([0, 15, 60])
    upper_red1 = np.array([25, 255, 255])
    lower_red2 = np.array([170, 15, 60])
    upper_red2 = np.array([180, 255, 255])
    
    mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
    mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
    mask = cv2.bitwise_or(mask1, mask2)
    
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    
    contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    
    if not contours:
        return None, None, mask
    
    largest_contour = max(contours, key=cv2.contourArea)
    area = cv2.contourArea(largest_contour)
    
    if area < 500:
        return None, None, mask
    
    M = cv2.moments(largest_contour)
    if M["m00"] > 0:
        hand_x = int(M["m10"] / M["m00"])
        hand_y = int(M["m01"] / M["m00"])
        
        # Determine gesture
        hull = cv2.convexHull(largest_contour)
        hull_area = cv2.contourArea(hull)
        solidity = float(area) / hull_area if hull_area > 0 else 0
        
        gesture = "PALM"
        if solidity > 0.75:
            gesture = "FIST"
        elif solidity < 0.55:
            gesture = "OPEN"
        
        return (hand_x, hand_y), gesture, mask
    
    return None, None, mask

# Game objects
class Player:
    def __init__(self):
        self.x = WIDTH // 2
        self.y = HEIGHT - 100
        self.width = 50
        self.height = 70
        self.speed = 0
        self.max_speed = 15
        self.health = 100
        self.max_health = 100
    
    def draw(self, surface):
        # Draw car body
        pygame.draw.rect(surface, RED, (self.x - self.width // 2, self.y, self.width, self.height))
        # Draw car windows
        pygame.draw.rect(surface, CYAN, (self.x - self.width // 2 + 5, self.y + 10, self.width - 10, 20))
        # Draw wheels
        pygame.draw.circle(surface, BLACK, (int(self.x - self.width // 2 + 10), int(self.y + self.height)), 6)
        pygame.draw.circle(surface, BLACK, (int(self.x + self.width // 2 - 10), int(self.y + self.height)), 6)
        # Health bar
        bar_width = self.width + 20
        pygame.draw.rect(surface, RED, (self.x - bar_width // 2, self.y - 20, bar_width, 8))
        pygame.draw.rect(surface, LIME, (self.x - bar_width // 2, self.y - 20, bar_width * self.health // self.max_health, 8))
    
    def update(self, hand_pos, gesture, keys):
        # Steering
        if hand_pos:
            ratio = WIDTH / 320
            new_x = int(hand_pos[0] * ratio)
            self.x = max(self.width // 2 + 30, min(new_x, WIDTH - self.width // 2 - 30))
        else:
            if keys[pygame.K_LEFT]:
                self.x = max(self.width // 2 + 30, self.x - 12)
            if keys[pygame.K_RIGHT]:
                self.x = min(WIDTH - self.width // 2 - 30, self.x + 12)
        
        # Acceleration with gesture
        if gesture == "FIST":
            self.speed = self.max_speed
        else:
            self.speed = max(0, self.speed - 0.5)
    
    def take_damage(self, damage):
        self.health = max(0, self.health - damage)
    
    def heal(self, amount):
        self.health = min(self.max_health, self.health + amount)
    
    def get_rect(self):
        return pygame.Rect(self.x - self.width // 2, self.y, self.width, self.height)

class Obstacle:
    def __init__(self, x, obs_type="car"):
        self.x = x
        self.y = -80
        self.width = 50
        self.height = 70
        self.obs_type = obs_type
        self.speed = 8
        
        if obs_type == "truck":
            self.width = 60
            self.height = 80
            self.color = ORANGE
        else:
            self.color = YELLOW
    
    def update(self):
        self.y += self.speed
    
    def draw(self, surface):
        if self.obs_type == "truck":
            pygame.draw.rect(surface, self.color, (self.x - self.width // 2, self.y, self.width, self.height))
            pygame.draw.rect(surface, BLACK, (self.x - self.width // 2 + 5, self.y + 15, self.width - 10, 30))
        else:
            pygame.draw.rect(surface, self.color, (self.x - self.width // 2, self.y, self.width, self.height))
            pygame.draw.rect(surface, BLACK, (self.x - self.width // 2 + 5, self.y + 10, self.width - 10, 20))
        
        pygame.draw.circle(surface, BLACK, (int(self.x - self.width // 2 + 10), int(self.y + self.height)), 5)
        pygame.draw.circle(surface, BLACK, (int(self.x + self.width // 2 - 10), int(self.y + self.height)), 5)
    
    def is_offscreen(self):
        return self.y > HEIGHT
    
    def get_rect(self):
        return pygame.Rect(self.x - self.width // 2, self.y, self.width, self.height)

class PowerUp:
    def __init__(self, x):
        self.x = x
        self.y = -50
        self.radius = 20
        self.power_type = random.choice(["health", "shield"])
        self.color = LIME if self.power_type == "health" else CYAN
        self.speed = 6
    
    def update(self):
        self.y += self.speed
    
    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), self.radius, 2)
        # Star symbol
        pygame.draw.polygon(surface, WHITE, [
            (self.x, self.y - self.radius + 5),
            (self.x + 5, self.y + 5),
            (self.x + self.radius, self.y + 5),
            (self.x + 8, self.y + 10),
            (self.x + self.radius + 3, self.y + self.radius),
        ])
    
    def is_offscreen(self):
        return self.y > HEIGHT
    
    def get_rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius * 2, self.radius * 2)

class Particle:
    def __init__(self, x, y, color, vx, vy):
        self.x = x
        self.y = y
        self.color = color
        self.vx = vx
        self.vy = vy
        self.life = 20
    
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.3
        self.life -= 1
    
    def draw(self, surface):
        size = int(6 * (self.life / 20))
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), max(1, size))

# Main game
def run_game():
    player = Player()
    obstacles = []
    powerups = []
    particles = []
    
    score = 0
    level = 1
    distance = 0
    game_over = False
    hand_position = None
    hand_gesture = None
    frame_width = 320
    
    spawn_timer = 0
    spawn_rate = 80
    
    camera_display_rect = pygame.Rect(WIDTH - 200, 10, 190, 143)
    
    running = True
    while running:
        clock.tick(60)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_SPACE and game_over:
                    return run_game()
        
        # Get hand input
        if camera_available and cap and cap.isOpened():
            ret, frame = cap.read()
            if ret:
                frame = cv2.flip(frame, 1)
                frame_height, frame_width = frame.shape[:2]
                hand_pos, gesture, mask = detect_hand_gesture(frame)
                
                if hand_pos:
                    hand_position = hand_pos
                    hand_gesture = gesture
                else:
                    hand_position = None
                    hand_gesture = None
                
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frame_resized = cv2.resize(frame_rgb, (190, 143))
                frame_pygame = pygame.surfarray.make_surface(np.transpose(frame_resized, (1, 0, 2)))
        else:
            hand_position = None
            hand_gesture = None
            frame_pygame = None
        
        keys = pygame.key.get_pressed()
        
        if not game_over:
            # Update player
            player.update(hand_position, hand_gesture, keys)
            
            # Spawn obstacles
            spawn_timer += 1
            spawn_rate = max(40, 80 - level * 5)
            
            if spawn_timer > spawn_rate:
                spawn_timer = 0
                x = random.choice([WIDTH // 3, WIDTH // 2, 2 * WIDTH // 3])
                obs_type = "truck" if random.random() < 0.3 else "car"
                obstacles.append(Obstacle(x, obs_type))
                
                # Spawn power-ups occasionally
                if random.random() < 0.1:
                    powerups.append(PowerUp(x))
            
            # Update distance and score
            distance += player.speed
            score = distance // 10
            
            # Level progression
            level = 1 + distance // 500
            
            # Update obstacles
            for obstacle in obstacles[:]:
                obstacle.update()
                
                # Collision detection
                if obstacle.get_rect().colliderect(player.get_rect()):
                    player.take_damage(25)
                    obstacles.remove(obstacle)
                    
                    # Collision particles
                    for _ in range(8):
                        angle = random.uniform(0, 2 * math.pi)
                        particles.append(Particle(
                            player.x, player.y, RED,
                            math.cos(angle) * 4,
                            math.sin(angle) * 4
                        ))
                    
                    if player.health <= 0:
                        game_over = True
                    continue
                
                if obstacle.is_offscreen():
                    obstacles.remove(obstacle)
            
            # Update power-ups
            for powerup in powerups[:]:
                powerup.update()
                
                if powerup.get_rect().colliderect(player.get_rect()):
                    if powerup.power_type == "health":
                        player.heal(50)
                    else:
                        score += 500
                    powerups.remove(powerup)
                    
                    # Power-up particles
                    for _ in range(10):
                        angle = random.uniform(0, 2 * math.pi)
                        particles.append(Particle(
                            powerup.x, powerup.y, powerup.color,
                            math.cos(angle) * 5,
                            math.sin(angle) * 5
                        ))
                    continue
                
                if powerup.is_offscreen():
                    powerups.remove(powerup)
        
        # Update particles
        for particle in particles[:]:
            particle.update()
            if particle.life <= 0:
                particles.remove(particle)
        
        # Draw everything
        screen.fill(DARK_GRAY)
        
        # Draw road
        road_width = WIDTH // 1.5
        road_x = (WIDTH - road_width) // 2
        pygame.draw.rect(screen, ROAD_COLOR, (road_x, 0, road_width, HEIGHT))
        
        # Draw road lines
        for y in range(-50, HEIGHT, 50):
            pygame.draw.line(screen, YELLOW, (WIDTH // 2, y), (WIDTH // 2, y + 25), 3)
        
        # Draw game objects
        player.draw(screen)
        for obstacle in obstacles:
            obstacle.draw(screen)
        for powerup in powerups:
            powerup.draw(screen)
        for particle in particles:
            particle.draw(screen)
        
        # Draw camera feed
        if frame_pygame:
            screen.blit(frame_pygame, camera_display_rect)
            pygame.draw.rect(screen, CYAN, camera_display_rect, 2)
            gesture_text = font_small.render(f"Gesture: {hand_gesture}", True, GREEN) if hand_gesture else None
            if gesture_text:
                screen.blit(gesture_text, (WIDTH - 200, camera_display_rect.y + camera_display_rect.height + 5))
        else:
            kb_text = font_small.render("⌨️ Keyboard", True, YELLOW)
            screen.blit(kb_text, (WIDTH - 200, camera_display_rect.y + 60))
            pygame.draw.rect(screen, YELLOW, camera_display_rect, 2)
        
        # Draw UI
        ui_y = 30
        score_text = font_medium.render(f"SCORE: {score}", True, YELLOW)
        level_text = font_medium.render(f"LEVEL: {level}", True, CYAN)
        distance_text = font_small.render(f"Distance: {distance}m", True, WHITE)
        speed_text = font_small.render(f"Speed: {int(player.speed)}", True, WHITE)
        
        screen.blit(score_text, (20, ui_y))
        screen.blit(level_text, (20, ui_y + 60))
        screen.blit(distance_text, (20, ui_y + 120))
        screen.blit(speed_text, (20, ui_y + 160))
        
        # Draw controls
        ctrl_y = HEIGHT - 150
        controls = [
            "🖐️ HAND: Steer Left/Right",
            "✊ FIST: Accelerate",
            "← → = Steer",
            "SPACE = Restart"
        ]
        for i, ctrl in enumerate(controls):
            ctrl_text = font_small.render(ctrl, True, WHITE)
            screen.blit(ctrl_text, (20, ctrl_y + i * 35))
        
        # Draw game over screen
        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            game_over_text = font_large.render("GAME OVER!", True, RED)
            final_score = font_medium.render(f"Final Score: {score}", True, YELLOW)
            level_info = font_medium.render(f"Level Reached: {level}", True, CYAN)
            dist_info = font_medium.render(f"Distance: {distance}m", True, WHITE)
            restart_text = font_medium.render("Press SPACE to Restart", True, WHITE)
            
            screen.blit(game_over_text, (WIDTH // 2 - game_over_text.get_width() // 2, HEIGHT // 2 - 150))
            screen.blit(final_score, (WIDTH // 2 - final_score.get_width() // 2, HEIGHT // 2 - 50))
            screen.blit(level_info, (WIDTH // 2 - level_info.get_width() // 2, HEIGHT // 2))
            screen.blit(dist_info, (WIDTH // 2 - dist_info.get_width() // 2, HEIGHT // 2 + 50))
            screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 120))
        
        pygame.display.flip()
    
    if cap:
        cap.release()
    pygame.quit()

# Run game
if __name__ == "__main__":
    print("🏎️ Hand Gesture Racing Game Starting...")
    print("📸 Mode: " + ("Hand Gesture" if camera_available else "Keyboard"))
    print("🎯 Avoid traffic and survive!")
    run_game()

# Camera setup
cap = None
camera_available = False
print("🔧 Initializing camera...")
try:
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
    ret, test_frame = cap.read()
    if ret:
        camera_available = True
        print("✅ Camera ready!")
    else:
        cap.release()
except:
    pass

if not camera_available:
    print("⚠️  Camera not available - using keyboard mode")
    cap = None

# Advanced hand detection function
def detect_hand_gesture(frame):
    """Detect hand position and gesture"""
    if frame is None:
        return None, None, None
    
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    
    # Skin color ranges in HSV
    lower_red1 = np.array([0, 15, 60])
    upper_red1 = np.array([25, 255, 255])
    lower_red2 = np.array([170, 15, 60])
    upper_red2 = np.array([180, 255, 255])
    
    mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
    mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
    mask = cv2.bitwise_or(mask1, mask2)
    
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    
    contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    
    if not contours:
        return None, None, mask
    
    largest_contour = max(contours, key=cv2.contourArea)
    area = cv2.contourArea(largest_contour)
    
    if area < 500:
        return None, None, mask
    
    M = cv2.moments(largest_contour)
    if M["m00"] > 0:
        hand_x = int(M["m10"] / M["m00"])
        hand_y = int(M["m01"] / M["m00"])
        
        # Determine gesture based on contour properties
        hull = cv2.convexHull(largest_contour)
        hull_area = cv2.contourArea(hull)
        solidity = float(area) / hull_area if hull_area > 0 else 0
        
        # Gesture logic: FIST (solid), OPEN (not solid), PALM (centered)
        gesture = "PALM"
        if solidity > 0.75:
            gesture = "FIST"
        elif solidity < 0.55:
            gesture = "OPEN"
        
        return (hand_x, hand_y), gesture, mask
    
    return None, None, mask

# Game objects
class Player:
    def __init__(self):
        self.x = WIDTH // 2
        self.y = HEIGHT - 80
        self.width = 40
        self.height = 50
        self.health = 100
        self.max_health = 100
        self.shield = 0
        self.max_shield = 30
        self.combo = 0
        self.last_hit_time = 0
        self.attacking = False
        self.attack_cooldown = 0
    
    def draw(self, surface):
        # Draw player body
        pygame.draw.rect(surface, BLUE, (self.x - self.width // 2, self.y, self.width, self.height))
        pygame.draw.rect(surface, CYAN, (self.x - self.width // 2, self.y, self.width, self.height), 3)
        
        # Draw shield if active
        if self.shield > 0:
            shield_radius = 35
            pygame.draw.circle(surface, LIME, (self.x, self.y + self.height // 2), shield_radius, 2)
        
        # Draw attack indicator
        if self.attacking:
            pygame.draw.circle(surface, RED, (self.x, self.y + self.height // 2), 50, 3)
    
    def update(self, hand_pos, gesture, keys):
        if hand_pos:
            ratio = WIDTH / 320
            self.x = int(hand_pos[0] * ratio)
            self.x = max(self.width // 2, min(self.x, WIDTH - self.width // 2))
        else:
            if keys[pygame.K_LEFT]:
                self.x = max(self.width // 2, self.x - 10)
            if keys[pygame.K_RIGHT]:
                self.x = min(WIDTH - self.width // 2, self.x + 10)
        
        # Handle gestures
        if gesture == "FIST":
            self.attacking = True
            self.attack_cooldown = 15
        elif gesture == "OPEN":
            self.shield = self.max_shield
        else:
            self.attacking = False
        
        self.attack_cooldown = max(0, self.attack_cooldown - 1)
        self.shield = max(0, self.shield - 0.5)
    
    def take_damage(self, damage):
        if self.shield > 0:
            self.shield -= damage
            return
        self.health -= damage
    
    def get_attack_area(self):
        return pygame.Rect(self.x - 60, self.y - 80, 120, 80)

class Enemy:
    def __init__(self, x, y, enemy_type="normal", level=1):
        self.x = x
        self.y = y
        self.enemy_type = enemy_type
        self.level = level
        self.health = 20 + level * 5
        self.max_health = self.health
        self.radius = 15 if enemy_type == "normal" else 20
        self.speed = 1 + level * 0.3 if enemy_type == "normal" else 0.5 + level * 0.2
        self.direction = random.choice([-1, 1])
        self.fire_rate = 100 - level * 10
        self.fire_timer = self.fire_rate
        
        if enemy_type == "fast":
            self.speed *= 1.8
            self.color = YELLOW
        elif enemy_type == "heavy":
            self.health = 50 + level * 10
            self.max_health = self.health
            self.color = DARK_RED
            self.radius = 25
        elif enemy_type == "boss":
            self.health = 200 + level * 50
            self.max_health = self.health
            self.color = PURPLE
            self.radius = 35
        else:
            self.color = RED
    
    def update(self, player):
        self.x += self.direction * self.speed
        self.y += 0.5
        
        # Bounce off walls
        if self.x - self.radius < 0 or self.x + self.radius > WIDTH - 210:
            self.direction *= -1
        
        # AI targeting player
        if abs(self.x - player.x) < 300 and self.fire_timer <= 0:
            self.fire_timer = self.fire_rate
        else:
            self.fire_timer -= 1
    
    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), self.radius, 2)
        
        # Draw health bar
        bar_width = self.radius * 2
        bar_height = 4
        pygame.draw.rect(surface, RED, (self.x - bar_width // 2, self.y - self.radius - 10, bar_width, bar_height))
        health_ratio = self.health / self.max_health
        pygame.draw.rect(surface, LIME, (self.x - bar_width // 2, self.y - self.radius - 10, bar_width * health_ratio, bar_height))
    
    def take_damage(self, damage):
        self.health -= damage
    
    def is_dead(self):
        return self.health <= 0
    
    def is_offscreen(self):
        return self.y > HEIGHT

class Projectile:
    def __init__(self, x, y, target_x, vx=0, damage=10, is_player=False):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = 6 if is_player else -4
        self.damage = damage
        self.is_player = is_player
        self.radius = 6 if is_player else 5
        self.color = LIME if is_player else ORANGE
    
    def update(self):
        self.x += self.vx
        self.y += self.vy
    
    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), self.radius, 1)
    
    def is_offscreen(self):
        return self.y < -20 or self.y > HEIGHT or self.x < 0 or self.x > WIDTH

class PowerUp:
    def __init__(self, x, y, power_type):
        self.x = x
        self.y = y
        self.power_type = power_type  # "health", "shield", "damage"
        self.radius = 15
        self.speed = 1
        self.color = GREEN if power_type == "health" else CYAN if power_type == "shield" else YELLOW
    
    def update(self):
        self.y += self.speed
    
    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), self.radius, 2)
    
    def is_offscreen(self):
        return self.y > HEIGHT

class Particle:
    def __init__(self, x, y, color, vx, vy):
        self.x = x
        self.y = y
        self.color = color
        self.vx = vx
        self.vy = vy
        self.life = 20
    
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.2
        self.life -= 1
    
    def draw(self, surface):
        size = int(5 * (self.life / 20))
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), max(1, size))

# Game state
def run_game():
    player = Player()
    enemies = []
    projectiles = []
    particles = []
    powerups = []
    
    score = 0
    wave = 1
    enemy_spawned = 0
    spawn_rate = 100
    game_over = False
    game_won = False
    hand_position = None
    hand_gesture = None
    frame_width = 320
    combo_timer = 0
    
    # Camera frame display
    camera_display_rect = pygame.Rect(WIDTH - 200, 10, 190, 143)
    
    running = True
    while running:
        clock.tick(60)
        
        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_SPACE and (game_over or game_won):
                    return run_game()  # Restart
        
        # Get hand position from camera
        if camera_available and cap and cap.isOpened():
            ret, frame = cap.read()
            if ret:
                frame = cv2.flip(frame, 1)
                frame_height, frame_width = frame.shape[:2]
                hand_pos, gesture, mask = detect_hand_gesture(frame)
                
                if hand_pos:
                    hand_position = hand_pos
                    hand_gesture = gesture
                else:
                    hand_position = None
                    hand_gesture = None
                
                # Convert frame for pygame
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frame_resized = cv2.resize(frame_rgb, (190, 143))
                frame_pygame = pygame.surfarray.make_surface(np.transpose(frame_resized, (1, 0, 2)))
        else:
            hand_position = None
            hand_gesture = None
            frame_pygame = None
        
        # Get keyboard input
        keys = pygame.key.get_pressed()
        
        # Update player
        player.update(hand_position, hand_gesture, keys)
        
        # Spawn enemies
        if not game_over and not game_won:
            enemy_spawned += 1
            spawn_rate = max(50, 100 - wave * 5)
            
            if enemy_spawned > spawn_rate:
                enemy_spawned = 0
                
                # Spawn different enemy types based on wave
                if wave <= 3:
                    enemy_type = random.choice(["normal", "fast"])
                elif wave <= 6:
                    enemy_type = random.choice(["normal", "fast", "heavy"])
                else:
                    enemy_type = random.choice(["normal", "fast", "heavy"])
                
                x = random.randint(50, WIDTH - 260)
                enemies.append(Enemy(x, 20, enemy_type, wave))
                
                # Spawn boss every 5 waves
                if wave % 5 == 0 and len([e for e in enemies if e.enemy_type == "boss"]) == 0:
                    enemies.append(Enemy(WIDTH // 2, 50, "boss", wave))
        
        # Update enemies
        for enemy in enemies[:]:
            enemy.update(player)
            
            if enemy.fire_timer <= 0 and not game_over and not game_won:
                # Enemy fires
                proj = Projectile(enemy.x, enemy.y, player.x, damage=10, is_player=False)
                projectiles.append(proj)
                enemy.fire_timer = enemy.fire_rate
            
            if enemy.is_offscreen():
                enemies.remove(enemy)
        
        # Player attacks
        if player.attacking and player.attack_cooldown == 0:
            attack_area = player.get_attack_area()
            for enemy in enemies[:]:
                if attack_area.collidepoint(enemy.x, enemy.y):
                    damage = 25 * (1 + player.combo * 0.1)
                    enemy.take_damage(damage)
                    
                    # Create particles
                    for _ in range(6):
                        angle = random.uniform(0, 2 * math.pi)
                        speed = random.uniform(2, 5)
                        particles.append(Particle(
                            enemy.x, enemy.y, RED,
                            math.cos(angle) * speed,
                            math.sin(angle) * speed
                        ))
                    
                    player.combo += 1
                    combo_timer = 30
                    
                    if enemy.is_dead():
                        score += 100 + wave * 10
                        
                        # Chance for power-up drop
                        if random.random() < 0.2:
                            power_type = random.choice(["health", "shield"])
                            powerups.append(PowerUp(enemy.x, enemy.y, power_type))
                        
                        enemies.remove(enemy)
            
            player.attack_cooldown = 20
        
        # Update projectiles
        for projectile in projectiles[:]:
            projectile.update()
            
            if projectile.is_offscreen():
                projectiles.remove(projectile)
                continue
            
            # Check collision with player
            if not projectile.is_player:
                dist = math.sqrt((projectile.x - player.x)**2 + (projectile.y - player.y)**2)
                if dist < player.width + projectile.radius:
                    player.take_damage(projectile.damage)
                    projectiles.remove(projectile)
                    
                    # Damage particles
                    for _ in range(5):
                        angle = random.uniform(0, 2 * math.pi)
                        particles.append(Particle(
                            player.x, player.y, ORANGE,
                            math.cos(angle) * 3,
                            math.sin(angle) * 3
                        ))
                    continue
            
            # Check collision with enemies
            if projectile.is_player:
                for enemy in enemies[:]:
                    dist = math.sqrt((projectile.x - enemy.x)**2 + (projectile.y - enemy.y)**2)
                    if dist < enemy.radius + projectile.radius:
                        enemy.take_damage(projectile.damage)
                        if projectile in projectiles:
                            projectiles.remove(projectile)
                        
                        if enemy.is_dead():
                            score += 50 + wave * 5
                            enemies.remove(enemy)
                        break
        
        # Update power-ups
        for powerup in powerups[:]:
            powerup.update()
            
            if powerup.is_offscreen():
                powerups.remove(powerup)
                continue
            
            # Check collision with player
            dist = math.sqrt((powerup.x - player.x)**2 + (powerup.y - player.y)**2)
            if dist < player.width + powerup.radius:
                if powerup.power_type == "health":
                    player.health = min(player.max_health, player.health + 30)
                elif powerup.power_type == "shield":
                    player.shield = player.max_shield
                score += 25
                powerups.remove(powerup)
        
        # Update combo timer
        if combo_timer > 0:
            combo_timer -= 1
        else:
            player.combo = 0
        
        # Update particles
        for particle in particles[:]:
            particle.update()
            if particle.life <= 0:
                particles.remove(particle)
        
        # Check win/lose conditions
        if player.health <= 0:
            game_over = True
        
        if len(enemies) == 0 and enemy_spawned > spawn_rate and wave >= 10:
            game_won = True
        
        # Increase wave difficulty
        if len(enemies) == 0 and not game_over and not game_won:
            wave += 1
            spawn_rate = max(40, 100 - wave * 5)
        
        # Draw everything
        screen.fill(BLACK)
        
        # Draw game area border
        pygame.draw.rect(screen, WHITE, (0, 0, WIDTH - 210, HEIGHT), 3)
        
        # Draw all objects
        player.draw(screen)
        for enemy in enemies:
            enemy.draw(screen)
        for projectile in projectiles:
            projectile.draw(screen)
        for powerup in powerups:
            powerup.draw(screen)
        for particle in particles:
            particle.draw(screen)
        
        # Draw camera feed
        if frame_pygame:
            screen.blit(frame_pygame, camera_display_rect)
            pygame.draw.rect(screen, CYAN, camera_display_rect, 2)
            gesture_text = font_small.render(f"Gesture: {hand_gesture}", True, GREEN) if hand_gesture else None
            if gesture_text:
                screen.blit(gesture_text, (WIDTH - 200, camera_display_rect.y + camera_display_rect.height + 5))
        else:
            kb_text = font_small.render("⌨️ Keyboard", True, YELLOW)
            screen.blit(kb_text, (WIDTH - 200, camera_display_rect.y + 60))
            pygame.draw.rect(screen, YELLOW, camera_display_rect, 2)
        
        # Draw UI Panel
        ui_y = 20
        score_text = font_medium.render(f"Score: {score}", True, YELLOW)
        wave_text = font_medium.render(f"Wave: {wave}", True, CYAN)
        combo_text = font_medium.render(f"Combo: {player.combo}x", True, LIME if player.combo > 0 else WHITE)
        
        screen.blit(score_text, (WIDTH - 200, ui_y))
        screen.blit(wave_text, (WIDTH - 200, ui_y + 50))
        screen.blit(combo_text, (WIDTH - 200, ui_y + 100))
        
        # Draw health bars
        health_bar_y = ui_y + 160
        health_label = font_small.render("HP:", True, WHITE)
        screen.blit(health_label, (WIDTH - 200, health_bar_y))
        pygame.draw.rect(screen, RED, (WIDTH - 150, health_bar_y + 5, 120, 15))
        pygame.draw.rect(screen, LIME, (WIDTH - 150, health_bar_y + 5, 120 * player.health // player.max_health, 15))
        pygame.draw.rect(screen, WHITE, (WIDTH - 150, health_bar_y + 5, 120, 15), 1)
        
        # Draw shield bar
        shield_bar_y = health_bar_y + 25
        shield_label = font_small.render("Shield:", True, WHITE)
        screen.blit(shield_label, (WIDTH - 200, shield_bar_y))
        pygame.draw.rect(screen, BLUE, (WIDTH - 150, shield_bar_y + 5, 120, 12))
        if player.shield > 0:
            pygame.draw.rect(screen, CYAN, (WIDTH - 150, shield_bar_y + 5, 120 * player.shield // player.max_shield, 12))
        pygame.draw.rect(screen, WHITE, (WIDTH - 150, shield_bar_y + 5, 120, 12), 1)
        
        # Draw controls
        controls_y = HEIGHT - 150
        ctrls = [
            "🖐️ HAND: Move/Attack",
            "☛ Fist = Attack",
            "✋ Open = Shield",
            f"← → = Move",
            "SPACE = Restart (Game Over)"
        ]
        for i, ctrl in enumerate(ctrls):
            ctrl_text = font_tiny.render(ctrl, True, WHITE)
            screen.blit(ctrl_text, (WIDTH - 200, controls_y + i * 25))
        
        # Draw game over/won screen
        if game_over or game_won:
            overlay = pygame.Surface((WIDTH - 210, HEIGHT))
            overlay.set_alpha(220)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            title = "VICTORY! 🎉" if game_won else "GAME OVER! 💀"
            title_text = font_large.render(title, True, YELLOW if game_won else RED)
            final_score = font_medium.render(f"Final Score: {score}", True, YELLOW)
            wave_info = font_medium.render(f"Waves Survived: {wave}", True, CYAN)
            restart_text = font_medium.render("Press SPACE to Restart", True, WHITE)
            
            screen.blit(title_text, (WIDTH // 2 - title_text.get_width() // 2 - 110, HEIGHT // 2 - 100))
            screen.blit(final_score, (WIDTH // 2 - final_score.get_width() // 2 - 110, HEIGHT // 2))
            screen.blit(wave_info, (WIDTH // 2 - wave_info.get_width() // 2 - 110, HEIGHT // 2 + 50))
            screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2 - 110, HEIGHT // 2 + 120))
        
        pygame.display.flip()
    
    if cap:
        cap.release()
    pygame.quit()

# Run game
if __name__ == "__main__":
    print("🎮 Hand Gesture Game Starting...")
    print("📸 Mode: " + ("Hand Gesture" if camera_available else "Keyboard"))
    print("🎯 Survive waves of enemies!")
    print("🎮 Controls: Move paddle left/right, attack enemies!")
    run_game()
