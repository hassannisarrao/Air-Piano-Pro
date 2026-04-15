import cv2
import mediapipe as mp
import pygame
import numpy as np

# --- 1. Professional Audio Setup ---
pygame.mixer.pre_init(44100, -16, 2, 512) # Low latency audio
pygame.mixer.init()
pygame.mixer.set_num_channels(16) # Allows multiple notes to play at once (Chords)

try:
    # Use a dictionary to store sounds
    sounds = {note: pygame.mixer.Sound(f'sounds/{note}.wav') for note in ['C', 'D', 'E', 'F', 'G', 'A', 'B']}
    for s in sounds.values(): s.set_volume(0.6)
except Exception as e:
    print(f"Audio Error: {e}. Ensure .wav files are in the 'sounds' folder.")
    exit()

# --- 2. Advanced Mediapipe Setup ---
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(static_image_mode=False, max_num_hands=2, min_detection_confidence=0.8)
mp_draw = mp.solutions.drawing_utils

# --- 3. Aesthetic UI Configuration ---
# Neon Color Palette
COLOR_WHITE = (255, 255, 255)
COLOR_GLOW = (0, 255, 127)  # Spring Green Neon
COLOR_TEXT = (40, 40, 40)
COLOR_FINGER = (255, 0, 255) # Magenta glow

# Professional Key Layout (Centered and Styled)
keys = []
notes = ['C', 'D', 'E', 'F', 'G', 'A', 'B']
start_x = 150
key_w, key_h = 120, 280

for i, note in enumerate(notes):
    keys.append({
        'rect': [start_x + (i * 135), 350, key_w, key_h],
        'note': note,
        'active': False,
        'color': COLOR_WHITE
    })

# --- 4. Main Application Loop ---
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

print("🚀 Air Piano Pro is Live. Press 'Q' to exit.")

while cap.isOpened():
    success, frame = cap.read()
    if not success: break

    frame = cv2.flip(frame, 1)
    h_img, w_img, _ = frame.shape
    
    # AI Processing
    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    # UI Overlay (Glassmorphism Effect)
    overlay = frame.copy()
    
    # Draw Interface Header
    cv2.rectangle(overlay, (0, 0), (w_img, 80), (20, 20, 20), -1)
    cv2.putText(overlay, "AIR PIANO PRO | HASSAN NISAR EDITION", (420, 50), 
                cv2.FONT_HERSHEY_DUPLEX, 1, COLOR_WHITE, 2)

    # Handle Fingertip Interactions
    fingertips = []
    if results.multi_hand_landmarks:
        for hand_lms in results.multi_hand_landmarks:
            # Track Index (8) and Middle (12) tips
            for id in [8, 12]:
                lm = hand_lms.landmark[id]
                cx, cy = int(lm.x * w_img), int(lm.y * h_img)
                fingertips.append((cx, cy))
                
                # Draw high-tech finger tracker
                cv2.circle(frame, (cx, cy), 12, COLOR_FINGER, cv2.FILLED)
                cv2.circle(frame, (cx, cy), 18, COLOR_FINGER, 2)

    # Draw Keys and Logic
    for key in keys:
        kx, ky, kw, kh = key['rect']
        key_triggered = False
        
        # Check collision with "Trigger Zone" (Top 20% of the key)
        for fx, fy in fingertips:
            if kx < fx < kx + kw and ky < fy < ky + kh:
                key_triggered = True
                if not key['active']:
                    sounds[key['note']].play()
                    key['active'] = True
        
        if not key_triggered:
            key['active'] = False

        # Visual Styling
        current_color = COLOR_GLOW if key['active'] else COLOR_WHITE
        alpha = 0.8 if key['active'] else 0.4
        
        # Draw Key with Glass effect
        cv2.rectangle(overlay, (kx, ky), (kx + kw, ky + kh), current_color, -1)
        cv2.rectangle(overlay, (kx, ky), (kx + kw, ky + kh), (255, 255, 255), 3)
        
        # Add Note Label
        cv2.putText(overlay, key['note'], (kx + 40, ky + kh - 40), 
                    cv2.FONT_HERSHEY_DUPLEX, 1.5, COLOR_TEXT, 2)

    # Final Image Blending
    frame = cv2.addWeighted(overlay, 0.5, frame, 0.5, 0)

    cv2.imshow("Air Piano Pro", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'): break

cap.release()
cv2.destroyAllWindows()