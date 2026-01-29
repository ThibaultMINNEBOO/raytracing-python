import math
from typing import Self

class Vector3d:
    def __init__(self, x: float, y: float, z: float):
        self.x = x
        self.y = y
        self.z = z

    def add(self, other: Self):
        return Vector3d(self.x + other.x, self.y + other.y, self.z + other.z)
    
    def sub(self, other: Self):
        return Vector3d(self.x - other.x, self.y - other.y, self.z - other.z)
    
    def mul(self, scalar: float):
        return Vector3d(self.x * scalar, self.y * scalar, self.z * scalar)
    
    def dot(self, other: Self):
        return self.x * other.x + self.y * other.y + self.z * other.z
    
    def length(self):
        return math.sqrt(self.dot(self))
    
    def normalize(self):
        return self.mul(1 / self.length())
    
    def __repr__(self):
        return f"Vector3d(x={self.x}, y={self.y}, z={self.z})"
    
class Ray:
    def __init__(self, origin: Vector3d, direction: Vector3d):
        self.origin = origin
        self.direction = direction.normalize()

    def at(self, target: float):
        return self.origin.add(self.direction.mul(target))
    
    def __repr__(self):
        return f"Ray(origin={self.origin}, direction={self.direction})"
    
class Sphere:
    def __init__(self, center: Vector3d, radius: float):
        self.center = center
        self.radius = radius
    
    def intersect(self, ray: Ray):
        origin_to_center = ray.origin.sub(self.center)
        direction = ray.direction

        a = direction.dot(direction) # Should be 1 since direction is normalized
        b = 2 * origin_to_center.dot(direction)
        c = origin_to_center.dot(origin_to_center) - self.radius * self.radius

        discriminant = b * b - 4 * a * c # b² - 4ac

        if discriminant < 0:
            return None
        
        t1 = (-b - math.sqrt(discriminant)) / (2 * a)
        t2 = (-b + math.sqrt(discriminant)) / (2 * a)

        tNearest = min(t1, t2)

        return tNearest if tNearest >= 0 else None
    
    def normal(self, point: Vector3d):
        return point.sub(self.center).normalize()
    
    def __repr__(self):
        return f"Sphere(center={self.center}, radius={self.radius})"
    
class Scene:
    def __init__(self, objects: list, lightDirection: Vector3d):
        self.objects = objects
        self.lightDirection = lightDirection.normalize()

    def trace(self, ray: Ray):
        nearest_t = math.inf
        nearest_object = None

        for obj in self.objects:
            t = obj.intersect(ray)

            if t is not None and t < nearest_t:
                nearest_t = t
                nearest_object = obj
        
        if nearest_object is not None:
            hit_point = ray.at(nearest_t)
            normal = nearest_object.normal(hit_point)
            intensity = max(0, normal.dot(self.lightDirection))

            return round(intensity * 255)  # Scale intensity to [0, 255]
        
        return 0 # No intersection, return black (0 intensity)
    
width, height = 300, 300
camera = Vector3d(0, 0, 0)
light = Vector3d(-1, 1, 1)
sphere = Sphere(Vector3d(0, 0, -3), 1)
sphere2 = Sphere(Vector3d(1, 0, -3), 1)
scene = Scene([sphere], light)
aspect_ratio = width / height

image = []

fov = math.pi / 3

for j in range(height):
    row = []
    for i in range(width):
        x = (2 * (i + 0.5)/width - 1) * math.tan(fov / 2) * aspect_ratio
        y = -(2 * (j + 0.5)/height - 1) * math.tan(fov / 2)
        direction = Vector3d(x, y, -1).normalize()
        ray = Ray(camera, direction)
        color = scene.trace(ray)
        row.append(color)
    image.append(row)

with open("output.ppm", "w") as f:
    f.write(f"P3\n{width} {height}\n255\n")
    for row in image:
        f.write(" ".join(str(p) for p in row) + "\n")

print("Rendering complete. Output saved to output.ppm")