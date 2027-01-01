// A small jug turned on a lathe and then shaped by areas: its lip drawn out into a spout, its neck drawn in, and a hollow
// pressed into each side for a thumb and a finger. Every area is found from the size the jug has come out.
val spout = param("spout", 9, { min: 0, max: 14, step: 0.5, label: "Spout" })
val neck = param("neck", 0.8, { min: 0.65, max: 1.1, step: 0.01, label: "Neck" })
val grip = param("grip", 6, { min: 0, max: 8, step: 0.5, label: "Hollows to hold it by" })

val high = 90
val wall = 3
val steps = 60

// Half of the jug cut through: up the outside, round over the lip, and down the inside to the floor.
outside(t) = 24 + 9 * sin(PI * (0.15 + 0.8 * t))
val outer = map(array(0..steps), i -> [outside(i / steps), high * i / steps])
val inner = map(array(0..steps), i -> [outside(1 - i / steps) - wall, high - (high - wall) * i / steps])
val turned = outline([[0, 0], ...outer, ...inner, [0, wall]]).spun({ sides: 128 })

val drawn = surface(turned)
val box = drawn.box()
val top = box.max.z

// The neck is a band round the jug that fades out above and below, so the lip and the belly stay as wide as they were.
val band = drawn.inside({ min: [box.min.x, box.min.y, top * 0.74], max: [box.max.x, box.max.y, top * 0.8] }, { fade: top * 0.2 })
val necked = drawn.stretched(band, neck, neck, 1, { about: [0, 0, 0] })

// The spout is what is near the front of the lip. The very lip goes furthest, and a little down, as a drop should.
val front = necked.box().min.y
val lip = necked.near([0, front, top], 2, { fade: 24 })
val poured = necked.moved(lip, 0, -spout, -spout * 0.15)

// The area goes along a line through the wall, so both its skins go in alike and it stays as thick as it was.
press(s, side) =
    val from = [side * box.max.x, 0, top * 0.42]
    val to = [side * (box.max.x - 2 * wall), 0, top * 0.42]

    s.moved(s.along(from, to, 3, { fade: 22 }), -side * grip, 0, 0)

val jug = press(press(poured, 1), -1)

show(jug.solid({ smooth: true }).colored("#4f7f9d"))
