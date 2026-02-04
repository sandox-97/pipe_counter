import cv2
import numpy as np
from picamera2 import Picamera2
import time

height = 720
width = 1280

cam = Picamera2()
cam.configure(cam.create_video_configuration(main={"format": 'RGB888', "size": (width, height)}))
cam.start()
time.sleep(2)

print("Adjustable Pipe Counter - Colors Fixed")
print("Press + to increase sensitivity")
print("Press - to decrease sensitivity")
print("Press Q to quit")

fps_start = time.time()
fps_count = 0
fps = 0
param2 = 65

while True:
    frame = cam.capture_array()
    
    frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
    
    fps_count += 1
    if time.time() - fps_start > 1.0:
        fps = fps_count / (time.time() - fps_start)
        fps_count = 0
        fps_start = time.time()
    
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (11, 11), 2)
    
    circles = cv2.HoughCircles(
        blurred,
        cv2.HOUGH_GRADIENT,
        dp=1.5,
        minDist=50,
        param1=120,
        param2=param2,
        minRadius=10,
        maxRadius=75
    )
    
    pipe_count = 0
    
    if circles is not None:
        circles = np.uint16(np.around(circles))
        
        for x, y, r in circles[0, :]:
            pipe_count += 1
            
            cv2.circle(frame, (x, y), r, (0, 255, 0), 3)
            cv2.circle(frame, (x, y), 2, (0, 0, 255), -1)
            
            label = f'PIPE {pipe_count}'
            cv2.putText(frame, label, (x - 30, y - r - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            
            for i in range(8):
                angle = i * 45
                x1 = int(x + r * np.cos(np.radians(angle)))
                y1 = int(y + r * np.sin(np.radians(angle)))
                cv2.circle(frame, (x1, y1), 3, (0, 0, 255), -1)
    
    overlay = frame.copy()
    cv2.rectangle(overlay, (5, 5), (200, 110), (0, 0, 0), -1)
    frame = cv2.addWeighted(overlay, 0.7, frame, 0.3, 0)
    
    cv2.putText(frame, f'FPS: {fps:.0f}', (15, 30), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
    cv2.putText(frame, f'PIPES: {pipe_count}', (15, 60), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
    cv2.putText(frame, f'Sens: {param2}', (15, 90), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
    cv2.imshow('Pipe Detection', frame)
    
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break
    elif key == ord('+') or key == ord('='):
        param2 = max(20, param2 - 5)
        print(f"Sensitivity increased: {param2}")
    elif key == ord('-') or key == ord('_'):
        param2 = min(100, param2 + 5)
        print(f"Sensitivity decreased: {param2}")

cam.stop()
cv2.destroyAllWindows()
