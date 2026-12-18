import os
import subprocess
import time

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

NOTES = "CDEFG"
#red, orange, yellow, green, sky blue
COLORS = [(0, 0, 255), (0, 140, 255), (0, 255, 255), (0, 200, 0), (235, 206, 135)]


def load_obj(path):
    """
    Loads the bell geometry from the OBJ file.
    Returns the 3D vertex coordinates and the faces as lists of vertex indices.
    """
    verts, faces = [], []
    with open(path) as f:
        for line in f:
            parts = line.split()
            if not parts:
                continue
            if parts[0] == "v":
                verts.append([float(n) for n in parts[1:4]])
            elif parts[0] == "f":
                #faces are like "12/5/3", only need the first number
                faces.append([int(p.split("/")[0]) - 1 for p in parts[1:]])
    return np.array(verts), faces


def render_bell(verts, faces, color, width):
    """
    Takes in the bell geometry, color (BGR), and desired width in pixels.
    Renders the 3D bell with shading into a transparent 2D image.
    The image is rendered once and rotated later to animate the bell.
    """
    #tilt it 15 degrees towards the camera so it looks 3d
    t = np.radians(15)
    tilt = np.array([[1, 0, 0],
                     [0, np.cos(t), np.sin(t)],
                     [0, -np.sin(t), np.cos(t)]])
    verts = verts @ tilt

    #flatten to 2d and scale to width
    pts = verts[:, :2] - verts[:, :2].min(axis=0)
    pts *= width / np.ptp(verts[:, 0])
    pts[:, 1] = pts[:, 1].max() - pts[:, 1]    #image y goes down

    h = int(pts[:, 1].max()) + 1
    img = np.zeros((h, int(width) + 1, 4), np.uint8)

    light = np.array([-0.4, 0.5, 0.77])

    #draw back faces first so the front covers them
    for face in sorted(faces, key=lambda face: verts[face, 2].mean()):
        a, b, c = verts[face[:3]]
        normal = np.cross(b - a, c - a)
        brightness = 0.35 + 0.65 * abs(normal @ light) / (np.linalg.norm(normal) + 1e-9)
        shade = [ch * brightness for ch in color]
        cv2.fillPoly(img, [pts[face].astype(np.int32)], shade + [255])
    return img


class Bells:
    def __init__(self, screen_w, screen_h):
        """
        Takes in the screen width and height in pixels.
        Creates five colored bells, evenly spaced across the screen,
        and initializes their pivot positions and swinging motion.
        """
        section_w = screen_w / 5
        verts, faces = load_obj(os.path.join(HERE, "assets", "raw", "obj_bell.obj"))
        self.images = [render_bell(verts, faces, color, section_w * 0.8) for color in COLORS]

        #where each bell hangs from (top middle of the bell)
        self.pivots = []
        for i, img in enumerate(self.images):
            self.pivots.append((section_w * (i + 0.5), (screen_h - img.shape[0]) / 2))

        self.angle = np.zeros(5)
        self.speed = np.zeros(5)
        self.last_time = time.time()

    def strike(self, i):
        """
        Takes in the index (0-4) of the bell to strike.
        Gives the bell a push to make it swing and plays its corresponding sound.
        """
        #push it left or right randomly
        self.speed[i] += np.random.choice([-1, 1]) * 0.9
        sound = os.path.join(HERE, "assets", "bell_sounds", f"bell_{NOTES[i]}.wav")
        subprocess.Popen(["afplay", sound])

    def draw(self, frame):
        """
        Updates the swinging motion of each bell using a damped pendulum model.
        Draws the strings and rotated bell images directly onto the camera frame.
        """
        now = time.time()
        dt = min(now - self.last_time, 0.05)    #don't let a laggy frame make it jump
        self.last_time = now

        #pendulum
        self.speed += (-20 * np.sin(self.angle) - 0.8 * self.speed) * dt
        self.angle += self.speed * dt

        for img, (px, py), angle in zip(self.images, self.pivots, self.angle):
            #string
            cv2.line(frame, (int(px), 0), (int(px), int(py)), (90, 90, 90), 2)

            #only use the area around the bell, full screen was too slow
            r = img.shape[0]
            x0, y0 = max(0, int(px) - r), max(0, int(py) - r)
            area = frame[y0:int(py) + r, x0:int(px) + r]

            #rotate around the top of the bell and move it to the pivot
            top = (img.shape[1] / 2, 0)
            M = cv2.getRotationMatrix2D(top, np.degrees(angle), 1)
            M[:, 2] += (px - x0 - top[0], py - y0)
            rotated = cv2.warpAffine(img, M, area.shape[1::-1])

            #paste only the bell pixels, not the transparent part
            np.copyto(area, rotated[..., :3], where=rotated[..., 3:] > 0)
