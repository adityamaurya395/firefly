import cv2
import numpy as np
import heapq
import os

def generate_sample_floorplan(path="floorplan.png"):
    """Generates a default 80x80 floorplan with some walls."""
    if os.path.exists(path):
        return
    img = np.ones((80, 80), dtype=np.uint8) * 255
    # Draw some walls (black)
    img[10:70, 40:45] = 0
    img[40:45, 10:40] = 0
    img[30:35, 45:70] = 0
    cv2.imwrite(path, img)

def image_to_grid(image_path, size=80):
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise ValueError("Could not load image")
    img = cv2.resize(img, (size, size))
    _, binary = cv2.threshold(img, 127, 255, cv2.THRESH_BINARY)
    grid = np.where(binary == 255, 0, 1)
    return grid.tolist()

def heuristic(a, b):
    return abs(a[0]-b[0]) + abs(a[1]-b[1])

def astar(grid, start, goal):
    rows = len(grid)
    cols = len(grid[0])

    open_set = []
    heapq.heappush(open_set, (0, start))
    came_from = {}
    g_score = {start: 0}

    directions = [(0,1),(1,0),(0,-1),(-1,0)]

    while open_set:
        _, current = heapq.heappop(open_set)

        if current == goal:
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            path.append(start)
            return path[::-1]

        for dx, dy in directions:
            nx = current[0] + dx
            ny = current[1] + dy

            if not (0 <= nx < rows and 0 <= ny < cols):
                continue
            if grid[nx][ny] == 1:
                continue

            neighbor = (nx, ny)
            tentative = g_score[current] + 1

            if neighbor not in g_score or tentative < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = tentative
                f = tentative + heuristic(neighbor, goal)
                heapq.heappush(open_set, (f, neighbor))

    return None

from PIL import Image

def get_navigation_map(current_pos=(10, 10), exit_pos=(70, 70), path_str="floorplan.png"):
    """Returns PIL Image string ready for CTkImage and the calculated path."""
    generate_sample_floorplan(path_str)
    grid = image_to_grid(path_str)
    
    path = astar(grid, current_pos, exit_pos)
    
    img = cv2.imread(path_str, cv2.IMREAD_COLOR)
    img = cv2.resize(img, (80, 80))
    
    # Draw path trace (Cyan/Yellow in BGR)
    if path:
        for p in path:
            img[p[0], p[1]] = (0, 200, 255) 
            
    # Draw actor markers
    img[current_pos[0], current_pos[1]] = (0, 0, 255) # Red (Current)
    img[exit_pos[0], exit_pos[1]] = (0, 255, 0) # Green (Exit)
            
    # Scale up using nearest-neighbor for a clean, pixelated 'digital map' aesthetic
    img_large = cv2.resize(img, (280, 280), interpolation=cv2.INTER_NEAREST)
    
    # Convert OpenCV BGR to Pillow RGB
    img_rgb = cv2.cvtColor(img_large, cv2.COLOR_BGR2RGB)
    pil_image = Image.fromarray(img_rgb)
    
    return pil_image, path
