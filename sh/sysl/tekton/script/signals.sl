// A panel of signal lamps that blink at different rates, under a beacon that fades in and out. Press the button at the time, or Space, to see them go.
// In a scene that runs, signals.txt tells each by its name what to do.
val time = param("time", 0, { min: 0, max: 6, play: 6, label: "Time, in seconds" })
val bright = param("bright", 1, { min: 0.2, max: 3, step: 0.1, label: "Brightness" })

val HOUSING = "#3b4252"
val lamps = [
    { name: "red", color: "#e5484d", every: 0.5 },
    { name: "amber", color: "#f5a524", every: 1 },
    { name: "green", color: "#46c46b", every: 1.5 },
    { name: "blue", color: "#4c8dff", every: 3 }]

// On for the first half of every so many seconds. All of them come out even in the six that are played, so that the end goes on into the beginning.
blinking(every) = if time / every - floor(time / every) < 0.5 then bright else 0

// From nothing to all and back in every so many seconds.
fading(every) = bright * (1 - cos(2 * PI * time / every)) / 2

val gap = 34
val wide = gap * lamps.length + 12

// Each lamp is sunk into the panel a little, and is joined to nothing, so that it is only its light that changes.
var panel = box(wide, 22, 50).rounded(4).at(0, 0, 40).colored(HOUSING)

for i in 0..<lamps.length do
    val lamp = lamps[i]
    val x = (i - (lamps.length - 1) / 2) * gap

    panel = panel - cylinder(26, 8).turned(90, 0, 0).at(x, -5, 65)
    show(half_sphere(24).turned(90, 0, 0).at(x, -5, 65).colored(lamp.color).glowing(blinking(lamp.every)), { name: lamp.name })

show(panel)
show((cylinder(14, 42) + cylinder(70, 6)).colored(HOUSING))

// The beacon's glass is a part by itself between its foot and its cap, since a combination has one colour.
show((cylinder(32, 6) + cylinder(10, 30) + cylinder(32, 5).at(0, 0, 32)).at(0, 0, 90).colored(HOUSING))
show((cylinder(24, 26) - cylinder(10, 26)).at(0, 0, 96).colored("#ffd9a0").glowing("#ff8a2a", fading(3)), { name: "beacon" })
