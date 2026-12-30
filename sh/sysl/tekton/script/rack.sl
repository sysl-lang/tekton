// A rack for screwdrivers: a shelf on a plate for the wall, with a hole for each tool, leaning so the handles come forward.
val tools = param("tools", 5, { min: 1, max: 12, step: 1, label: "Tools" })
val hole = param("hole", 9, { min: 4, max: 18, step: 0.5, label: "Hole for a tool" })
val apart = param("apart", 28, { min: 22, max: 50, step: 1, label: "From tool to tool" })
val lean = param("lean", 12, { min: 0, max: 25, step: 1, label: "How far they lean" })
val depth = param("depth", 40, { min: 35, max: 80, step: 1, label: "How far it stands out" })

val thick = 6
val height = 55
val width = tools * apart

// The rack seen from its side, the wall at its left. A third number rounds that corner.
val side = outline([[0, 0], [depth, 0, 3], [depth, thick, 3], [thick, thick, 8], [thick, height, 3], [0, height]])

// Pulled up it lies on its end, so it is stood on its shelf, the wall behind it.
val rack = side.pulled_up(width).turned(90, 0, -90).at(width / 2, 0)

// Each hole leans about its own middle, so it goes through the middle of the shelf however far it leans.
val first = cylinder(hole, 60).at(apart / 2 - width / 2, -(thick + depth) / 2, thick / 2 - 30)
val holes = first.turned_in_place(lean, 0, 0).in_row(tools, apart, 0)

val screw = cylinder(4.5, 20).turned_in_place(90, 0, 0).at(-width / 4, 0, height * 0.6)

show((rack - holes - screw.in_row(2, width / 2, 0)).colored("#3a7bd5"))
