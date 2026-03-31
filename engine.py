import tkinter as tk
import math

class Mini3DEngine:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Minimal 3D Engine")
        self.canvas = tk.Canvas(self.root, width=800, height=600, bg="black")
        self.canvas.pack()
        
        # Camera
        self.x, self.y, self.z = 0, 1, -5
        self.ay = 0  # Yaw angle
        
        # Movement
        self.speed = 0.2
        self.rot_speed = 0.03
        
        # Simple cube vertices (centered at origin)
        self.cube_verts = [
            (-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
            (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)
        ]
        
        # Cube edges (pairs of vertex indices)
        self.edges = [
            (0,1), (1,2), (2,3), (3,0),  # back face
            (4,5), (5,6), (6,7), (7,4),  # front face
            (0,4), (1,5), (2,6), (3,7)   # connecting edges
        ]
        
        # Object positions
        self.objects = [(0, 0, 0), (3, 0, -3), (-3, 1, 2)]
        
        # Key states
        self.keys = {}
        self.bind_keys()
        self.run()

    def bind_keys(self):
        self.root.bind("<KeyPress>", lambda e: self.keys.__setitem__(e.keysym, True))
        self.root.bind("<KeyRelease>", lambda e: self.keys.pop(e.keysym, None))
        self.root.focus_set()

    def update(self):
        """Update camera position based on key presses"""
        if 'w' in self.keys:
            self.z += self.speed * math.cos(self.ay)
            self.x += self.speed * math.sin(self.ay)
        if 's' in self.keys:
            self.z -= self.speed * math.cos(self.ay)
            self.x -= self.speed * math.sin(self.ay)
        if 'q' in self.keys:
            self.ay -= self.rot_speed
        if 'e' in self.keys:
            self.ay += self.rot_speed

    def project(self, x, y, z):
        """Project 3D point to 2D screen coordinates"""
        dx, dy, dz = x - self.x, y - self.y, z - self.z
        
        # Rotate around Y axis
        rx = dx * math.cos(self.ay) - dz * math.sin(self.ay)
        rz = dx * math.sin(self.ay) + dz * math.cos(self.ay)
        
        # Cull points behind camera
        if rz <= 0.1:
            return None
        
        # Perspective projection
        scale = 300 / rz
        screen_x = 400 + int(rx * scale)
        screen_y = 300 - int(dy * scale)
        return screen_x, screen_y

    def render(self):
        """Render all objects"""
        self.canvas.delete("all")
        
        for obj_x, obj_y, obj_z in self.objects:
            # Transform and project all vertices
            projected_verts = []
            for vx, vy, vz in self.cube_verts:
                # Apply object position
                world_x = obj_x + vx
                world_y = obj_y + vy
                world_z = obj_z + vz
                # Project to screen
                p = self.project(world_x, world_y, world_z)
                projected_verts.append(p)
            
            # Draw edges
            for i1, i2 in self.edges:
                p1, p2 = projected_verts[i1], projected_verts[i2]
                if p1 and p2:  # Only draw if both points are visible
                    self.canvas.create_line(p1[0], p1[1], p2[0], p2[1], fill="white")

    def run(self):
        """Main loop"""
        def loop():
            self.update()
            self.render()
            self.root.after(16, loop)  # ~60 FPS
        loop()
        self.root.mainloop()

# Start the engine
if __name__ == "__main__":
    Mini3DEngine()
