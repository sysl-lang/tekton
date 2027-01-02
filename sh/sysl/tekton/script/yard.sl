// A crane over a yard with a cart in it. Nothing here moves it: the scene is run, and the crane, the cart and what stands on it are sent about.
//
//     tekton --run yard.txt --frames film yard.sl
val STEEL = "#d9a62b"
val DARK = "#3b4252"

val crane = jointed(box(70, 70, 12).rounded(3).colored(DARK)).
    hinge("mast", box(16, 16, 190).colored(STEEL), { at: [0, 0, 12], from: -120, to: 120 }).
    fixed("jib", box(230, 12, 12).at(85, 0, 0).colored(STEEL), { on: "mast", at: [0, 0, 190] }).
    slider("trolley", box(26, 24, 10).colored(DARK), { on: "jib", at: [0, 0, -10], axis: "x", from: 60, to: 190 }).
    slider("hook", cylinder(3, 130).colored(DARK) + sphere(14).colored(DARK), { on: "trolley", axis: [0, 0, -1], from: 10, to: 120 }).
    camera("hook", { on: "trolley", at: [16, 0, -2], along: [0, 0, -1], up: "x", fov: 60 }).
    range_finder("drop", { on: "trolley", at: [0, 12, -2], along: [0, 0, -1] })

show(crane.set({ trolley: 120, hook: 20 }), { name: "crane" })

// What is shown by a name can be sent somewhere by itself while the scene runs.
val wheel = cylinder(20, 50).turned(90, 0, 0)

show(box(80, 44, 8).at(0, 0, 14).colored("#3a7bd5") + wheel.at(-26, 25, 10).colored(DARK) + wheel.at(26, 25, 10).colored(DARK), { name: "cart" })
show(box(26, 26, 20).colored("#c8553d").at(0, 130, 0), { name: "crate" })

camera("side", { at: [380, -380, 230], to: [20, 30, 70], fov: 45, size: [800, 600], background: "#eef1f5" })
