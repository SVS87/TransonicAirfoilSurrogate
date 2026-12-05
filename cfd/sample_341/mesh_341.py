import gmsh
import numpy as np

xy = np.loadtxt("airfoil_coordinates.csv", delimiter=",", skiprows=1)
chord = np.ptp(xy[:, 0])
if not np.isclose(chord, 1.0, atol=0.01):
    raise ValueError(f"Expected unit-chord coordinates; found chord {chord:.6g}")

# Remove repeated adjacent points. If the two trailing-edge endpoints
# coincide, use one Gmsh point for both.
xy = xy[np.r_[True, np.linalg.norm(np.diff(xy, axis=0), axis=1) > 1e-10]]
closed_te = np.linalg.norm(xy[0] - xy[-1]) < 1e-8
if closed_te:
    xy = xy[:-1]

nose = int(np.argmin(xy[:, 0]))
if not (0 < nose < len(xy) - 1 and min(xy[0, 0], xy[-1, 0]) > 0.98):
    raise ValueError("Expected contour order: trailing edge, nose, trailing edge.")

gmsh.initialize()
gmsh.model.add("sample_341")
geo = gmsh.model.geo

points = [geo.addPoint(float(x), float(z), 0, 0.004) for x, z in xy]
side_a = geo.addSpline(points[:nose + 1])
side_b = geo.addSpline(points[nose:] + ([points[0]] if closed_te else []))
wall = [side_a, side_b]
if not closed_te:
    wall.append(geo.addLine(points[-1], points[0]))
airfoil_loop = geo.addCurveLoop(wall)

corners = [geo.addPoint(x, y, 0, 1.0)
           for x, y in [(-20, -20), (21, -20), (21, 20), (-20, 20)]]
outer = [geo.addLine(corners[i], corners[(i + 1) % 4]) for i in range(4)]
domain = geo.addPlaneSurface([geo.addCurveLoop(outer), airfoil_loop])
geo.synchronize()

for dim, entities, name in [(1, wall, "airfoil"), (1, outer, "farfield"),
                            (2, [domain], "fluid")]:
    tag = gmsh.model.addPhysicalGroup(dim, entities)
    gmsh.model.setPhysicalName(dim, tag, name)

field = gmsh.model.mesh.field
layer = field.add("BoundaryLayer")
field.setNumbers(layer, "CurvesList", wall)
field.setNumber(layer, "Size", 1e-5)
field.setNumber(layer, "Ratio", 1.18)
field.setNumber(layer, "Thickness", 0.008)
field.setNumber(layer, "Quads", 1)
if closed_te:
    field.setNumbers(layer, "FanPointsList", [points[0]])
field.setAsBoundaryLayer(layer)

gmsh.option.setNumber("Mesh.Algorithm", 6)
gmsh.model.mesh.generate(2)
gmsh.write("sample_341.su2")
gmsh.finalize()
