// A small dog that stands, of soft lumps: its left side is made, and the right is the mirror image.
val long = param("long", 60, { min: 45, max: 100, step: 1, label: "Length of the body" })
val tail = param("tail", 30, { min: 0, max: 60, step: 1, label: "Tail raised" })

// It faces the front, so its chest is at -y.
val chest = long / -2
val hips = long / 2

val trunk = limb([[0, chest, 46, 28, 32], [0, 0, 47, 25, 26], [0, hips, 48, 23, 25]])
val neck = limb([[0, chest, 50, 22], [0, chest - 12, 66, 17]])
val head = egg(25, 27, 24).at(0, chest - 16, 74)
val muzzle = limb([[0, chest - 22, 71, 15], [0, chest - 38, 68, 10]])

// Everything there is two of.
val half = [
    limb([[9, chest + 3, 42, 14], [10, chest + 5, 22, 9], [10, chest + 1, 6, 8]]),
    limb([[8, hips - 4, 44, 19], [11, hips - 5, 27, 12], [11, hips + 5, 17, 7.5], [11, hips + 1, 6, 8]]),
    egg(10, 16, 8).at(10, chest - 3, 4),
    egg(10, 16, 8).at(11, hips - 3, 4),
    limb([[8, chest - 13, 84, 8, 11], [15, chest - 14, 77, 4.5, 11], [16, chest - 15, 66, 4, 8]], { blend: 2 })
]

val wag = limb([[0, hips + 6, 53, 8], [0, hips + 20, 58 + tail * 0.3, 6], [0, hips + 30, 64 + tail * 0.8, 4]])
val dog = soft([trunk, neck, head, muzzle] + half + half.map(l -> l.mirrored("x")) + [wag], { blend: 7 })

show(dog.colored("#b98a5e"))
show(sphere(5).at(0, chest - 43, 67).colored("#2b2523"))
for side in [1, -1] do show(sphere(3.6).at(side * 7.2, chest - 27, 76).colored("#2b2523"))
