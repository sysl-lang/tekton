// A globe on a leaning axis. The picture is a map by longitude and latitude, twice as wide as high, and goes once round the ball.

val size = param("size", 120, { min: 60, max: 200, label: "Globe across" })
val spin = param("spin", 0, { min: 0, max: 360, label: "Turned", play: 12 })
val lean = 23.4
val middle = size / 2 + 32

// The picture is put on the ball before the pin is, so that it is about the ball alone.
val globe = sphere(size, { sides: 128 }).at(0, 0, -size / 2).colored("#265c96").pictured("globe.png", { wrap: "ball" })
val pin = cylinder(3, size + 20, { sides: 32 }).at(0, 0, -size / 2 - 10).colored("#b9a26a")

show(globe.turned(0, 0, spin).turned(0, lean, 0).at(0, 0, middle))
show(pin.turned(0, lean, 0).at(0, 0, middle))

// Half a ring that holds the pin at both ends, and a foot.
val ring = tube(size + 20, 5, 5, { sides: 128 }).at(0, 0, -2.5).turned(90, 0, 0) - box(size + 40, 20, size + 40).at(-size / 2 - 20, 0, -size / 2 - 20)
val post = cylinder(8, middle - size / 2 - 8).at(0, 0, 0)

show((ring.turned(0, lean, 0).at(0, 0, middle) + post).colored("#b9a26a"))
show(cylinder(size * 0.6, 8, { sides: 96 }).rounded(2).colored("#5a4634"))
