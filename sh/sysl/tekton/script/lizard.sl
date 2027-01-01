// A lizard made as one solid, with joints put inside it, in three positions: as it was made, walking, and looking round with its tail curled.
val stride = param("stride", 1, { min: 0, max: 1, step: 0.05, label: "Stride" })
val curl = param("curl", 30, { min: 0, max: 35, step: 1, label: "Curl of the tail" })

// It lies along y and faces the front, so its head is at -y. Its left side is made, and the right is the mirror image.
val trunk = limb([[0, -30, 13, 13, 10], [0, -14, 13, 22, 14], [0, 14, 13, 22, 14], [0, 34, 12, 13, 11], [0, 70, 9, 8], [0, 112, 6, 4]])
val head = limb([[0, -28, 14, 12, 10], [0, -42, 15, 17, 11], [0, -58, 13, 9, 7]])
val half = [
    limb([[6, -20, 13, 9], [21, -25, 14, 7], [26, -25, 4, 5.5]], { blend: 4 }),
    limb([[6, 20, 13, 10], [22, 27, 14, 8], [27, 24, 4, 5.5]], { blend: 4 }),
    egg(11, 15, 6).at(27, -29, 3),
    egg(11, 16, 6).at(28, 20, 3),
    egg(6).at(6, -45, 19)
]
val made = soft([trunk, head, ...half, ...half.map(l -> l.mirrored("x"))], { blend: 5 })

// Joints go where they belong in the solid, and Tekton works out which of its skin each one moves. Where more than one part is
// on another, `end` says where each of them goes to.
var lizard = skinned(made.colored("#6a994e")).
    fixed("body", { at: [0, -6, 13], end: [0, 10, 13] }).
    hinge("chest", { on: "body", at: [0, -8, 13], end: [0, -26, 13], from: -40, to: 40 }).
    hinge("head", { at: [0, -30, 14], end: [0, -56, 14], from: -70, to: 70 }).
    hinge("hips", { on: "body", at: [0, 12, 13], end: [0, 32, 12], from: -40, to: 40 })

for i in 1..5 do
    lizard = lizard.hinge(s"tail${i}", { at: [0, 21 + 15 * i, 13 - 1.2 * i], end: [0, 36 + 15 * i, 12 - 1.2 * i], from: -60, to: 60 })

for x in [1, -1] do
    val side = if x > 0 then "left" else "right"

    lizard = lizard.
        hinge(s"${side}_arm", { on: "chest", at: [9 * x, -21, 13], end: [21 * x, -25, 14], from: -50, to: 50 }).
        hinge(s"${side}_hand", { at: [21 * x, -25, 14], end: [27 * x, -28, 3], axis: "x", from: -50, to: 50 }).
        hinge(s"${side}_leg", { on: "hips", at: [10 * x, 22, 13], end: [22 * x, 27, 14], from: -50, to: 50 }).
        hinge(s"${side}_foot", { at: [22 * x, 27, 14], end: [28 * x, 21, 3], axis: "x", from: -50, to: 50 })

// The body bends like an S, and the arm and the leg that are across from each other go forward together.
val walking = lizard.set({
    chest: 16, head: -24, hips: 16, tail1: -14, tail2: -16, tail3: -14, tail4: 14, tail5: 18,
    left_arm: 24, right_arm: 24, left_leg: 24, right_leg: 24, right_hand: -18, left_foot: -18
})
val looking = lizard.set({ chest: 14, head: 50, hips: -12, tail1: curl, tail2: curl, tail3: curl, tail4: curl, tail5: curl })

show(lizard)
show(blend(lizard, walking, stride).at(90, 0, 0))
show(looking.at(-90, 0, 0))

// How much of the skin follows each joint, and where that is.
for fact in looking.facts() do print(fact)
