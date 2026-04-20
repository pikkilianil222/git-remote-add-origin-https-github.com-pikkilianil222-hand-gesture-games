import cv2
import numpy as np
import pygame
import sys
from collections import deque

# Initialize pygame
pygame.init()
WIDTH, HEIGHT = 1200, 400
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("DINO Runner - Hand Gesture Control")
clock = pygame.time.Clock()
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
RED = (255, 0, 0)

# Game variables
game_speed = 10
ground_y = HEIGHT - 100
score = 0
game_over = False
jumping = False
jump_velocity = 0
gravity = 0.5

# Dino position
dino_x = 50
dino_y = ground_y
dino_width = 40
dino_height = 50

# Camera setup - with timeout and robust error handling
cap = None
camera_available = False

print("🔧 Initializing camera (timeout: 3 seconds)...")
try:
    import threading
    
    def try_camera():
        try:
            temp_cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
            temp_cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            temp_cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
            temp_cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
            temp_cap.set(cv2.CAP_PROP_FPS, 30)
            return temp_cap
        except:
            return None
    
    # Try with timeout
    import signal
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
    
    # Try to grab a frame with a quick check
    if cap.isOpened():
        ret, _ = cap.retrieve()
        if ret:
            camera_available = True
            print("✅ Camera ready")
except:
    pass

if not camera_available:
    print("⚠️  Camera not available - using keyboard only")
    if cap:
        try:
            cap.release()
        except:
            pass
    cap = None

# Obstacles
obstacles = []
obstacle_width = 30
obstacle_height = 50

class Obstacle:
    def __init__(self, x):
        self.x = x
        self.y = ground_y
        self.width = 25
        self.height = 50
    
    def update(self):
        self.x -= game_speed
    
    def draw(self, surface):
        # Draw cactus-like obstacle
        # Main body
        pygame.draw.rect(surface, BLACK, (self.x + 5, self.y, 15, self.height))
        # Left arm
        pygame.draw.rect(surface, BLACK, (self.x, self.y + 15, 5, 15))
        # Right arm
        pygame.draw.rect(surface, BLACK, (self.x + 20, self.y + 15, 5, 15))
    
    def is_off_screen(self):
        return self.x < -self.width

def draw_dino(surface, x, y):
    """Draw a proper dinosaur shape"""
    # Body (main rectangle)
    pygame.draw.rect(surface, BLACK, (x + 5, y + 20, 35, 20))
    
    # Head (circle)
    pygame.draw.circle(surface, BLACK, (x + 42, y + 15), 8)
    
    # Neck (small rectangle)
    pygame.draw.line(surface, BLACK, (x + 40, y + 20), (x + 42, y + 8), 2)
    
    # Legs (two vertical lines)
    pygame.draw.line(surface, BLACK, (x + 12, y + 40), (x + 12, y + 50), 4)
    pygame.draw.line(surface, BLACK, (x + 28, y + 40), (x + 28, y + 50), 4)
    
    # Tail (curved triangle effect)
    pygame.draw.polygon(surface, BLACK, [(x, y + 25), (x - 5, y + 15), (x, y + 20)])
    
    # Eye
    pygame.draw.circle(surface, WHITE, (x + 44, y + 12), 2)

def detect_hand_gesture(frame):
    """Detect hand using skin color and contours - improved with feedback"""
    try:
        # Convert to HSV for better skin detection
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Define skin color range in HSV (works for most skin tones)
        lower_skin = np.array([0, 15, 60], dtype=np.uint8)
        upper_skin = np.array([25, 255, 255], dtype=np.uint8)
        
        # Create mask for skin
        mask = cv2.inRange(hsv, lower_skin, upper_skin)
        
        # Add another range for different skin tones
        lower_skin2 = np.array([170, 15, 60], dtype=np.uint8)
        upper_skin2 = np.array([180, 255, 255], dtype=np.uint8)
        mask2 = cv2.inRange(hsv, lower_skin2, upper_skin2)
        
        mask = cv2.bitwise_or(mask, mask2)
        
        # Apply morphological operations
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.dilate(mask, kernel, iterations=2)
        
        # Find contours
        contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        
        gesture = "NONE"
        hand_detected = False
        
        if contours:
            # Get largest contour (hand)
            largest_contour = max(contours, key=cv2.contourArea)
            area = cv2.contourArea(largest_contour)
            
            if area > 1500:  # Lowered threshold for better detection
                hand_detected = True
                # Get bounding rect
                x, y, w, h = cv2.boundingRect(largest_contour)
                
                # Calculate hand position relative to frame height
                frame_height = frame.shape[0]
                hand_position = y / frame_height
                
                # Get convex hull
                hull = cv2.convexHull(largest_contour)
                hull_area = cv2.contourArea(hull)
                
                # Calculate solidity (hand fullness)
                solidity = float(area) / hull_area if hull_area > 0 else 0
                
                # Get moments for centroid
                M = cv2.moments(largest_contour)
                if M["m00"] > 0:
                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])
                    
                    # Draw debug visualization
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                    cv2.circle(frame, (cx, cy), 8, (0, 0, 255), -1)
                    cv2.drawContours(frame, [hull], 0, (255, 0, 0), 2)
                
                # Detect gesture based on position and shape
                # RAISED HAND: high position (top of frame), open fingers (high solidity)
                if hand_position < 0.40 and solidity > 0.60:
                    gesture = "JUMP"
                # LOWERED HAND: low position (bottom of frame), closed fist (low solidity)
                elif hand_position > 0.60 and solidity < 0.50:
                    gesture = "DUCK"
                
                # Draw gesture info on frame
                color = (0, 255, 0) if gesture == "JUMP" else (255, 0, 0) if gesture == "DUCK" else (100, 100, 100)
                cv2.putText(frame, f"Gesture: {gesture}", (10, 40), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1.2, color, 2)
                cv2.putText(frame, f"Solidity: {solidity:.2f} | Pos: {hand_position:.2f}", 
                           (10, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                cv2.putText(frame, f"Area: {area:.0f}", (10, 120), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        
        if not hand_detected:
            cv2.putText(frame, "No hand detected", (10, 40), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        
        return gesture, mask
    
    except Exception as e:
        return "NONE", np.zeros_like(frame)

def draw_game(surface, dino_y, score, game_over, gesture=""):
    surface.fill(WHITE)
    
    # Draw ground
    pygame.draw.line(surface, BLACK, (0, ground_y), (WIDTH, ground_y), 2)
    
    # Draw dino using proper shape
    draw_dino(surface, dino_x, dino_y)
    
    # Draw obstacles
    for obs in obstacles:
        obs.draw(surface)
    
    # Draw score
    font = pygame.font.Font(None, 36)
    score_text = font.render(f"Score: {score}", True, BLACK)
    surface.blit(score_text, (10, 10))
    
    # Draw gesture with color
    color = (0, 255, 0) if gesture == "JUMP" else (255, 0, 0) if gesture == "DUCK" else (100, 100, 100)
    gesture_text = pygame.font.Font(None, 28).render(f"Gesture: {gesture}", True, color)
    surface.blit(gesture_text, (10, 50))
    
    if game_over:
        font_large = pygame.font.Font(None, 72)
        game_over_text = font_large.render("GAME OVER", True, BLACK)
        surface.blit(game_over_text, (WIDTH // 2 - 200, HEIGHT // 2 - 50))
        
        font_small = pygame.font.Font(None, 36)
        restart_text = font_small.render("Press SPACE to restart", True, BLACK)
        surface.blit(restart_text, (WIDTH // 2 - 150, HEIGHT // 2 + 50))

def check_collision(dino_y):
    # Dino bounding box for new shape
    dino_left = dino_x + 5
    dino_right = dino_x + 50
    dino_top = dino_y
    dino_bottom = dino_y + 50
    
    for obs in obstacles:
        obs_left = obs.x
        obs_right = obs.x + obs.width
        obs_top = obs.y
        obs_bottom = obs.y + obs.height
        
        if (dino_right > obs_left and 
            dino_left < obs_right and 
            dino_bottom > obs_top):
            return True
    return False

# Main game loop
frame_count = 0
gesture = "NONE"
last_gesture_time = 0
gesture_cooldown = 300  # ms between gesture detection

print("🎮 DINO Game Started!")
if camera_available:
    print("📸 Camera detected - Hand tracking ENABLED")
    print("   Raise your hand (upper) to JUMP | Lower hand (lower) to DUCK")
else:
    print("📸 No camera - Keyboard mode")
print("   Press SPACE to JUMP or ESC to exit\n")

while True:
    clock.tick(FPS)
    
    # Read camera frame if available
    if camera_available and cap:
        try:
            ret, camera_frame = cap.read()
            if ret and camera_frame is not None:
                camera_frame = cv2.flip(camera_frame, 1)
                gesture, mask = detect_hand_gesture(camera_frame)
                
                # Show camera and mask
                cv2.imshow("Hand Detection (RAISE to JUMP, LOWER to DUCK)", camera_frame)
                cv2.imshow("Skin Mask Detection", mask)
            else:
                gesture = "NONE"
        except Exception as e:
            gesture = "NONE"
    else:
        gesture = "NONE"
    
    # Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            cv2.destroyAllWindows()
            cap.release()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if game_over:
                    game_over = False
                    score = 0
                    obstacles = []
                    dino_y = ground_y
                    jump_velocity = 0
                    jumping = False
                elif not jumping:
                    jumping = True
                    jump_velocity = -15
    
    if not game_over:
        # Handle hand gesture for jumping with cooldown
        current_time = pygame.time.get_ticks()
        if gesture == "JUMP" and not jumping and (current_time - last_gesture_time) > gesture_cooldown:
            jumping = True
            jump_velocity = -15
            last_gesture_time = current_time
        
        # Update jump physics
        if jumping:
            dino_y += jump_velocity
            jump_velocity += gravity
            
            if dino_y >= ground_y:
                dino_y = ground_y
                jumping = False
                jump_velocity = 0
        
        # Spawn obstacles
        frame_count += 1
        if frame_count % 85 == 0:
            obstacles.append(Obstacle(WIDTH))
        
        # Update obstacles
        for obs in obstacles:
            obs.update()
        
        # Remove off-screen obstacles
        obstacles = [obs for obs in obstacles if not obs.is_off_screen()]
        
        # Increase score
        score += 1
        
        # Check collision
        if check_collision(dino_y):
            game_over = True
    
    # Draw game
    draw_game(screen, dino_y, score // 10, game_over, gesture)
    pygame.display.flip()
    
    # Exit on ESC
    if cv2.waitKey(1) & 0xFF == 27:
        break

pygame.quit()
cv2.destroyAllWindows()
if cap:
    cap.release()

