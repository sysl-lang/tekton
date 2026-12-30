// A cup that holds a small motor by its body, for a wall or a frame: the motor itself is cut out of it.
// The motor is a model file that stands beside this script, drawn in millimetres.
val wall = param("wall", 3, { min: 2, max: 8, step: 0.5, label: "Wall" })
val gap = param("gap", 0.3, { min: 0.1, max: 1, step: 0.1, label: "Room around the motor" })
val hole = param("hole", 4.5, { min: 2, max: 8, step: 0.1, label: "Screw hole" })
val screws = param("screws", 4, { min: 2, max: 8, step: 1, label: "Screws" })

// The motor stands on its back, 35 mm across, its body 24 mm high, with its shaft up.
val motor = model("motor.stl")
val body = 35
val deep = 18

// Grown by the gap all round, and a little above the floor of the cup.
val grown = (body + 2 * gap) / body
val room = motor.scaled(grown, grown, 1).at(0, 0, wall)

val cup = cylinder(body + 2 * (gap + wall), deep + wall, { sides: 96 })
val flange = cylinder(body + 2 * (gap + wall) + 6 * hole, wall, { sides: 96 })
val holes = cylinder(hole, 40).at(body / 2 + gap + wall + 1.5 * hole, 0, -10).in_ring(screws)

// The wires leave through a slot in the wall.
val slot = box(10, body + 40, deep).at(0, body / 2 + 20, wall + 8)

show((cup + flange - room - holes - slot).colored("#3a7bd5"))
