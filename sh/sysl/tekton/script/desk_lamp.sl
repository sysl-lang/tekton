// A desk lamp in a dim room. Its arm bends at three joints, and its light goes where the head points. Press the button at the sweep, or Space, to see it go.
val sweep = param("sweep", 0, { min: 0, max: 1, play: { seconds: 4, back: true }, label: "Sweep" })
val lower = param("lower", 8, { min: -10, max: 50, label: "Lower arm" })
val upper = param("upper", 62, { min: 30, max: 120, label: "Upper arm" })
val bright = param("bright", 2, { min: 0, max: 5, step: 0.1, label: "Brightness" })
val warm = param("warm", true, { label: "Warm light" })
val dim = param("dim", 0.08, { min: 0, max: 1, step: 0.01, label: "Light in the room" })

val METAL = "#4f6d7a"
val LIGHT = if warm then "#ffdca8" else "#dfeaff"

room({ light: dim, background: "#0b0d12" })

// The lamp. Every part is made with its joint at the origin.
val foot = (cylinder(110, 12).rounded(4) + cylinder(26, 30)).colored(METAL)
val rod = (cylinder(9, 170) + sphere(18).at(0, 0, -9)).colored("#c9ced6")
val shade = (cone(104, 74) - cone(98, 70).at(0, 0, -0.1)).at(0, 0, -74) + cylinder(30, 24).at(0, 0, -16) + sphere(20).at(0, 0, 2)

val lamp = jointed(foot).
    hinge("turn", null, { at: [0, 0, 30], axis: "z" }).
    hinge("lower", rod, { axis: "y", from: -60, to: 90 }).
    hinge("upper", rod, { at: [0, 0, 170], axis: "y", from: 0, to: 150 }).
    hinge("head", shade.colored(METAL), { at: [0, 0, 170], axis: "y", from: -180, to: 180 }).
    fixed("bulb", sphere(30).colored(LIGHT).glowing(min(bright, 2)), { at: [0, 0, -52] }).
    light("lamp", { along: [0, 0, -1], cone: 105, color: LIGHT, strength: bright, reach: 800, size: 30 })

// The head hangs so that it looks straight down, however the arm is bent.
show(lamp.set({ turn: -38 + 50 * sweep, lower: lower, upper: upper, head: -lower - upper }).at(-130, 60, 0), { name: "lamp" })

// The desk, and a few things on it.
show(box(560, 380, 16).rounded(3).at(40, 0, -16).colored("#a9784f"))

val mug = cylinder(62, 74, { sides: 128 }).rounded(3) - cylinder(54, 72, { sides: 128 }).at(0, 0, 5) + torus(44, 9, { sides: 96 }).turned(90, 0, 0).at(36, 0, 15)

show(mug.turned(0, 0, -50).at(118, -70, 0).colored("#e8e4da"), { name: "mug" })
show(sphere(46, { sides: 128 }).at(-62, -84, 0).colored("#d1495b"))
show((box(150, 104, 20).rounded(2).colored("#3c6e71") + box(132, 96, 16).rounded(2).turned(0, 0, 9).at(2, 0, 20).colored("#d9a441")).turned(0, 0, 14).at(150, 75, 0))
show(cylinder(7, 120, { sides: 6 }).turned(0, 90, 0).at(-20, -140, 0).turned(0, 0, 8).colored("#edae49"))

camera("desk", { at: [150, -760, 430], to: [30, 0, 75], fov: 32, size: [1280, 860] })
