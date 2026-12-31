// A robot arm: a base that turns, a shoulder, an elbow and a wrist, and a gripper that opens. Its fingers go to a point set by sliders.
val x = param("x", 220, { min: -400, max: 400, step: 5, label: "Target x" })
val y = param("y", -120, { min: -400, max: 400, step: 5, label: "Target y" })
val z = param("z", 90, { min: 20, max: 450, step: 5, label: "Target z" })
val open = param("open", 14, { min: 0, max: 30, step: 1, label: "Gripper" })

val DARK = "#3b4252"
val LIGHT = "#d9822b"

// A link standing on its hinge, whose pin lies along y.
link(long, wide) =
    val pin = cylinder(wide * 1.5, wide * 1.3).turned(90, 0, 0)

    (box(wide, wide * 0.8, long).rounded(6) + pin.at(0, wide * 0.65, 0)).colored(LIGHT)

val turret = cylinder(110, 40).rounded(6) + box(60, 60, 60).rounded(6).at(0, 0, 20)
val finger = box(16, 10, 60).rounded(3).colored(DARK)
val arm = jointed(cylinder(150, 40).rounded(6).colored(DARK)).
    hinge("base", turret.colored(DARK), { at: [0, 0, 40], axis: [0, 0, 1] }).
    hinge("shoulder", link(200, 46), { on: "base", at: [0, 0, 80], axis: [0, 1, 0], from: -110, to: 110, start: 20 }).
    hinge("elbow", link(170, 38), { on: "shoulder", at: [0, 0, 200], axis: [0, 1, 0], from: -150, to: 150, start: 70 }).
    hinge("wrist", link(60, 32), { on: "elbow", at: [0, 0, 170], axis: [0, 1, 0], from: -120, to: 120, start: 60 }).
    fixed("palm", box(30, 90, 16).rounded(4).colored(DARK), { on: "wrist", at: [0, 0, 60] }).
    slider("left", finger, { on: "palm", at: [0, 5, 14], axis: [0, 1, 0], from: 0, to: 30 }).
    slider("right", finger, { on: "palm", at: [0, -5, 14], axis: [0, -1, 0], from: 0, to: 30 })

// The point between the fingertips goes to the ball, the hand pointing down and turned as the base has to be to face it.
val facing = atan2(y, x) * 180 / PI

show(arm.reach("palm", [x, y, z], { point: [0, 0, 60], turn: [0, 180, facing] }).set({ left: open, right: open }))
show(sphere(30).colored("#c8553d").at(x, y, z - 15))
