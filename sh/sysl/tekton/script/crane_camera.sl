// A crane that swings over four blocks, with a camera beside its hook that looks down and another that stands by and looks at it all.
//
//     tekton --camera hook --picture down.png crane_camera.sl
val swing = param("swing", 20, { min: -60, max: 60, step: 1, play: { seconds: 3, back: true }, label: "Swing" })
val reach = param("reach", 130, { min: 90, max: 190, step: 1, label: "Reach" })
val drop = param("drop", 50, { min: 10, max: 100, step: 1, label: "Drop" })

val STEEL = "#d9a62b"
val DARK = "#3b4252"

val crane = jointed(box(70, 70, 12).rounded(3).colored(DARK)).
    hinge("mast", box(16, 16, 190).colored(STEEL), { at: [0, 0, 12], from: -60, to: 60 }).
    fixed("jib", box(230, 12, 12).at(85, 0, 0).colored(STEEL), { on: "mast", at: [0, 0, 190] }).
    slider("trolley", box(26, 24, 10).colored(DARK), { on: "jib", at: [0, 0, -10], axis: "x", from: 90, to: 190 }).
    slider("hook", cylinder(3, drop + 5).colored(DARK) + sphere(14).at(0, 0, -7).colored(DARK), { on: "trolley", axis: [0, 0, -1], from: 10, to: 100 }).
    camera("hook", { on: "trolley", at: [16, 0, -2], along: [0, 0, -1], up: "x", fov: 60 })

show(crane.set({ mast: swing, trolley: reach, hook: drop }))

// No two blocks are alike, so that a picture says which way round it is.
show(box(30, 30, 20).colored("#c8553d").at(120, 50, 0))
show(cylinder(30, 30).colored("#3a7bd5").at(160, 10, 0))
show(pyramid(30, 30, 30).colored("#5a9e6f").at(115, -25, 0))
show(wedge(40, 24, 16).colored("#8e6bb0").at(165, -50, 0))

camera("side", { at: [330, -330, 190], to: [80, 0, 80], fov: 45, size: [800, 600], background: "#eef1f5" })
