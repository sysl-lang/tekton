// A soft lever on a stiff foot, with a hinge in it and a bulge on the side it bends to, as a cushion between two boards has. The ends of the bulge come
// together as the lever bends, and it grows as much thicker as keeps its volume, or more. It gives way to the lever's foot, and a sleeve goes along.
val bend = param("bend", 75, { min: 0, max: 100, step: 1, label: "Bend" })
val swell = param("swell", 2, { min: 0, max: 6, step: 0.1, label: "Swell" })

val bar = limb([[0, 0, 0, 44], [0, 0, 70, 38], [0, 0, 130, 34], [0, 0, 230, 26]])
val foot = egg(90, 90, 40)
val made = soft([foot, bar], { blend: 14 }).colored("#c97b4a")

val lever = skinned(made, { soft: 1.6 }).
    fixed("foot", { at: [0, 0, 0], end: [0, 0, 110] }).
    hinge("arm", { at: [0, 0, 120], end: [0, 0, 225], axis: "y", from: 0, to: 110 })

val sleeve = tube(41, 24, 1.5).at(0, 0, 76).colored("#2f5d8a")

// Without it and with it.
val bare = lever.carry("sleeve", sleeve)
val soft_one = lever.
    bulge("inside", { from: "foot", at: [9, 0, 45], to: "arm", end: [7, 0, 185], thick: 30, reach: 14, swell: swell }).
    carry("sleeve", sleeve)

show(bare.set({ arm: bend }).at(-90, 0, 20))
show(soft_one.set({ arm: bend }).at(90, 0, 20))

// The last of these is the bulge: how long it is, how long it was at rest, and how thick it has become.
for fact in soft_one.set({ arm: bend }).facts() do print(fact)
