
import bpy
import math

# =====================================
# HARrier STYLE AIRCRAFT 3D MODEL
# Blender 5.2
# =====================================

# Clear scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# Materials
def material(name, color, metallic=0.0, roughness=0.5):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.metallic = metallic
    mat.roughness = roughness
    return mat

body_mat = material("Aircraft Grey", (0.36, 0.38, 0.40))
glass_mat = material("Cockpit Glass", (0.025, 0.12, 0.19), 0.6, 0.2)
dark_mat = material("Engine Dark", (0.08, 0.09, 0.10), 0.4)
metal_mat = material("Metal Details", (0.22, 0.24, 0.26), 0.7)

# Smooth shading
def smooth(obj):
    if obj.type == 'MESH':
        for p in obj.data.polygons:
            p.use_smooth = True
    return obj

# UV Sphere
def sphere(name, location, scale, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=24, ring_count=16, location=location
    )
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    return smooth(obj)

# Cylinder
def cylinder(name, location, radius, depth, mat, rotation=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32,
        radius=radius,
        depth=depth,
        location=location,
        rotation=rotation
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    return smooth(obj)

# Create fuselage from elliptical rings
def create_fuselage():
    rings = [
        (-4.5, 0.08, 0.10),
        (-3.8, 0.24, 0.28),
        (-2.5, 0.43, 0.45),
        (-1.0, 0.55, 0.52),
        ( 1.0, 0.57, 0.50),
        ( 2.5, 0.40, 0.40),
        ( 3.8, 0.22, 0.25),
        ( 4.5, 0.10, 0.13)
    ]

    vertices = []
    faces = []
    segments = 24

    for y, width, height in rings:
        for i in range(segments):
            angle = 2 * math.pi * i / segments
            x = width * math.cos(angle)
            z = height * math.sin(angle)
            vertices.append((x, y, z + 0.2))

    for j in range(len(rings)-1):
        for i in range(segments):
            a = j * segments + i
            b = j * segments + (i+1) % segments
            c = (j+1) * segments + (i+1) % segments
            d = (j+1) * segments + i
            faces.append((a, b, c, d))

    faces.append(tuple(range(segments-1, -1, -1)))
    faces.append(tuple((len(rings)-1)*segments+i
                       for i in range(segments)))

    mesh = bpy.data.meshes.new("FuselageMesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.materials.append(body_mat)

    obj = bpy.data.objects.new("Main Fuselage", mesh)
    bpy.context.collection.objects.link(obj)
    smooth(obj)

    return obj

# Create swept wings
def create_wing(name, side):
    points = [
        (0.35, -1.1),
        (4.8, 0.0),
        (4.8, 0.55),
        (1.0, 1.2)
    ]

    vertices = []

    for z in [0.12, 0.32]:
        for x, y in points:
            vertices.append((x*side, y, z))

    faces = [
        (0, 1, 2, 3),
        (4, 7, 6, 5),
        (0, 4, 5, 1),
        (1, 5, 6, 2),
        (2, 6, 7, 3),
        (3, 7, 4, 0)
    ]

    mesh = bpy.data.meshes.new(name + "Mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.materials.append(body_mat)

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)

    bevel = obj.modifiers.new("Wing Smooth Edges", 'BEVEL')
    bevel.width = 0.08
    bevel.segments = 3

    obj.modifiers.new("Weighted Normals", 'WEIGHTED_NORMAL')
    return obj

# Horizontal tail wings
def create_tail(side):
    obj = sphere(
        "Tail Stabilizer",
        (side * 1.35, 3.45, 0.28),
        (1.35, 0.30, 0.09),
        body_mat
    )
    return obj

# Vertical tail
def create_vertical_fin():
    vertices = [
        (-0.12, 2.6, 0.35),
        ( 0.12, 2.6, 0.35),
        ( 0.10, 4.1, 0.35),
        (-0.10, 4.1, 0.35),
        (-0.12, 3.0, 2.0),
        ( 0.12, 3.0, 2.0),
        ( 0.08, 4.1, 0.7),
        (-0.08, 4.1, 0.7)
    ]

    faces = [
        (0,1,5,4),
        (1,2,6,5),
        (2,3,7,6),
        (3,0,4,7),
        (4,5,6,7),
        (0,3,2,1)
    ]

    mesh = bpy.data.meshes.new("VerticalFinMesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.materials.append(body_mat)

    obj = bpy.data.objects.new("Vertical Tail Fin", mesh)
    bpy.context.collection.objects.link(obj)

    bevel = obj.modifiers.new("Fin Bevel", 'BEVEL')
    bevel.width = 0.04
    bevel.segments = 2

# Engine section
def create_engines():
    for side in [-1, 1]:
        sphere(
            "Engine Side Detail",
            (side*0.62, 0.65, -0.15),
            (0.25, 1.3, 0.28),
            metal_mat
        )

        cylinder(
            "Engine Nozzle",
            (side*0.62, 1.85, -0.15),
            0.22,
            0.35,
            dark_mat,
            rotation=(math.pi/2, 0, 0)
        )

# Cockpit
def create_cockpit():
    sphere(
        "Cockpit Canopy",
        (0, -2.45, 0.63),
        (0.34, 0.90, 0.35),
        glass_mat
    )

    # Cockpit frame
    cylinder(
        "Cockpit Frame",
        (0, -1.7, 0.55),
        0.025,
        0.65,
        metal_mat
    )

# Air intakes
def create_intakes():
    for side in [-1, 1]:
        sphere(
            "Air Intake",
            (side*0.53, -0.45, 0.05),
            (0.20, 0.48, 0.35),
            dark_mat
        )

# Landing gear
def create_landing_gear():
    for side in [-1, 1]:
        cylinder(
            "Main Landing Gear",
            (side*0.75, 0.0, -0.75),
            0.045,
            0.85,
            metal_mat
        )

        for y in [-0.1, 0.1]:
            cylinder(
                "Landing Wheel",
                (side*0.75, y, -1.15),
                0.19,
                0.12,
                dark_mat,
                rotation=(math.pi/2, 0, 0)
            )

    cylinder(
        "Front Landing Gear",
        (0, -3.1, -0.55),
        0.04,
        0.65,
        metal_mat
    )

    cylinder(
        "Front Wheel",
        (0, -3.1, -0.9),
        0.13,
        0.10,
        dark_mat,
        rotation=(math.pi/2, 0, 0)
    )

# =====================================
# BUILD AIRCRAFT
# =====================================

create_fuselage()

create_wing("Left Main Wing", -1)
create_wing("Right Main Wing", 1)

create_tail(-1)
create_tail(1)

create_vertical_fin()
create_engines()
create_cockpit()
create_intakes()
create_landing_gear()

# Ground origin
bpy.context.scene.cursor.location = (0,0,0)

# Set viewport
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        area.spaces.active.region_3d.view_distance = 13

print("Aircraft 3D Model Created Successfully!")
