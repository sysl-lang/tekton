// A hook for a wall: a plate held by screws, and an arm that holds a coat, a bag or a coil of cable.
val width = param("width", 30, { min: 20, max: 80, step: 1, label: "Width" })
val height = param("height", 70, { min: 40, max: 160, step: 1, label: "Height" })
val reach = param("reach", 35, { min: 15, max: 80, step: 1, label: "How far it stands out" })
val thick = param("thick", 5, { min: 3, max: 12, step: 0.5, label: "Thickness" })
val screws = param("screws", 2, { min: 1, max: 4, step: 1, label: "Screws" })
val screw = param("screw", 4.5, { min: 2, max: 8, step: 0.1, label: "Screw hole" })

// A hole for a countersunk screw, its head at the front of the plate.
screw_hole() =
    val head = cone(screw * 4, screw * 2).turned(180, 0, 0).at(0, 0, thick + screw)

    cylinder(screw, thick * 3).at(0, 0, -thick) + head

// Lying on its back, as it prints: the wall is under it and the arm stands up.
val plate = box(width, height, thick).rounded(thick * 0.4)
val arm = box(width, thick, reach + thick).rounded(thick * 0.4).at(0, thick / 2 - height / 2, 0)
val lip = box(width, thick * 3, thick).rounded(thick * 0.4).at(0, thick * 1.5 - height / 2, reach)

// The screws share out the plate above the arm.
val room = height - 2 * thick
val apart = room / (screws + 1)
val holes = map(array(1..screws), i -> screw_hole().at(0, i * apart - height / 2 + 2 * thick))

print("the screws are", apart, "mm apart")
show((plate + arm + lip - joined(holes)).colored("#3a7bd5"))
