// A bottle and its stopper. The bottle is a surface somebody drew, bottle.obj, and the two tables beside it say how far
// each of its corners moves to give it a waist and to make it square, so the sliders mix three drawings of one bottle.
val waist = param("waist", 0.6, { min: 0, max: 1, step: 0.05, label: "Waist" })
val square = param("square", 0.3, { min: 0, max: 1, step: 0.05, label: "Square" })
val size = param("size", 1, { min: 0.5, max: 2, step: 0.05, label: "Size" })
val fit = 0.4

val drawn = surface("bottle.obj")
val narrowed = drawn.shifted(table("bottle_waist.txt"), { amount: waist, first: 1 })
val coarse = narrowed.shifted(table("bottle_square.txt"), { amount: square, first: 1 }).scaled(size)

// The drawing has few faces. Once its corners are where they belong it gets more, all on a smooth curve but at the lip's edges.
val bottle = coarse.finer(2, { sharp: 40 })

// The stopper is measured from the mouth as it has come out.
val mouth = bottle.box("mouth").size
val across = bottle.box("lip").size.x
val plug = cylinder(mouth.x - fit, mouth.z * 0.8, { sides: 32 }).at(0, 0, 4)
val stopper = cylinder(across, 4, { sides: 32 }) + plug

show(bottle.solid({ smooth: true }).colored("#4f9d8c"))
show(stopper.at(bottle.box().size.x / 2 + across, 0).colored("#c98b4b"))
