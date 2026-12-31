// A bracket for a shelf, made of one box by pulling its faces about: a floor that is screwed to the shelf, a wall that narrows
// upwards, and a lip at the front that keeps things from rolling off.
val width = param("width", 60, { min: 30, max: 120, step: 1, label: "Width" })
val depth = param("depth", 40, { min: 20, max: 100, step: 1, label: "Depth" })
val height = param("height", 35, { min: 15, max: 100, step: 1, label: "Height" })
val thick = param("thick", 5, { min: 3, max: 10, step: 0.5, label: "Thickness" })
val lip = param("lip", 3, { min: 1, max: 10, step: 0.5, label: "Lip" })

// Each block is pulled out of the one before, and then its own top is found by where it is.
val plate = box(width, depth, thick)
val walled = plate.extruded("faces back", thick).extruded("faces up furthest back", height - thick).stretched("picked", 0.5, 1, 1)
val bent = walled.extruded("faces front lowest", thick).extruded("faces up furthest front", lip)

// Two countersunk screws, set in the middle of the floor by asking where that is.
val floor = bent.find("faces up lowest")[0]
val screw = cylinder(4.5, thick * 3).at(0, 0, -2 * thick) + cone(9, 9).turned(180, 0, 0)
val screws = screw.at(-width / 4, 0).in_row(2, width / 2, 0).at(floor.middle[0], floor.middle[1], floor.middle[2])

print("the floor is", floor.size[0], "by", floor.size[1], "mm, and its top at", floor.middle[2])
show((bent - screws).colored("#3a7bd5"))
