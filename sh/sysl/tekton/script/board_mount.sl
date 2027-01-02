// A plate that holds a circuit board on four posts, and is screwed down itself. The posts and the screw holes are from a
// script of their own, which any other script can use too.
import { countersunk, post, sizes } from "./shared/screws.sl"

val across = param("across", 58, { min: 20, max: 150, step: 0.5, label: "Posts apart, across" })
val along = param("along", 23, { min: 15, max: 150, step: 0.5, label: "Posts apart, along" })
val rise = param("rise", 6, { min: 3, max: 30, step: 1, label: "Height of the posts" })
val size = param("size", "M2.5", { choices: sizes, label: "Screws of the board" })

val thick = 4
val margin = 7

// One in each corner of the board.
in_corners(one) = one.at(-across / 2, -along / 2).in_row(2, across, 0).in_row(2, 0, along)

val plate = box(across + 2 * margin, along + 2 * margin, thick).rounded(1)
val posts = in_corners(post(size, rise)).at(0, 0, thick)
val holes = countersunk("M3", thick * 2).at(-across / 4, 0, thick).in_row(2, across / 2, 0)

show((plate + posts - holes).colored("#3a7bd5"))
