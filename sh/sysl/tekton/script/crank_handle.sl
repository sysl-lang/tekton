// A crank for a shaft with a flat on it. Its arm and its grip are hulls: a skin pulled tight round two rounds, so that the arm
// narrows evenly from the hub to the grip, and the grip swells towards its end.
val reach = param("reach", 60, { min: 30, max: 150, step: 1, label: "Length of the arm" })
val shaft = param("shaft", 8, { min: 4, max: 16, step: 0.1, label: "Shaft" })
val fit = param("fit", 0.2, { min: 0, max: 0.6, step: 0.05, label: "Room round the shaft" })
val tall = param("tall", 45, { min: 30, max: 90, step: 1, label: "Height of the grip" })
val thick = param("thick", 7, { min: 4, max: 12, step: 0.5, label: "Thickness" })

val hub = shaft + 14
val grip = 14

// Flat on the bed: a large circle and a small one, with one outline round both.
val arm = hull(circle(hub), circle(grip + 2).at(reach, 0)).pulled_up(thick)
val boss = cylinder(hub, thick + 8)

// A foot that stands in the arm, and a ball and a wider one above it.
val handle = hull(
    cylinder(grip, 1),
    sphere(grip - 2).at(0, 0, thick + 4),
    sphere(grip + 4).at(0, 0, tall - grip - 4)
).at(reach, 0, 0)

// The shaft is round but for a flat an eighth of the way in.
val across = shaft + 2 * fit
val bore = (cylinder(across, 60) - box(across, across, 80).at(across * 0.875, 0, -10)).at(0, 0, -5)

print("the grip is", reach, "mm from the middle of the shaft")
show((arm + boss + handle - bore).colored("#3a7bd5"))
