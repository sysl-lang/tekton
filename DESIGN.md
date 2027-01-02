# Tekton design

## What it is

A modeller for building solid objects, and a stressor for sysl and syslUI. Every language gap it finds
is reported rather than worked around.

What it is for, and what a feature is judged by:

- **Generally useful, without Blender's complexity.** The window keeps a small set of obvious tools, and anything
  unusual is a script: a gear or a hinge is one object with a few sliders, not another tool in a menu.
- **Scripted in slate**, so a part can be written as well as dragged, and still adjusted afterwards.
- **Usable by an AI as well as a person.** Whatever can be modelled can be written as a script, run with no person at
  the screen, looked at from every side, and measured as text (§ Modelling with an AI).

## The interface

A model is made from a few ideas:

- **Shapes.** Pick one from the library on the left and it stands on the ground plane. The library has three sections
  that fold: Basic (box, cylinder, sphere, cone, torus), More (wedge, pyramid, tube, half sphere, polygon prism) and
  From an outline (extrusion, revolved shape, loft, or one of your own; § Sketched shapes).
- **Move, rotate, resize.** Drag handles on the selected shape, snapped to a grid. Numbers can be typed.
- **Solid or hole.** Every shape is one or the other. Grouping shapes joins the solids and cuts the
  holes out of them.
- **Group and ungroup.** A group stays editable, because it remembers its parts.

The window is a menu bar across the top and, below it, one viewport, a short shape palette and a small
panel for the selection. Undo reaches everything. There are no modes in the model and no modifier stack. Two things
are edited apart from the rest, until Done: a sketched shape's outline on the drawing board (§ Sketched shapes), and the
faces, edges and corners of one object, where it stands in the viewport (§ Editing a mesh in the window).

The bar holds File, Edit and View. File has New, Open, Save, Save As, Add Script…, Import Model…, Export STL… and Quit, with Cmd+N, Cmd+O,
Cmd+S and Cmd+Shift+S. Every other row is a command the palette, the panel or a key already reaches. Edit has Undo, Redo, Delete, Group, Ungroup, Intersect, Solid and Hole. View has Frame All, the named
views Home, Top, Front, Right, Back and Left (Cmd+0 to Cmd+5, each turning there over a quarter second and
keeping the target and distance), Orthographic (Cmd+P, keeping the scale at the target) and the Build Volume and
Dimensions settings. A view cube in the viewport's top-right corner shows the orientation: a click on a face goes
to that view and a drag on it orbits. The view is a session's, like the selection: it is not saved. A
row is dimmed where its command would do nothing now, and its shortcut is shown only where that key works.
While a menu is open the viewport takes no input at all, so a press, a drag or the wheel over a menu or
beside it never reaches the model or the camera.

**Import Model…** brings an STL, OBJ or 3MF file into the document as one item, selected, moving the camera only if it
would be out of view. A file that cannot be used says why in the status line and changes nothing. The panel of what came
from a file has a short list under its name, **What was done to the file**: the first five of the model's notes, which are the
most serious, and how many more there are, with a part that was left out in red. The notes belong to the item: they are
there when it is selected again, after an undo and a redo, and for a copy of it; a group with anything else in it, and
each part once the group is ungrouped, has none. They are the session's, and are not saved.

**A file that does not say its unit is asked about when its size is odd**: an STL or OBJ whose largest side would be under
3 mm or over 2 m, or that has a side no model may have. The question shows how large the model would be in millimetres,
centimetres, inches and metres, leaving out those that would give a size that is not taken, and Cancel brings nothing in.
A 3MF says its unit and is never asked about.

**In the object list and at the head of the panel** a mesh has its own name, and a scripted item its script's without the
extension, with a number only where two would be called the same. A long one is cut to the row, before its number.
Everything else is its kind and a count, as Box 1. A mesh has a glyph of its own.

## The document

A document is a tree of operations, not a mesh: shapes and groups, each with a transform and a
solid-or-hole flag. Meshes are derived from it by the kernel and cached per node, so an edit recomputes
only the path from that node to the root. This same tree is what a script produces.

**A hole cuts only the solids it is grouped with**, as in Tinkercad. The ground is not a group: a hole standing
loose there cuts nothing, on screen (it is drawn as a hole over whole solids), in an export, or in any figure
(`/tekton/state`'s `outside_volume` and `measure` take each loose thing as it stands, and a hole never counts as
outside). Ungrouping a group frees its holes to cut nothing, and undoing the ungroup brings the cut back. Inside a
group a hole cuts at any depth, grown by its clearance.

**A scripted item is a group that also holds its script** (`document/scripted.sysl`): a name, the source, the values set
for its parameters, and what the script declared when it last ran. Its children are what the script made. The document
only holds this and never runs anything; `script/item.sysl` runs a script and hands over the parts, and nothing in the
document changes unless the whole run succeeded. The commands are there: `add_script`, `set_parameter`,
`set_parameters` (several at once, for a script that takes them only together) and `replace_source`, and the document's
own `release_script`, which leaves a plain group with the same parts and ids. Each is one undo step, and a slider's
drag is one between `begin_step` and `end_step`, as a drag of a shape is.

- **Through a new run the item keeps** its id, place, rotation, scale, colour, hole, mirror, hollow, name and
  selection. Parts take the ids of the parts they replace, in order. Equal parts keep their solids, so the kernel is
  asked only for what changed. A mirrored item is shifted so that what both runs have in common stays put.
- **Its parts are joined only for what needs the one solid** (§ An item shown by its parts).
- **It holds the files its script used** (`ScriptFile`), models and data alike, by the names the script gives them, so a document opens
  anywhere without them. They are found when a script is added or reloaded and at no other time: a changed parameter is
  run with what the item holds, and a name asked for the first time then is refused with a sentence that says to have the
  script ask for it always and to reload it. **One no longer asked for is held all the same**, since a parameter may bring
  it back. Reloading finds every file afresh; one that waits for another value is found again and held as long as the new
  source still has its name and the file is there, and is given up otherwise. Copies and the history hold the same files,
  so undoing a reload brings the old ones back. The same source reloaded with the same files is no step.
- **Everything done to a group works on it.** A copy has its own values and its own source. Its parts are not edited one
  by one, because the next run would replace them: a command on one is refused with a sentence, and so is making the
  item a union or an intersection. **Ungroup gives the script up**, for that is asking for the parts.
- **It is drawn in the colours its script gave its parts** (§ The colours of a group), the same as `--picture` shows. One
  that somebody gives a colour in the panel has that one all over, through later runs too, until it is given its parts' back.
  Its own colour, for where its parts' are not shown, is that of the script's first part when it is added. A script of one
  part with no colour is drawn in the item's own.
- **Rigid**: a number goes as far as it can before the item would press into a neighbour, as a resize does. A value with
  no way in between (a flag, a choice, a new source) is refused and names the neighbour.
- A value outside its parameter's range is brought into it. One the parameter cannot take is refused. A new source keeps
  the values it still declares and still allows.

**A mesh is a shape read from a model file** (`document/imported.sysl`), an item like any other. `Document.import_model`
takes what `read_model` answers and the file's name, as one undo step, and answers the item's id with the model's notes.

- **One part is one item, and several are a group** that keeps them where the file has them among themselves. The file's
  axes are kept, so z is up; its place is not: the whole stands on the ground, clear of what is there, as a new shape
  does. A part has the file's name and colour for it, or else the file's own name without its extension and the next
  colour. The group is drawn in one colour, its first part's, until it is told to show its parts' (§ The colours of a group).
- **A mesh's own origin is the middle of the base of its box**, wherever it was drawn, so its position, its size and its
  handles mean what a shape's do. The shape keeps the file's numbers.
- **Its corners and triangles are held once**, by every copy and by the whole history, and a file read twice is held once
  too. Moving, turning and resizing ask the kernel for nothing.
- **Every command works on it but those about what it has not**: segments, sides, a tube's wall, a clearance, finished
  edges and an outline are refused with the sentence any other shape without them gets.
- **It is hollowed as a torus is**, by rolling a ball inside it, whose time grows with the triangles, so a mesh, or a
  group whose meshes together hold more than 5000 of them, is refused. That many take about 3.5 seconds.
- A side may be from 0.1 mm to 20 m, and a model past that is refused with its size, since it was likely drawn in
  another unit (§ The interface says how that is asked, `document/model_sizes.sysl` which sizes and units, and
  `models/units.sysl` does it: each part is placed larger, and its shape keeps the file's numbers). A document holds at most 20 million triangles of meshes, counting every copy.

### Editable meshes

**Any item can be turned into an editable mesh, a skin of flat faces** (`skin/` is the skin and what is done to one,
`document/skinned.sysl` the item): a palette shape, a sketch, a group, a scripted item, an import. `Document.make_editable`
does it, as one undo step. Its old settings are gone, and Undo brings them back.

- **A flat area is one face**, whatever triangles it was made of: neighbouring triangles within 0.0005 mm of one plane that
  look the same way to a fifth of a degree. Corners that only lie along a straight edge between two faces go. So a box is 8
  corners, 12 edges and 6 faces, a round thing has a face for each of its sides, and a plate with a hole through it has a
  top of two loops, the one round it and the one round the opening. **Triangles are worked out from the faces and are never
  what is kept**, so a face can later be inset, an edge cut or bevelled and the whole subdivided from the same corners and
  loops.
- **It is the same solid in the same place**, to rounding, with its id, its colour and whether it is a hole. Its name is the
  name it had, or what kind of thing it was. Its size, a mirror, a hollow, a hole's clearance, a group's parts and a script
  are all in the corners now. A hollow object's inside is faces too. A group is one mesh of what it comes to, in the
  group's one colour, also when its parts had several.
- **Its origin stays where the item's was**, in the middle of the base of a shape, wherever its corners go afterwards. So an
  edit moves what was picked and nothing else, which a mesh from a file, whose origin is found from its box, could not
  promise.
- **It is an item like any other**: moved, turned, resized, grouped, cut, copied, mirrored (which makes reflected faces),
  hollowed as an import is, exported, and kept apart by Rigid. While it is hollowed its faces cannot be changed, since the
  hollow follows them: set the wall to 0, or turn it into an editable mesh again to have the hollow as faces. A part of a
  group is changed once the group is ungrouped.
- **At most 10,000 faces**, of at most 200,000 triangles, are taken; past that the sentence says how many there are and what
  to use instead. A thing that touches itself along an edge or at a point is refused with the place, since a move there could
  only tear it.

**What is picked is faces, edges and corners of one skin** (`skin.Picked`), and an edit answers the new skin's own numbers for
what is picked after it. The commands are `move_picked`, `turn_picked`, `stretch_picked` and `extrude_picked`. **Offsets and
distances are millimetres on the board**, right under whatever turn and size the item has; places read from a skin are in the
item's own space, which `Transform.apply` places. **Each is given the skin the drag began with**, so a drag is always worked out
from there: moving back to where it began is exactly the skin it was, and a drag between `begin_step` and `end_step` is one undo
step. One that is refused changes nothing and is no step.

**Moving corners.** A face all of whose corners moved, or that is still flat, stays one face. **One that is flat no longer is
split only as far as it must be**, and by a rule in which the order of picking has no part:

1. Each run of moved corners that stands out of the face, between two that stayed, is cut off along the line between those
   two. What did not move stays one flat face. One corner pulled out of a box's top leaves two triangles and no more.
2. Where such a line would leave the face, or run across another, the face goes back to the triangles it was drawn with before
   the move, and those that are still in one plane are joined again.
3. Faces that *come* into one plane by the edit become one, and a corner left on a straight edge goes. Two that lay in one
   plane before stay two.

The pieces are the same ones, in the same order, however far a drag has gone. Turning and stretching what is picked are the same edit with other places for the corners,
about the middle of the box round it or about a point that is given, along the axes of the board however the item is turned.

**Extruding.** Picked faces that share an edge go together, along the average of the ways they look, each weighed by its area on
the board; faces apart go each their own way. Faces that look opposite ways, or all round, have no way to go and are refused.
**An edge of the region slides along the face beside it where that face runs along the pull**, and has a new wall where it does
not. So a box's top pulled out makes a taller box, still of 6 faces, a face with an opening takes its opening with it, and the
slope of a wedge has new walls at its foot and its top only. `new_block` gives the pull its own walls all round, with an edge where it began, for a person who
means to go on from there. Inward is the same with the other sign: a face pushed in that is surrounded by its own plane
makes a pocket. **Pushing as far as the other side, or through it, is refused**; a hole through is made by a hole. Extruding by 0
answers the very same skin.

**Every edit is checked whole before it is taken** (`skin/checking.sysl`): each edge between two faces that run along it opposite
ways, no edge or triangle with no size, flat faces, nothing touching or crossing anything it does not share a corner or an edge
with, each piece the right way out and each hollow inside a piece, and the limits of a mesh. What fails is refused in a
sentence, as "That would make the surface touch or pass through itself". Triangles that moved
together or did not move are not looked at against each other again. **So the whole check runs at each step of a drag**, and there is
no lesser one for while the button is down. An edit of a ball of 1,000 faces takes 0.6 to 1 ms, of 5,000 about 5 ms and of
10,000 6 to 14 ms; making its skin takes 2, 12 and 25 ms. A disc of 1,000 sides, whose two round faces are of many narrow
triangles, takes 12 to 25 ms an edit.

### Editing a mesh in the window

**Edit Mesh**, on the toolbar, in the panel and in the Edit menu, makes the one selected object an editable mesh as one
undo step and edits it; one that is an editable mesh already is only edited. It is dimmed, and its tip says why, unless
exactly one object is selected. A group is one object, and becomes one mesh. What cannot be a mesh says why in the
status line and stays as it was. (`interface/reshaping.sysl`)

**It is plain that one object is being edited**: its edges are drawn as lines, everything else is a ghost without a shadow
that neither hides it nor takes a click, the panel is headed "Editing" and its name, the toolbar has only what is of use, and
both have a **Done**. The library, the object list, Delete and every command on whole objects wait until Done. The view's
commands, Undo, Redo, Save and Rigid go on working.

- **Leaving with nothing changed leaves the object as it was**: Done takes the conversion back, with no step to undo or to do
  again. A mesh that was saved while it was edited stays the mesh its file says it is. There is no Cancel; Undo goes back.
- **Escape goes back a step at a time**: a drag, then an Extrude not yet used, then what is picked, then the editing. In a
  number field it is the field's.
- **Undo past the conversion ends the editing**, and Redo does not begin it again. What was picked is remembered for each skin of the
  session, so Undo and Redo bring it back.
- New, Open and Quit end it, after asking about unsaved changes as ever. A file another program changed is looked at after Done.

**Picking** (`picking/skins.sysl`). What a click would pick is lit under the pointer. A corner is picked within 10 points of
it and an edge within 7, a corner before an edge and an edge before a face; on a small face both reaches shrink, so its middle is
always its own. Only what is seen can be picked. A click picks, Shift-click adds and takes away, in any mixture, and a click on
nothing clears, but with Shift, where a miss would lose a careful pick. A drag on nothing turns the view.

**Dragging** (`handles/pulling.sysl`). A drag of one step or many moves is worked out from the skin it began with, and is one undo step.

- **A face taken hold of goes the way it looks**, out and in. When it faces the eye squarely, up the screen is out. Several
  go the way they look together; where their ways cancel, as two opposite sides', the way of the one under the hand.
- **An edge or a corner taken hold of slides level over the board**, as an object does.
- **Arrows** stand at the middle of what is picked: one along each axis of the board, and a heavier one the way picked faces look,
  in place of the axis it lies along.
- **What snaps is the place, along an axis of the board**, as for objects: the least corner of what is picked goes to the grid. Along a slant, and
  in an extrusion, it is the distance. Shift lets go of the grid. Option has nothing to do, as in any move.
- **A step that is refused keeps the last good shape** and says why until the drag is good again, or after, if it is let go there.
- The distance stands beside the pointer. Arrow keys move what is picked by the grid as they move an object.

**Extrude** (E), for faces only, makes the next drag pull a new block with its own sides out of them, or push them in. It is for
one drag: the next is a plain move. Let go at 0 it is no step, and is still to come.

**The panel** says how many of what are picked, with X, Y and Z of their middle, and for faces two distances, to move them the way they look and
to extrude them, which start again at 0 after each. One edge has its length, which is only shown. Turning and stretching what is picked have commands
(`turn_picked`, `stretch_picked`) and no handles.

### Finding parts of a mesh by asking

**A part is named by a question, and not by its number**, since every edit may number them otherwise. The questions are one
language, in `skin/asking.sysl`, which a script and the control socket both use word for word: what one of them finds, the other
does. It is asked of a `Standing` (`skin/standing.sysl`), a skin where it stands, so every place, length and direction is on the board.

A question begins with `faces`, `edges`, `corners` or `picked`, and each filter after it keeps some of what is left, **in the
order they are written**: `faces up largest` is the largest of those that look up, `faces largest up` those of the largest that
look up.

| filter | what it keeps |
|---|---|
| `up`, `down`, `front`, `back`, `left`, `right` | faces that look that way, to 1 degree, or `within` as many as is said: `faces up within 30`. Front is -y and right is +x |
| `looking 1,0,1` | faces that look along a direction, with `within` too |
| `along z` | edges that run along an axis or a direction, either way, with `within` too |
| `highest`, `lowest`, `furthest back` | those whose middle is farthest that way: a way, an axis or three numbers |
| `largest`, `smallest` | faces by their area, edges by their length |
| `nearest 0,0,10` | those whose nearest point is nearest to a place |
| `at 0,0,10` | those whose middle is there, to 0.01 mm |
| `in 0,0,0 to 10,10,10` | those wholly inside a box |
| `of faces up` | the edges or the corners that others have |
| `touching faces up` | faces that share an edge with others, or have a corner that was asked for; edges that end at a corner of others and are not theirs |
| `between faces up and faces front` | the edges with one of each beside them, and the corners in both |
| `not faces up` | all but those |

- **A filter that takes another question takes all that follows it**, up to an `and` or the end. Brackets end it sooner:
  `edges of (faces up) along x`. `and` between two whole questions asks for both: `faces up and faces down`.
- **All that tie are answered.** `faces largest` of a box may be two; a further filter chooses between them.
- `picked` is what is picked now, and what an edit took hold of is picked after it.
- **An answer is never empty.** Where a filter leaves nothing, the sentence says which one and names the three parts that came
  nearest, each with its middle, so that `at` finds it: `Nothing answers "faces up at 0,0,5": the only one of the
  faces left is not "at 0 0 5". It is the face at 0,0,10 looking 0,0,1`. A question that cannot be read says what should be where it went wrong.

**The facts of a part** are the `middle` of all three kinds; of a face also the direction it `looks`, its `area`, the `size` of
the box round it and how many `edges` and `openings` it has; of an edge its `ends`, `length` and the `angle` between its faces;
of a corner how many `edges` meet there. The angle is measured inside the solid: 90 along the edges of a box, 270 along the inner
edge of an L, 180 where two faces lie in one plane. Numbers are told to 0.0001.

### The colours of a group

A group is drawn in a colour of its own or in those of its parts (`Node.own_colors`, `document/colors.sysl`). One made by hand
begins in its own, its first solid part's, and a scripted item in its parts'. **Either way it is one solid with one mesh**, so
nothing else about it is different: selecting, moving, snapping, contact, measuring and export know nothing of it.

- **At the end of the panel** is a row of swatches: the renderer's six colours, and for a group whose parts have more than one colour
  another, striped with them, **Each part's own**. A colour chosen for a group is for all of it and turns its parts' off. Both
  are commands of the document (`set_color`, `show_part_colors`), each one undo step for everything selected.
- **The kernel says what each triangle came from**: a number for every solid it was first given, where that solid stands, and
  whether it was cut out. `color_runs` finds the part that has that solid there, and answers the mesh as runs of triangles, each
  in one tint. The renderer keeps them with the mesh and asks again only for another mesh or other tints. Two parts cut open by
  one box have faces of the same solid in the same place, and those are told apart by whose own faces they lie on.
- **The faces a hole leaves are in the hole's colour**, since they are the hole's faces. Inside a script's part, which has one
  colour, they are in the part's.
- **A part that is a group** shows its one colour, or its parts' where it is told to itself.
- **A scripted item that gives up its script** goes on showing its parts' colours as a group, unless they are all one.
- **Where two parts take up the same room in one plane, the first part's colour is seen**, whatever a parameter is set to
  (`covering.sysl`). Which of the two faces the kernel keeps changes with the shapes, so where it kept the later one the first's
  is drawn over it, a hair nearer the eye. Drawn as things of their own, as `--picture` draws a script's parts, two such faces
  are mixed pixel by pixel.
- **One colour all over**, the group's own: where the group itself is hollowed, since the inside of its walls is no part's;
  where it is a part of another group that does not show its parts'; where it is made an editable mesh; and where the
  kernel names a solid that no part has. A hole is drawn as every hole is. In the slices of `--views` the whole is one solid.

### Pictures on parts

A script's solid may carry a picture, a PNG wrapped round it or laid on it (`.pictured`, `script/picture_words.sysl`). `picture` reads
the file and says how one lies, `document/pictures.sysl` says which triangles show which, and `renderer/pictures.sysl` draws them.

```slate
show(sphere(120).pictured("globe.png", { wrap: "ball" }).turned(0, 23.4, 0))
```

| `wrap` | where the picture is |
|---|---|
| `"ball"` | by longitude and latitude about the solid's z axis, once round and from pole to pole: the left side is at longitude -180, which is -x, the middle at +x, a quarter further at +y, and the top is the north pole |
| `"round"` | once round the z axis, from the same place, and once up the height. The ends show the colour |
| `"flat"` | laid on from above, filling the width and the depth, with its right side at +x and its top at +y. Only what faces up shows it |

- **Options**: `axis`, `"x"`, `"y"` or `"z"`, for another axis than z, where a flat picture on `"y"` is seen from the front and one on `"x"` from
  the right; `turn`, degrees about the axis, a flat picture by quarters only; `repeat`, a whole number or two, across and down, up to 1000;
  and `move`, `[right, up]` in parts of the picture.
- **The place is the solid's own**, in the box it has before anything is cut from it. So the picture is moved, turned, scaled, mirrored and
  jointed with it, in a scene that runs and a film too, and it makes no difference whether the solid is turned before `.pictured` or after.
  A ball stretched into an egg has its map stretched with it.
- **The place in the picture is worked out for every pixel**, from where on the solid the pixel is, and not at the corners. So nothing goes
  through the kernel's joining, a picture does not pinch at the poles or bend with the facets, and a cut leaves the rest of it where it was.
- **Large pictures do not shimmer**: each is kept at half the size, a quarter and so on. How much of the picture a pixel covers is worked out from
  the solid's own place, which has no jump at longitude 180 where the two sides meet, so no line shows there.
- **Clear places show the solid's colour**, and half clear ones a mixture. The light, the creases and the shadow are as they are without a picture.
- **What a cut opens up is plain**, in the colour it would have had: the inside of a solid has no picture. So are the walls of `.hollow`
  and a solid that is used as a hole.
- **In a combination each solid keeps its own picture.** One on a combination is over all of it, in the box of the whole, and hides those
  below it. A picture shows on a group that is drawn in one colour too.
- **A solid that is bent, pulled, made soft or made an editable mesh has no picture any more**, since it is another shape: a picture
  is put on after that. Parts of a hull show none. The slices of `--views` and every exported STL and 3MF have no pictures.
- **Of files only PNG is read**, up to 16384 pixels on a side and 40 million altogether. Every bit depth and kind is shown as 8 bits a channel.
- **Model files' own places in a picture** (`vt` in an OBJ) are passed over. They belong to corners, where these are worked out from
  the solid, so they would be another kind of `Wrap`, with numbers beside the corners.
- **A solid without a picture is drawn by the shaders it always was**, and every solid without one costs one test.

A document holds the PNG as it was read (§ Files). The picture is unpacked once for as long as the document holds the
file, and once more by a thread that joins an item or works out the steps of a played parameter, since it reads the document for itself. A map of 4096 x 2048
pixels in a file of 12 MB makes a `--picture` 0.7 seconds longer.

### Pictures that a script draws

`.pictured` takes a picture that the script draws as it takes a file's name, for the solid and for `glow:` (`script/drawing_words.sysl`; the drawing itself is `drawing/`,
which knows nothing of slate, and how the pixels are held is `picture/drawn.sysl`). So a screen, a gauge or a sign says what the script works out:

```slate
val page = picture(640, 400, "#0b1a12").text(14, 30, "READY", "#7dffa8").rectangle(14, 40, 9, 16, "#7dffa8")

show(box(320, 4, 200).pictured(page, { wrap: "flat", axis: "y", glow: page }))
```

| word | what it draws |
|---|---|
| `picture(w, h)`, `picture(w, h, color)` | a picture of so many pixels, clear or of one colour |
| `.rectangle(x, y, w, h, color)` | from its top left corner |
| `.circle(x, y, d, color)` | about its middle, `d` across |
| `{ outline: 2 }` last | for these two: only an edge so thick, which lies inside of the shape |
| `.line(x1, y1, x2, y2, color)` | 1 pixel wide, or `{ width: 3 }`, with square ends that go no further than it does |
| `.text(x, y, "words", color)` | the first line stands on `y` and begins at `x`. Options: `size`, how high a capital H is in pixels, 1 to 1000, or 10; and `font`, `align`, `spacing` and `line` as `lettering` has them |
| `.picture(x, y, other)` | another picture, or a PNG by its name, at its own size, with its top left corner there |
| `.pixel(column, row, color)` | one pixel |
| `.computed((x, y) -> color)` | every pixel by a function of its column and row, where null leaves it as it is |
| `text_size("words", { size, font, ... })` | no picture: how wide words are, as `width`, how far one line is below another, as `line`, and as `end` where the next letter would begin if the words began at 0, 0, which is where a cursor goes |

- **Places are pixels from the top left corner, x to the right and y down**, and lie between the pixels, so a rectangle with whole numbers has sharp edges. Every other edge is smooth:
  how much of each pixel a shape covers is worked out, not sampled.
- **A colour** is `"#rrggbb"`, or `"#rrggbbaa"` whose last two digits are how solid it is, or a list of three or four numbers from 0 to 255. What is half clear is mixed with what
  is under it. Where the picture itself is clear the solid's own colour shows.
- **Each word answers a new picture** and leaves the one before the dot as it was, so one drawing can be the beginning of several.
- **Text stands on a whole row of pixels and its lines are whole rows apart**, so its foot is sharp; along the line a letter begins at the nearest quarter of a pixel. Lines are aligned by
  where the pen goes and not by the ink, unlike `lettering`'s, so a font of equal widths stands in columns. Tekton has only Barlow built in: a font of equal widths is a file beside the script.
- **The script is the source.** A scripted item's file says nothing of the picture, which is drawn again when it is opened, to the same bytes. A part that is no script's any more, one that was
  ungrouped, has its picture in the file as a PNG with the same pixels (§ Files).
- **Limits**: a side of 16384 pixels and 40 million altogether, as for a PNG; places up to 100000 pixels from the corner; 20000 bytes of words at a time; and for a whole script 400 million pixels
  gone through, counting each thing that is drawn over another. `.computed` has the script's own limit of steps, which ends it at somewhat over a million pixels.

`script/monitor.sl` is a monitor whose lines appear letter by letter before a cursor that blinks.

**Played** (§ Playing a parameter), each step draws its picture anew, and no solid is joined again where nothing else changed. What a picture costs, in processor time on a busy machine, and holds:

| | 640 x 400 | 1920 x 1080 |
|---|---|---|
| drawing, packing and marking a ground with one small thing on it | 1 ms | 10 ms |
| the same full of small text from edge to edge | 3 ms | 24 ms |
| making its smaller sizes and sending it to the device | 4 ms | 13 ms |
| `.computed`, every pixel by a short function | 170 ms | refused: too many steps |
| held, packed, when full of small text | 0.5 MB | 2.7 MB |
| on the device | 1.4 MB | 11 MB |

What it does badly:

- **The steps of a long play of a large screen do not fit.** Every step's picture is kept, and its copy on the device is most of it. 12 seconds are 360 steps: at 640 x 400 that is up to 500 MB, at
  1920 x 1080 4 GB, where 1 GB is the limit, so every fourth step is kept and it plays at 7 a second. The pictures are counted, equal ones once, so the limit holds. The cure would be to keep the
  steps' pictures packed, and on the device only the one that is shown, written over as the play goes on: 11 MB at 1920 x 1080 in the place of 4 GB, for some 13 ms a step.
  `--frames` has all the steps whatever they come to.
- `glow:` with a screen's own picture makes it somewhat brighter than its colours, since what is dark in it is lit as ever. `.glowing(1)` without `glow:` shows the picture's very colours.
- A picture is drawn whole each time, however little is new in it.
- No curves, polygons, turned text or turned and resized pictures. No ligatures or right to left scripts, as in `lettering`.
- A font with no glyph for a character is refused and no other font is asked.

### Parts that glow

A script's solid may have light of its own (`.glowing`, `script/glow_words.sysl`; `Glow` in `document/glow.sysl`):

```slate
show(sphere(20).colored("#ffd080").glowing(1))
show(sphere(20).glowing("#ff8a2a", if time - floor(time) < 0.5 then 1 else 0))
```

- **How much is from 0 to 10.** At 0 the solid looks as it always did; at 1 it shows its colour, or its picture, and no light, crease or shadow changes that;
  between, it is a mixture of the two. Past 1 it is nearer to white, by 1 - 1/amount, as what is too bright for a photograph is. A colour given
  first is what it glows in, in the place of its own; by itself it is a glow of 1.
- **It goes with the solid as its colour does**: moved, turned, joined, cut, mirrored, on a joint, bent by joints, blended and played. In a combination each
  solid has its own, and one on the combination is for those that say nothing; `.glowing(0)` says that a part has none.
- **What a cut opens up glows as the solid does**, unless what cuts has a colour or a glow of its own. A hull glows as its first solid.
- **A picture may have another beside it that says where it glows**: `.pictured("day.png", { wrap: "ball", glow: "night.png" })`. Where that one is black
  the solid is lit as ever, and elsewhere it has light in that one's colour, as strong as that is bright. `.glowing(amount)` makes all of it
  more or less. What a cut opens up has none of it.
- **A part that does not glow is drawn as it was without any of this, byte for byte.** The shaders have one more test.

**It can change**, which is how a lamp blinks:

- **With a parameter that is played** (§ Playing a parameter), from which the script works out the glow or the colour. Each step runs the script, but **no solid is joined
  again where only glow, colour or picture changed**: a run's item has what the one before it was joined to, where all of its parts are the same solids in the same places (`document/sharing.sysl`). What is done again is which colour each triangle has.
  A step that differs from the others in that alone still holds its own copy of the pieces that changed.
- **In a scene that runs**, at no cost in solids, triangles or runs: `glow?name=lamp&to=1` and `color?name=sign&to=c8553d` (§ A scene that runs).

`script/signals.sl` has both: lamps at four rates and a beacon that fades, and `script/signals.txt` for the scene that runs.

**A halo** round what glows makes it read as a lamp. `--halo 0.6` has one in pictures and films, from 0 to 1, and a script's camera takes `halo: 0.6`, which the command
line goes before. Without either there is none. The scene is drawn a second time with nothing in it but that light, which is spread by 1.2 % and by 5 % of the picture's height and
laid over (`sheet/halo.sysl`). It is in the picture and not in the scene: it lies over what stands before the lamp too. The window has none.

What it does badly:

- **It lights nothing by itself.** A lamp that lights the things around it has a light on it as well (§ Lights). It casts a shadow on the ground as any part does, and it darkens
  the creases of what is near it.
- Past 1 nothing but the whiteness and the halo say how bright it is, and a picture has no more than 255 to say it with.
- A halo that reaches the edge of a film's picture, or of a camera's, ends there. In `--picture` the camera steps back until all of it is in, so the part is smaller.
- The slices of `--views`, and every STL, 3MF and OBJ, know nothing of it. A halo is not for `--views`.
- A hole with a colour of its own in a lamp counts as having said 0, so `glow` in a scene that runs lights its walls too.
- The state of a scene that runs does not tell what glows, but for its lights.

### Lights

A light is a point in the scene that lights what is around it (`lens/lamp`, `script/light_words.sysl`):

```slate
room({ light: 0.08, background: "#0b0d12" })
light("moon", { at: [-400, 300, 600], color: "#9fb4ff", strength: 0.5, reach: 2000 })
show(sphere(30).colored("#ffdca8").glowing(1).light("bulb", { strength: 2, reach: 400, size: 32 }).at(0, 0, 150))
show(lamp.light("desk", { along: [0, 0, -1], cone: 105 }).set({ turn: 20 }))
```

| word | what it does |
|---|---|
| `light(name, { at, to or along, up, color, strength, reach, size, cone })` | a light that stands still in the scene. It needs no `show` |
| `.light(name, { at, ... })` on a solid | one that goes with the solid, `at` being in the coordinates the solid is in there. It comes after `.colored`, `.glowing` and what else is for a solid, since what it gives is a machine with no joints, which `.at`, `.turned` and `show` take |
| `.light(name, { on, at, ... })` on a machine | one on the part `on`, or the one added last, as for `.camera` |
| `room({ light, background })` | how much of the scene's ordinary light there is, from 0 for none to 1, and what is seen where there is nothing. A script says it once |

- **`strength`** is 1 unless said, from 0, for a light that is off, to 100. **At 1 it shows a surface in its own colour a quarter of its reach away**, where that faces it. Nearer is brighter and farther darker, by the square of the
  distance, and gently to nothing at the end of its **`reach`**, 500 mm unless said and at most 100 000: `strength * (0.25 / part)² * (1 - part⁴)²`, where `part` is the distance divided by the reach. So twice the reach is a lamp that lights
  a larger room and not a brighter lamp.
- **`size`** is how large across the ball is that the light comes from, 10 mm unless said and no more than a twentieth of the reach then. A larger one has softer edges to its shadows. **Nothing inside that ball casts a shadow**, so a bulb's own
  glass does not if the size is as large as the bulb.
- **With `to`, a point, or `along`, a way, it shines in a cone**, `cone` degrees wide from side to side, 1 to 170 and 60 unless said. The middle of it has all of the light and the rim less and less. Without them it shines all round.
- **A glowing part lights nothing unless it has a light too.** `.glowing` says how a part looks, and a light needs a place, a reach and a size, which would be guesses from a shape; each costs time and there is an end to how many there are, so a
  sign of a hundred glowing letters must not become a hundred lights; and a script that glows is drawn as it was. The word is the same one on a solid, on a machine and by itself.
- **Lights add up as light does.** The sum is worked out in numbers that go with the light and not in those of a picture, of which twice as much is not twice as bright. What comes to more than half of white goes ever nearer to white and never to the
  end of it, so nothing is burnt out to one flat patch. `room`'s `light` is in the same numbers: 0.25 is a quarter of the light, and looks half as bright.
- **It goes with what carries it** as a camera does (§ Cameras in the scene): a joint, `.at` and `.turned`, and the item in a document, moved, grouped or played. A stretch leaves its reach and size.
- **A script has up to 16 lights**, and a scene of several scripts up to 64 that shine. Past the 16 the script is refused, and past the 64 a picture is, each in a sentence; the window shows the first 64. One that is off is none.
- **Several scripts in one document**: the darkest `light` holds and the first `background`. Two lights by one name are `a` and `a 2`.
- **A scene without a word of this is drawn as it was, byte for byte**, and so is one whose lights are all off in a `room` of 1.

**It changes as glow does**: with a played parameter, from which the script works out a strength or a colour, and no solid is joined again for it; and in a scene that runs by `light?name=desk&to=0&in=0.5` (§ A scene that runs).

**On the command line** `--light 0.1` and `--background 101018` go before what the script says, with `--picture` and `--frames`. `--report` ends with the `lights`, where there are any. A camera's own `background` goes before the room's.

**In the file** there is nothing new. Lights are the script's, as cameras are, and are there again when the file is opened. So Ungroup and Edit Mesh, which drop the script, drop them.

**Shadows** are in pictures, films and what a camera sees, always, however dark the creases are. Each pixel looks for the ball of each light through the trees that the creases use (`renderer/lamp_shaders`, `seen_of`): 32 ways, and the four
pixels that are averaged into one have different ones, so 128. They are the same ways everywhere, so a soft edge goes over in even steps, has no grain and does not stir in a film. A ball that stands half under the horizon of a face lights
it by half of itself, which makes the edge of the lit side of a round thing soft. `seen_of` takes any ball: one far off and large is the sun, or the scene's ordinary light.

**The window has the lights and no shadows.** A frame of 2560 x 1600 of the desk lamp takes under 1 ms of the device with none, one or four lights, no more with four than with one. Shadows for it would take some 230 ms with one
light and 370 ms with four, hundreds of times what there is. A picture of 1280 x 860, with the program's start, takes 0.8 s with none, 1.4 s with one and 1.6 s with four.

`script/desk_lamp.sl` is a desk lamp with a jointed arm in a dim room, with sliders, a sweep to play and a camera.

What it does badly:

- **Light does not come back from what it falls on.** What only the ceiling or the desk would light is as dark as the room, so the inside of a shade and what is in a shadow need a little of `room`'s `light`. Coloured things throw no colour on others, and nothing shines or mirrors.
- **In the window light goes through walls**, and a lamp's shade holds nothing back: only its cone does.
- **The ground of a picture takes no light**, since it is clear there: the black of `--shadow` and `--contact` neither gets brighter nor has the shadows of these lights. A scene with lamps needs a floor or a desk of its own. The ground of the window is lit.
- The scene's ordinary light still casts no shadow of one part on another.
- A solid of few flat faces shows them more under a near lamp than under the ordinary light. More `sides` is the cure; a surface that is smooth has none of it.
- A light whose ball is partly inside a part that is larger than it, as a bulb larger than `size`, is shut in by that part.
- What hides a light far thinner than the light's ball, as a wire before a large lamp, has a shadow in a few faint bands.
- `.light` on a solid makes a machine, which `+`, `-` and `.colored` do not take: it comes last.
- `--views`, which is for the shape, has neither lights nor `room`, and every STL, 3MF and OBJ knows nothing of them.

## Files

A document is saved as plain text in `sh.sysl.tekton.files`: HOCON whose first line is `tekton = 2` (`3` when it holds
an intersection, a hollow shell or Rigid off, `4` when it holds an exact colour, `5` when it holds a sketched shape, `6`
when it holds a loft, `7` when it holds a scripted item, `8` when it holds a mesh, `9` when a script holds a model file, `10` when it holds an
editable mesh, `11` when a script holds a data file, `12` when a group says whether it shows its parts' colours, `13` when a group is the hull of its parts, `14` when a script holds a file of any bytes or a part has a picture), the format version, read by itself before anything else, so a
newer format is told "too new" whatever else it holds. It holds the tree, `next` (the id the next node gets) and `last`
(what the next shape is placed beside). Meshes are derived, and the selection and the history belong to a session. Every
number is written as the shortest text that reads back as the same value, so a saved document comes back bit for bit. A
round shape writes its `segments`; format 2 added them, and a format 1 file still opens, its round shapes at the default
64. A shape with a hole clearance writes `clearance` in millimetres, and one without says nothing. A box or cylinder
with finished edges writes `edge_radius` in millimetres and, when chamfered, `edge_style = chamfer`. A document with
Rigid off writes `rigid = false`; format 3 added it, and a file that does not say opens with Rigid on.

**A scripted item is written as its script, not as its parts**, and opening the file runs it, in the same restricted
interpreter as any script:

```
    kind = script
    name = "hook.sl"
    values {
      "width" = 40.0
    }
    source = """val width = param("width", 30, { min: 20, max: 80 })
show(box(width, 70, 5))
"""
```

- The source stands between the quotes as it is, not indented, so it can be read and changed by hand, and comes back
  byte for byte: tabs, line ends, `${`, a last line with no end. Only a source that itself holds `"""` is written as one
  quoted line with escapes.
- `values` holds only what differs from the script's defaults. A value the script does not take is kept in the file and
  not used, so nothing a person wrote is lost.
- `next` is the first id after the ones written, since parts get theirs on opening.
- **A script that fails does not stop the file from opening.** The item is there with its source and values, stands with
  no parts and says why, and saving writes it back unchanged. An export, the views, a picture and a report of the
  document are refused with that reason. A corrected value or source brings it back.
- **Opening runs scripts for at most ten seconds** (`OPENING_SECONDS`), looked at before each one, so the last to start
  may end after them, within the limits of one run (§ Scripting). Equal scripts with equal values run once. Those left
  say they were not run, as a failure does.

**A mesh is written as a node and a shape**, and the shapes stand after the nodes, each once however many meshes are made
of it (`files/shapes.sysl`):

```
    kind = mesh
    name = "bracket"
    mesh = 1
  }
]
meshes = [
  {
    id = 1
    numbers = f32
    positions = "AAAAAAAAAAAAAAAAAAAAAAAA..."
    triangles = "AAAAAAEAAAACAAAA..."
  }
]
```

- `positions` is three numbers a corner in millimetres, and `triangles` three corners a triangle, from 0 and
  counter-clockwise seen from outside, each packed little-endian and written in base64. A corner is an unsigned 32 bits.
  A position is an `f32` where every number of the shape is exactly one, as all of an STL's are, and an `f64` otherwise,
  and `numbers` says which. So every number comes back bit for bit, and the same solid with it.
- **None of it is taken on trust.** Base64 that is none or is cut short, a length that does not come out, a number that is
  not finite or is past 1000 km, a corner that is not there or that no triangle has, a surface that is open or encloses
  nothing, more triangles than a model file may hold, a mesh made of a shape that is not there and a shape nothing is made
  of are each refused with their line.
- A ball of a million triangles is 24 MB, written in 0.05 seconds and opened in 0.9; one of a hundred thousand is 2.4 MB
  and opens in 0.1.

**An editable mesh is written as a node and a skin** (`files/skins.sysl`), and the skins stand last, each once however many
meshes are made of it. It is text a person can read and change:

```
    kind = editable_mesh
    name = "Box"
    skin = 1
  }
]
skins = [
  {
    id = 1
    corners = [
      [0.0, 0.0, 0.0]
      [10.0, 0.0, 0.0]
      [0.0, 10.0, 0.0]
      [0.0, 0.0, 10.0]
    ]
    faces = [
      [[0, 2, 1]]
      [[0, 1, 3]]
      [[1, 2, 3]]
      [[0, 3, 2]]
    ]
  }
]
```

- A corner is millimetres in the item's own space. A face is a list of loops of corners, from 0 and counter-clockwise seen from
  outside, and those after the first go round its openings, the other way. Corners and faces keep their order, and every number
  comes back bit for bit.
- **What an edit promises of a skin is asked again of one that is read.** A corner that is not there or that no face has, a face
  that is not flat, a surface that is open, inside out, or touches or passes through itself, a number that is none, and more
  faces than can be edited are refused with their line.

**The model files of a script are written with the document** (`files/held.sysl`), each once however many scripts hold it,
between the nodes and the meshes:

```
    name = "motor_mount.sl"
    models = [1]
    source = ...
  }
]
models = [
  {
    id = 1
    name = "parts/lid.3mf"
    format = 3mf
    notes = [
      "Left out 1 triangle that was there twice"
    ]
    parts = [
      { mesh = 1, name = "Lid", color = "ff0000", at = [0.0, 0.0, 4.0], turn = [1.0, 0.0, 0.0, 0.0], scale = [1.0, 1.0, 1.0] }
      { mesh = 2 }
    ]
  }
]
```

- That is all that reading the file answered, in the file's own numbers and before any `unit`, so the script makes the same
  solid of it again in every bit and prints the same: the format, since a 3MF says its unit; the notes; and of each part
  its shape among `meshes`, its name and colour, and where it stands. What a part has not is not written, nor a place that is
  the origin. A shape is stored once, whether a script, a mesh or both are made of it.
- **Where a script holds a data file the list is `files`**, in the document and in the script (`files = [1, 2]`), and holds models
  and data alike. A data file is its `id`, its `name` and its `text`, byte for byte, in the three quotes a script's source has:

  ```hocon
  files = [
    {
      id = 1
      name = "wing_rib.csv"
      text = """x,y
  1.00000,0.00126
  """
    }
  ]
  ```

- **A file of any bytes stands in that list too**, for a word that reads what is neither a model nor text, a font for one. It has
  its `bytes` in base64 where a data file has its `text`, goes by the same rule for its name, and counts against the same limits:
  16 MB for one, and 64 MB for a script with its data files.
- **A picture a script puts on a part** is such a file, and nothing is written of it but the file, since the script puts it on again. A part that
  no script makes, as after Ungroup, says its own: `picture = { id = 1, wrap = flat, axis = x, turn = 0.0, repeat = [2, 3], move = [0.5, 0.0],
  back = [false, true, false] }`, where `back` is the axes it is mirrored on, and the document has a list `pictures` of an `id` and its `bytes`, once
  for each picture however many parts have it. One that a script drew is a PNG made of its pixels there. A picture that nothing has on it, one that is not there and one that is no PNG are refused.
- **How a part glows** is the script's too. A part that no script makes any more has `glow = { amount = 0.3, color = "ffd080" }`, the colour only where it glows in
  another than its own, and its picture a `glow = 2`, the `id` of the one that says where. Either makes the file format 14, as a picture does.
- **Opening reads no model and no data from the disk.** A name the document has nothing for is the script's failure, like any other.
- A name no script could give (one with `..` in it), a model that is not there or that no script holds, two of one name in one
  script, a place that is none, and models that place more than 100 million triangles altogether are refused with their line.

A bad file is refused with its line and the problem, and whatever is open stays as it was. That covers more than
syntax: an id used twice, a transform no edit could make, groups nested past 128, a group the kernel cannot
join. A document that would be refused is not written either.

**Saving is atomic**: the text goes to a name beside the target and is renamed onto it, so a failure leaves the
old file whole, and the panel says why.

**Unsaved means different from what the file holds**, compared by value, so undoing back to what was saved is
clean. The window's title is the file's name, or `Untitled` before it has one, then `— Tekton`, with `• ` in
front while anything is unsaved (`window_title`); the panel shows the file's name under its heading. New, Open,
Quit and closing the window ask first, in the system's own message box attached to the window: Save, Don't Save
or Cancel, with Return as Save and Escape as Cancel. What an answer means is a pure function (`unsaved_answer`):
a box closed without a choice is Cancel, and a box that could not be shown is Cancel too, with the reason in the
panel. The box holds the whole application until it is answered, the control socket included. Closing the window
sends two events, and only the first in a frame asks. Save with no file yet goes through Save As, and if that is
cancelled or fails, what was going to happen does not.

Open has no undo to offer: it clears the history and frames the camera on what it loaded. `tekton <file>` opens a
file at startup; a bad one is reported and it starts empty, with no file, so Save cannot overwrite it.

File dialogs are SDL's. What an answer means is a pure function (`open_answer`, `save_answer`), and while a dialog
is up nothing behind it takes input, because what it answers was asked about this document. The dialogs and the
question are given the window `syslui-sdl` opened (`window()`), so they belong to it.

**A model file opens as a new document that holds it**, selected, from File → Open, whose dialog shows both, or as
`tekton part.stl`. That document has no file, so Save asks where. A document is never saved under a name that ends as a
model's or a script's does: the answer is refused with a sentence, so what was read is not written over. The question
about a model's unit (`unit_answer`) is a box of the same kind as the one about unsaved changes. A shot, a hidden window
and one driven over a socket have nobody to answer it, so nothing is asked there: the numbers are millimetres unless
`--unit` says otherwise, and what would have been asked is in the notes, or at the end of the refusal.

## Sketched shapes

The outline is `sh.sysl.tekton.profile`, and a shape made from one is a node of the document like any other
(`Operation.Sketch`, `document/sketch.sysl`), saved in its file.

**In the window**, the library's From an outline section adds one from a ready-made outline: Extrusion an L-shaped
bracket, Revolved shape a vase, Loft a square that rises to a circle, and **Draw** opens an empty sheet for one of your
own. The panel then changes it: an extrusion's Height in millimetres and Top size in percent (100 is straight, 0 a
point), a revolved shape's Turn in degrees, a loft's Height, and for all of them the Outline as text (a loft has two,
Bottom outline and Top outline), to edit or to paste over with a path from a
drawing tool. Each change is one undo step, and one the document refuses leaves the shape as it was and says why. Height
is as seen: a shape stretched by its size shows and takes the stretched height, so it always agrees with the size.

**Edit outline, or a double click on the shape, puts its outline on the drawing board** in the place of the 3D view: a
flat sheet seen straight on, x right and y up, on a millimetre grid. A click selects a corner, an edge or, inside it, a
whole loop. A dragged corner, handle or arc moves or bends; a dragged line, curve, circle or inside takes its loop
along. A double click or an Option click on an edge puts a corner there. Points go to the toolbar's Snap step or in line
with another corner, which a thin line shows, and freely with Shift. The toolbar makes the selected edge a line, an arc
or a curve and the selected corner smooth or sharp, and the panel takes numbers: a corner's X and Y, a line's length, the
radius of an arc or a circle, an upright rectangle's width and height about its lower left corner. A revolved shape's
axis is drawn heavy and the side left of it shaded, since nothing can go there.

The toolbar's buttons have words beside their glyphs wherever all of them fit, and in a narrower window only the tools do.

**A loft has a button for each of its outlines**, Edit bottom and Edit top, and a double click opens the bottom. The panel
says which one is on the board, and the other is drawn behind it as a thin faint line: it cannot be taken hold of, but
points go in line with its corners too. One is drawn at a time, so Done or Cancel comes before the other. Outlines that
are fine by themselves may still not join; Done then says why, and the board stays open with the drawing.

**An extrusion becomes a loft by Different top…**, beside its Top size. The board opens with the top it has, and Done with
another makes the loft, as one undo step; Done with nothing changed leaves the extrusion. A Top size of 0 is a point and
has no such button. Nor has a box or a polygon prism, whose panel has no room for it in a small window: with its outline
edited it is an extrusion, and has it then.

**The outline of a shape that is spun is half of it, seen from the side**, and the panel says so while one is on the board.

**A palette shape's outline is edited the same way**, so a cylinder can be given a waist or a flared foot. The board opens
with the outline the shape has at its real size, and the shape stays a palette shape until Done with another outline makes
it a sketched one, as one undo step: in the same place, at the same size, with its colour, its shell and its place in its
group. Undo gives the palette shape back.

- A cylinder, cone, sphere, half sphere, tube or torus is a revolved outline, a cylinder's rounded or chamfered rims in it.
  One stretched to an oval takes its size along x, and the rest of the stretch stays with the shape. One squashed in height
  has curves where a round one has arcs.
- A box, pyramid or polygon prism is an extrusion, the pyramid's top 0. A prism's sides become its corners.
- A wedge, a box with finished edges and a group have no outline to edit.
- A hole with a clearance is refused until it is 0, since a sketched shape has none. So is a shape with an open top that a
  sketched one would open less widely: a sphere, half sphere, cone, torus or pyramid, or a cylinder whose rims are rounded
  or chamfered.

The solid is the same but for the facets of a sphere (0.2% of its volume at 64 segments) and of a torus (1%, its tube
having all the segments and not three eighths of them), and a shell's wall, which is exact where the palette's half sphere,
pyramid, tube or polygon prism has one up to 4.8% thicker, and even all round where the palette's is thinner between the axes of a
stretched shape or by the facets of a round one (0.1% at 64 segments).

**Four tools draw and edit alike, on a new sheet and on an outline there is**, so an opening is a loop drawn inside
another. One is always taken up, by the toolbar or by its key:

- **Select** (V) does all of the above.
- **Pen** (P) places a corner with a click and a point on a curve with a drag, which pulls its handles out. A line runs to
  the pointer with its length beside it. Shift keeps it straight across or straight up from the last point. A click on the
  first point, which is marked when the pointer is near enough, or Enter closes the loop; Backspace takes back the last
  point, and undo goes point by point. A loop left open stays while another tool is used, and the pen goes on with it.
- **Rectangle** (R) is dragged from one corner to the opposite one, with Shift a square.
- **Circle** (C) is dragged from its middle outwards, its radius to the snap step.

A finished loop is selected and Select taken up, so its numbers are in the panel at once. Loops may cross or lie apart:
the sheet shows filled what will be solid.

**A new outline is made into a shape in one of two ways**, chosen in the panel: **Pull up**, 10 mm high, or **Spin**, all
the way round the axis. Spin turns the axis on, and nothing drawn is moved: what is left of it is said, and Done waits
until it is moved or Pull up is chosen again. Done adds the shape as one undo step, placed and selected as the library's
are; Cancel adds nothing.

**The document does not change while an outline is drawn.** Undo, Redo, Delete and the arrows work on the drawing, and
every command that would change the document or its selection is off. **Done** gives the shape its outline as one undo
step, or none if it is the same; it is grey while the drawing is no outline, and its tip says why. **Cancel** drops the
drawing. Escape gives up a drag, then with the pen the open loop, then the tool, then the selection, and leaves the board
only if nothing would be lost: with a loop open or anything changed it says to press Cancel. Save writes the document as it stands,
without the drawing; New, Open and Quit drop it once they go ahead; and a file changed on disk is looked at after.

**An outline is one or more closed loops in millimetres, x right and y up**, made of straight lines, circular arcs and
cubic curves. A loop inside another is an opening (the even-odd rule), so which way a loop winds does not matter. It
is a value: it cannot be changed, only replaced, and two are equal when they hold the same numbers.

**Its text is a subset of an SVG path**, because every drawing tool and every AI knows that. Every path command reads,
absolute or relative, and three things differ: y is up, so an arc's sweep flag 1 is counter-clockwise as seen; arcs are
circular only; and every loop ends with `Z`. It is written one way only, as absolute `M L C A Z` with the shortest
numbers that read back the same, so an outline comes back bit for bit. A bad text is refused with the position and the
problem. An outline reaches at most 10 000 mm from the origin and has at most 10 000 edges.

**A loft runs from one outline at the bottom to another at the top** (`sh.sysl.tekton.loft`), and this is the rule of the
solid: both ends are exactly the outlines, and each edge of one is joined by a flat triangle to the corner of the other
that faces the way the edge does. So a square to a circle has four flat sides and a quarter of a cone at each corner, two
outlines with no dents make their hull, and an outline to itself at another size is the tapered extrusion. Where an
outline has a dent, what is near counts too, once both are laid middle on middle at one size. Openings go to openings,
each to the one nearest in the same way. How an outline was drawn does not matter, and a small change of it is a small
change of the solid, except where two ways of joining are equally good. A loft is refused, in a sentence, where the ends
have different numbers of shapes or openings, where it is not clear which goes to which, where an outline crosses or
touches itself, and where the sides would cross at any height, which is worked out exactly and not at some heights.

**The rules of drawing and editing an outline with a mouse are in `sh.sysl.tekton.draft`**, which knows of no window. What
the pointer does with them and what the drawing board shows are in `sh.sysl.tekton.board`, which knows of none either:
it turns points of the screen into millimetres, picks what a press takes hold of, and answers the picture as plain
paths, which `interface` paints. A draft may be unfinished or wrong for the moment, and says why it is not an outline.
Moving a corner takes its edges along: a curve's handle there moves with it, and an arc keeps its angle, so it looks the
same at another size. Handles in line across a corner stay in line. An arc is bent by its middle, and is a line when
pulled within a hundredth of a millimetre of straight. A corner put into an edge does not change the shape, and one
taken out leaves a curve between two curves, an arc between two arcs of one circle, and otherwise a line; a loop left
enclosing nothing goes. A point goes to the grid, or, more strongly, in line with another corner. A whole drag is one
undo step. For an outline that will be turned, nothing can be taken left of the axis: points are held at it, and an arc
is held to where it touches.

**A sketched shape is made from an outline in one of three ways**:

- **Extrude**: a height from 0.1 to 10 000 mm, and how big the top is compared to the bottom, up to 10 times: 1 is
  straight, 0 is a point. The top shrinks about the middle of the outline's box, wherever the outline was drawn.
- **Revolve**: turned about the outline's y axis by 1 to 360 degrees. x is the radius, so an outline reaching left of
  the axis is refused.
- **Loft**: the outline is the bottom, and another is the top, at a height from 0.1 to 10 000 mm. Both are drawn about one
  origin. Two that cannot be joined are refused by whichever command asked for it: adding the shape, either outline, the
  height or the segments.

**`set_top_outline` changes the outline at the top.** On an extrusion it makes a loft of it, as high as it was, unless the
outline is the one its top has already (`top_outline_of`: its own at its Top size). A box or a polygon prism goes the same
way at its real size. An extrusion or a pyramid that ends in a point has no top outline, and nor has any other shape.
Joining outlines can take a second, so what an outline makes is kept with the node: a command joins them once, and
moving, stretching, reflecting or hollowing the shape not at all.

Its size is the outline's real millimetres, not the palette's 20 mm box, and the shape keeps its outline, so it can be
edited again (`set_outline`, `set_making`). The outline's origin is the node's, so an edit leaves what it did not change
where it was. `segments` are the sides of a whole turn, both for the outline's arcs and for a revolve. An outline that
makes no solid is refused and never enters the document.

It moves, resizes, groups, cuts, splits, mirrors and hollows like any shape, with two differences: a side may be from
0.1 to 20 000 mm, where another shape's is from 1 to 4000; and it takes no hole clearance, since stretching its box
would not grow it evenly.

**Hollowed, a sketched shape's wall is nowhere thinner than asked, and exact wherever its cavity can be built**
(`document/cavity.sysl`). A straight extrusion's is its outline moved in by the wall, between a floor and a roof. A
turned one's is its outline moved in and turned the same way, the wall measured between the flat sides, the axis no
wall, and each end of a part turn a wall of its own. Any solid without a dent, such as a tapered box, a square that rises to a
circle or a flared vase made oval, has what is behind all its faces, each moved in by the wall. These take milliseconds and
are as smooth inside as outside. The others are eroded by a ball, their wall up to 4.8% thicker and exact at level
faces: a tapered extrusion or a loft with a dent or an opening, and a turned shape with a dent made oval (up to two seconds).

**Hollowed with an open top, a sketched shape opens only by what its cavity is at its own top**: its topmost
section is carried up, not the whole cavity, so a bottle keeps its shoulders and its neck.
**Sides that lean in over the mouth narrow it, so the wall is as asked up to and including the rim** (`document/mouth.sysl`):
the mouth is what the cavity would be if the solid went on straight up from its own level top, and at the rim it is the
top's outline moved in by the wall. A step or a groove in the top is a side too. It is exact where the cavity is, cut by a ball elsewhere, and adds
some hundredths of a second for a loft, up to about a tenth for one with a dent. Sides that stand upright or flare leave the mouth straight. A top no
wider than its two walls stays closed. A top that is not level, a dome's or one a little crowned, has no rim to stand a wall beside: its sides are its top. A dome
has no section at its very top and opens by the one a tenth of the wall lower, a small hole. Of several necks only the
highest opens. Nothing standing more than a twentieth higher above the cavity's top than the wall is thick is cut away: over a neck too
thin to be hollow, a sharp point or a ridge the shell stays closed, and the commands that would open it refuse with a
sentence (Hollow…, the wall field and Open top). A shape sized down to that, or read so from a file, keeps `open_top`
and is built closed.

**In a file** it is `kind = extrude`, with `outline`, `height` and, unless it is 1, `top`; or `kind = revolve`, with
`outline` and, unless it is a whole turn, `angle`; or `kind = loft`, with `outline`, `height` and `top_outline`.

## A file changed by another program

The window looks at its document's file once a second (`look_at_file`), and takes what another program wrote there: a
script that makes the model, or an editor. The view and the selection stay, and it is one undo step. Edits that are
not saved are never replaced; the panel says the file changed, and Save or Open settles it. A file that cannot be read
changes nothing and says why. A drag, a field being typed in or a dialog puts the look off.

Nodes read from a file are new, so they share what the kernel derived for equal nodes, among themselves and in the
document they replace (`shared_items` in `sharing.sysl`): only what changed is built again. A scripted item's next run
uses the same. A script another program put a mistake in is a change like any other: the item says why.

## Export

**File > Export Picture…** and **Export Picture with Shadow…** write a PNG of the model alone (`write_picture` in
`sheet`), from the way the viewport looks, framed and then trimmed to the model. The ground is clear, so it prints or
lies on any page. The model is drawn over white and over black, and how far the two differ at a pixel is how clear it
is, so soft edges and the shadow are exact. Loose holes are left out. `--picture`, with `--shadow`, does it with no window.

### Creases

Pictures, films, what a camera in the scene sees and the sheet of views are darker in creases, recesses and where things come close to one another
(`creases.sysl`, `crease_shaders.sysl` and `tree.sysl` in `renderer`). The window is not.

- **It is worked out from the triangles themselves.** From each of the four pixels that make one of a finished picture 128 ways are looked, half of them into the
  surface, and each that is free is followed to the first face in its way. Counted by the cosine to the surface, what is met at a distance t darkens
  by (1 - t / reach)², so what is farther than the reach does nothing, and the change is soft. The renderer asks the shader to do it: the
  triangles are in trees of boxes in textures, one tree a mesh, which stays for as long as the mesh does, and one of the things that stand in the scene.
- **Nothing is taken from the picture**, so there is no halo round a thing before something far off, and the clear edge is as it was. The 512 ways are the same for every
  place of the scene: there is no grain, and nothing stirs when the view turns. A flat or round thing alone is the same to the last bit.
- **The back of a face is passed through**, as it is not drawn, and a face that turns by less than some 15 degrees from the one it is seen from is taken for the same surface
  going on, by 30 for another. So the facets of a round hollow make no marks. Detail finer than a pixel is left out.
- **Light comes back from what is near** in the colour of the surface: what is left of it is (1 - d) / (1 - 0.6 c d) for a darkness d and a colour c, so white goes
  a little grey and red a deeper red. That is at a strength of 1; 0.8 is usual, and 0 is the picture as it was without, byte for byte.
- **The reach** is 0.15 of the diagonal of the box round all that is drawn, in the window's millimetres, 15 for a part 100 across. A film keeps one reach
  for all its pictures, that of everything in any of them.
- **The ground counts where it is drawn**: under the sheet's panels, and in a picture with `--shadow` or `--contact`. Seen from below it is not there.
- `--creases 0.5` sets the strength, from 0 to 1, and `--creases 0.5,20` the reach too. A script's camera takes `creases: 0.5`, which the command line goes before.
- **`--contact`** has the ground at z = 0 darker under what stands on it or near it, by the same rule at a strength of 0.6: black that shows what is under it. `--shadow` is what the
  light casts, as it always was, and either goes with or without the other and with `--creases 0`. A thing that hangs higher than the
  reach has none. The ground is always at z = 0, as it is for `--shadow`: a thing that goes below that is cut by it, and the dark is round the cut.
- **It takes time**: about 0.2 s for the trees of 300,000 triangles and some 100 million looks a second, which is 2.5 s for a figure that fills a picture of 2800 x 1900 and 0.5 s for a small part. It is done in
  pieces of 512 x 512 pixels, so that the device answers others in between. The window would need it in some 10 ms, so there it is left out.

An item's colour is a `tint`, a turn round the renderer's own six, or an exact `color = "9298a0"` in its place, which
makes the file format 4. The panel sets one of the six; an exact colour comes from a script, a model file or a hand-written
file. A group drawn in its parts' colours says `own_colors = true`, and a scripted item that is not says `own_colors = false`.
Either makes the file format 12, which a Tekton from before refuses as too new, and one that is as its kind begins says
nothing and is written as it was. **A scripted item in an older file shows its script's colours**: its `tint` or `color` was put
there when it was added, since no panel could set one, and one written in by hand cannot be told from that.


**File > Export STL…** writes what a slicer is sent, in `sh.sysl.tekton.export`: the document's one final solid
(`Document.final_solid`): every solid on the ground joined, each group with its own holes cut. A hole standing
loose on the ground is not written and cuts nothing, however it overlaps a solid. It is binary STL in millimetres: an 80-byte header that says
Tekton (and so never begins with `solid`, which marks a text STL), the triangle count, and each triangle's unit
normal and three corners, counter-clockwise from outside, as the kernel's own little-endian `f32`s.

A document with nothing to send says why in the panel before any dialog, and nothing is written: one a file
would refuse (a group with no solid part, one the kernel cannot join, one whose holes cut all of it away), or one
with no solid at all (loose holes alone are nothing, the same as an empty document). The file is written atomically like a save, so a failure leaves the old one whole. The
dialog filters for `.stl`, and the answer gets `.stl` added unless it already ends that way in any case
(`export_answer`), since a slicer goes by the extension. **An export is not a save**: the document keeps its file
and its unsaved mark.

**File > Export 3MF…**, right after it, sends the same solid as 3MF, with the same refusals, the same atomic
write, a `.3mf` filter and `.3mf` added the same way. A 3MF file is a zip (packed by `sysl-lang/zip`) of three
parts, each deflated: `[Content_Types].xml` (`content_types_part`), `_rels/.rels` (`relationships_part`) and
`3D/3dmodel.model` (`model_part`), the model in millimetres, each distinct position once with indexed triangles,
and one object named after the file, XML-escaped (`three_mf_bytes`). Every entry carries the earliest DOS time
and nothing from the clock, so one document exported twice is the same bytes. The build item's `transform`
moves the solid by half the printer's width and depth (`bed_offset`), so a 3MF opens in the slicer, whose origin
is the bed's front-left corner, exactly where the parts sat on Tekton's centred bed; an STL has no placement and
is written unmoved, since a slicer centres it.

## Reading model files

`sh.sysl.tekton.models` reads the files other programs write, STL, OBJ and 3MF, into solids the kernel can use.
`read_model(name, bytes)` answers a `Model` or one plain sentence saying why not. It touches no disk and no document:
putting what it answers on the ground is for whoever asked, and so are which way is up, centring, and asking about a
part of 0.05 mm or 25 m, for which the model answers its `bounds`. `in_unit` makes the model what it is when the file's
numbers are centimetres, inches or metres, with a note that says so.

**A shape it answers is always a closed solid the kernel took, and nothing was done to it that a note does not say.**
A mesh whose edges already pair is not touched, down to the numbers of its corners.

**What is read.** Everything becomes millimetres. An STL and an OBJ have no unit, and theirs are taken as millimetres.

- **STL**, binary or text. Which it is goes by the length and not by the word `solid`, which many binary files begin
  with. Normals and the two spare bytes are ignored. Each `solid` of a text is a part.
- **OBJ**: corners, and faces of any number of sides, concave ones too. Each `o` is a part, or each `g` where there is
  no `o`. Texture and normal numbers are passed over; materials are ignored with a note.
- **3MF**: every unit, build items with their transforms, components inside components, names, a base material's or a
  colour group's colour where a whole object has one, and models in several files (the production extension). Each mesh
  a build item reaches is a part with a `Place` (scaled, turned, moved, as a document's transform is), and copies share
  one shape. A copy that is mirrored or slanted, which a place does not hold, gets a shape of its own. Supports,
  surfaces, and the modifiers PrusaSlicer adds to a mesh are left out with a note. A file that says it needs an
  extension that is not read (lattices, slices, encryption) is refused.

**What is mended**, each with its note:

| what is wrong | what is done | how much |
|---|---|---|
| corners at the same place | made one, with no note, since an STL has nothing else | equal numbers only |
| corners that nearly meet, at open edges | made one, if fewer edges are then open | 0.00001 of the part's diagonal |
| triangles with no area, or there twice | left out | |
| triangles facing against their neighbours | turned, the fewer to the more | |
| a part, or a piece of one, inside out | turned | |
| a crack with no width | closed | no wider than 0.00001 of the diagonal, however long |
| a small hole | closed with a flat patch | up to 0.05 of the diagonal across, and all holes together leaving no more than 0.001 of the volume unknown |
| pieces that pass through each other | joined by the kernel, so nothing is counted twice | |
| pieces that only close together (a group for each face) | read as one part | |

The volume a hole leaves unknown is its area times half its width, since a surface seldom leaves the patch over it by
more. That second limit is what keeps a tube or a cup drawn as a sheet from being made a rod or a block, and it is why
a note is enough for what is closed.

**What surfaces mean together.** One facing outwards is solid inside and one facing inwards is a hollow, and a place
is solid if more make it so than take it away, as a slicer has it. Pieces that touch at a corner, an edge or a face
stay as many pieces: where four or more triangles meet at an edge they are paired by the solid between them.

**What is refused**, with what is wrong and about where: a flat sheet, a hole too large to close, three surfaces at one
edge, a surface with one side, a surface that encloses nothing. Where a file has other parts that are good, the bad
one is left out and the first note says so, in capitals. **One wrong thing is kept with a warning**: a surface that
passes through itself, whose volume may then be wrong, since no rule says what was meant and most such files are used
as they are.

**Limits.** 1 GB of file, or of what a 3MF unpacks to; 5 million triangles read and 20 million placed; 10 thousand
parts; 20 thousand separate surfaces in a part; 1000 km from the origin. A ball of a million triangles takes 1.5 to 3
seconds and 0.8 to 1 GB to read, by format, and four million takes about four times that. The file is never trusted: numbers that are
not finite, indices out of range, sizes that lie, objects made of each other, and a file cut short at any byte are
answered with a sentence, and an XML entity is neither expanded nor fetched.

## Surfaces as they were drawn

`sh.sysl.tekton.surface` holds a mesh one wants to work on as somebody drew it, where `models` holds what can be printed.
A `Surface` is corners, faces of three or more corners, and named groups of faces. **Corners and faces have the numbers
the file gave them**, counted from 0, so what another file says about corner 1204 is true of corner 1204 here; a corner
that no face uses stays, with its number. Nothing is mended, joined, turned or cut into triangles: a surface may be open,
be in several pieces, and have edges with more than two faces. It is never changed once made, and the module knows nothing of
scripts or documents.

| what | does |
|---|---|
| `read_surface(name, bytes)` | the surface of an OBJ and what was passed over, or one sentence, with the line, saying why not |
| `only(names)`, `without(names)` | some of the faces; corners keep their numbers and faces are numbered anew in the same order |
| `only_in(area)`, `without_in(area)` | the same of the faces in an area, those whose every corner is at least half in |
| `box()`, `middle()`, `box_of(name)`, `middle_of(name)` | of the corners the faces use; the middle is the mean of them, each counted once |
| `moved`, `turned`, `scaled`, `with_corners(positions)` | the same faces with other places for the corners |
| `finer(times, sharp)` | more faces, on a smooth curve (below); `finer_counts(times)` tells how many corners and faces before it is done |
| `facts()` | what it is made of, its pieces, its open edges and their rims, edges with more than two faces, neighbours that face against each other |
| `triangles()` | triangles over the surface's own corners, and the face each is of |
| `solid()` | the closed solid `models` mends it into, with its notes, or why there is none |
| `surface_of(solid)` | a solid's flat faces as the editable mesh has them, or its triangles where it cannot be edited so |

**Groups.** A `g` line puts the faces after it in every group it names and an `o` line in the one it names, each until the
next line of its own kind, so a face may be in groups of both. A name used again goes on with the same group, and faces
before any name are in none. A name with no faces is not a group. What is left of a surface keeps the groups that still
have faces. A name that is not there is refused with names that are.

**What a surface promises** is a face at least, three or more corners to a face, and every number finite and within 1000 km.
So `only` and `without` refuse to leave nothing, and a scale is above zero along each axis, since a mirror would turn every face.

**Pieces and rims.** Faces that share an edge are one piece; two that share only a corner are two. Every open edge is in
one rim, and a rim passes no corner twice: at a corner it goes on round the faces that meet there, so pieces that touch keep
rims of their own, and openings that touch at a corner are two. Where an edge with more than two faces is in the way a rim may
be cut off, and `closed` is then false. A rim runs the way the first of its faces goes along it.

**Finer** (`surface/finer.sysl`) is the rule of Catmull and Clark, 1 to 4 times. Each time a face of `n` sides becomes `n` four-sided
ones, which follow each other in the order of the faces and are in the groups the face was in. The corners there were keep their
numbers and are moved to where the rule has them; after them are numbered those on the edges, and then those in the faces.

- **A crease** is an edge that is open, one with more than two faces, and one whose faces turn from each other by more than `sharp` degrees as the
  surface is given; without `sharp` no edge is one for its angle. What is a crease at first is one to the end. A corner with two creases is placed
  by them alone, so a rim is a smooth curve of its own and two surfaces with the same rim still fit.
- **A corner stays where it is** where three or more creases meet, which is so of a crease that runs out at a rim; where one face has it to
  itself; where pieces touch that share no edge there, so that they do not pull at each other; and where no face uses it.
- **A smooth surface is drawn in**: it lies inside its corners, a cube's going to 5/9 of the way from its middle at once and to half of it in the end.
- **At most 2.5 million faces** come out, and 20 million places of faces in groups. More is refused, with the count, before the work is done.

13 thousand four-sided faces are made 208 thousand in 10 ms, in a release build on an Apple silicon Mac.

**Shares** (`surface/shares.sysl`) say how much each corner follows each of some names, as somebody decided it; what the names are of is not known here. `shared(given)` answers
the surface with shares for more names, or with others for those it has. Each is a number from 0 up, and they need not add up to one.

- **They belong to the corners**, and go along unchanged through whatever only moves corners or takes some of the faces. A surface made of a solid has none.
- **`finer` mixes them by the very parts it mixes places by** (`surface/finer_shares.sysl`), so shares that were the corners' own places would still be their places after. `cover` gives a corner those of the
  corner it came from, or of the place on an edge where its rim cuts one.
- **A corner is listed only for the names it has some of**, so 160 names over 20,000 corners take as much room as what is said of them, and not 160 numbers a corner.
- `shares_everywhere()` gives each corner that has none those of the nearest along the surface that has some.
- At most 1000 names and 10 million shares.

**What is refused.** An STL and a 3MF, which have no such numbering, and whatever `models` refuses in an OBJ, with the
same limits; also more than 100 thousand names, and more than 20 million places of faces in groups. A face the file gives with
fewer than three different corners in a row is left out with a note, and the faces after it are then numbered as if it was not there.

**Time.** A sheet of 200 thousand four-sided faces is read in 21 ms, its facts told in 6 ms and its triangles made in 10 ms, in a
release build on an Apple silicon Mac. 200 thousand faces that all share one corner, in 100 thousand pieces, are read and told of in 47 ms.

### Which part of a surface is meant

An `Area` says how far each corner of a surface is in: 1 wholly, 0 not at all, and between them in part. It is what a tool
that works on a part of a surface takes, and knows nothing of any such tool. **It holds amounts by the numbers of the corners and
nothing else**, so it goes on fitting after `with_corners`, `moved`, `only` and `without`; a surface with another number of
corners refuses it, in a sentence. It is never changed once made.

| made by | what is in |
|---|---|
| `whole_area()`, `empty_area()` | every corner; none |
| `area_of(names)` | every corner of the faces of some named groups |
| `area_in_ball`, `area_in_box`, `area_beside_plane` | what is in the shape, or on the side of the plane that a direction points to |
| `area_along(a, radius, b, radius, fade)` | what is near a line, the radius going evenly from the one end to the other |
| `area_in_outline(points, looking, fade, facing)` | what a closed outline goes round as seen along a direction, at any depth; with `facing`, only corners of faces whose front is towards the one who looks |
| `area_reached(from, stops)` | all that can be reached over shared edges from the corner nearest a place, without crossing some edges |
| `area_from(amounts)` | what is said, one amount a corner |

**A fade** is how far outside the shape the amount goes on. It is 1 in the shape and on its side and falls to 0 at that distance
outside, level at both ends and one half half way. An outline's fade is measured in the view.

**An outline that crosses itself** holds all it goes round: every place it winds about more often one way than the other, so the middle
of a star drawn in one line is in, and so are both halves of a figure of eight. `facing` goes by the way faces are wound, and
does not ask whether another face hides them. An outline whose points are on one line as seen from there is refused.

**What is reached** begins with the face, at the corner nearest the place, that is nearest the place itself, so a place beside the edges is
on its own side of them; one as near to both sides is refused. The corners of the edges that stop it are in.

| changed by | does |
|---|---|
| `most`, `least`, `less`, `opposite`, `times` | corner by corner, never below 0 or above 1 |
| `grown(surface, by)`, `shrunk(surface, by)` | at each corner the greatest, or the least, amount no farther away than that along the surface |
| `softened(surface, by)` | a sharp side becomes a slope from 1 that far inside to 0 that far outside, and a fade twice as wide as that stays as it is |

**Distance goes along the surface and not through the air**, so two leaves of a fold that lie a millimetre apart are as far from
each other as the way round the fold, and separate pieces are never near. It is measured from corner to corner along edges, across faces, and
from a triangle over an edge into the next with the two laid flat. It is never less than the true distance. On a flat grid
of squares it is over by 8.24 in the hundred at most, where edges alone would make it 41; finding those steps is most of the 30
to 40 ms that the smallest growing takes. Across one convex face it is exact up to 64 sides, and over by up to 5 in the hundred to
256 and 12 beyond, as measured at 200 and 1000; a face that is not convex, or has more than 4096 sides, is crossed by way of the triangles that fill it. Nothing shrinks in from an open edge, where there is no
surface to be out.

**Time.** On 200 thousand four-sided faces, in a release build on an Apple silicon Mac that was busy with other work: a ball, a box, a
plane or a line takes under 1 ms, an outline of 200 points 2 ms, or 90 ms where its fade covers everything, and what is
reached 10 ms. Growing or shrinking a sharp area takes 44 to 63 ms whatever the distance, and softening 44 to 80. Growing one that is
all fade by 20 faces takes 90 ms, and by 100 faces 220, since amounts pass through each other all the way. The facts take 14 ms and the rims 2.

**Growing is exact where the amounts are 0 and 1**, or differ by a sixteenth or more. Amounts between go out in 16 steps, greatest first. Of
the amounts in one step a corner finds the nearest, and reckons from how steeply they rise there what is within reach
behind it, never more than the greatest in the step; so the answer may be more or less than the true one, by less than a sixteenth. To find it to
a sixty-fourth took over a second on 200 thousand faces that are all fade. What a side becomes in softening
is measured from the corners on either side of it, so it is steepest between those two, more so the larger the faces are beside the distance.

| told by | what |
|---|---|
| `amount(corner)`, `amounts()` | how far in |
| `facts(surface)` | how many corners are in, in part and out; the square millimetres, by the amounts; the box round the corners with one half or more |
| `faces_within(surface)`, `faces_half_in(surface)` | the faces with every corner wholly in, and those where the mean of their corners is one half or more |
| `rims(surface)` | where in meets out at one half: places on edges, or corners where it passes through them, in order, with what is in on the left |

Corners no face uses are counted in none of these. A rim ends at an open edge, or at an edge with more than two faces.

**A surface is changed where an area is**, each corner going its amount of the way, by words of the surface (`surface/area_changing.sysl`).
A corner that is out stays where it is to the last digit, and every answer is another surface with the same faces.

| changes | how |
|---|---|
| `moved_in(area, by)` | along x, y and z |
| `turned_in(area, angles, about)` | about x, then y, then z. Half in is turned by half of each angle, so it goes along the arc, and a turn of a whole round winds up what is between |
| `stretched_in(area, by, about)` | away from a place, by a number above zero along each axis |
| `pushed(area, by)` | the way the surface faces at each corner, or against it below 0 |

Without a place to be about, a turn and a stretch are about the middle of the area: the mean of the corners that faces use, each counted by
its amount. **Which way a surface faces at a corner** is the sum of the ways its faces there look, each counted by the angle it has there, so how a
flat part is cut into faces makes no difference. At a sharp edge that is between its two sides, so a box pushed out by 3 mm has its corners 3 mm
out and its sides less. A corner whose faces look against each other faces no way and stays. Nothing looks whether the surface then goes through itself.

### Making part of a surface smooth

Two things take an `Area` and answer a `Reshaped`: a surface with the same faces, groups and numbers of corners, and how many
triangles now face against the surface round them that did not before, with the first face that has one. A corner with amount 0 keeps its place to the last
bit, and one between goes that much of the way. An area that holds nothing answers the same surface.

| what | does |
|---|---|
| `smoothed(area, size)` | takes away detail smaller than `size` and leaves what is larger |
| `filled(area)` | rubs out what is in the area and lays a thin plate over the gap |

**The size of a detail is from crest to crest, along the surface.** Of a ripple as long as the size half the height is left, of one half as long a
seventeenth, and one twice as long keeps sixteen parts of seventeen. It is not a number of rounds: the places are those for
which `x + t² B B x = p`, where `B x` is the way the surface bends, by the cotangents of its triangles and their areas, and `t` is the
square of `size / 2π`. So the same surface drawn finer or coarser comes out alike, a flat part has no bend and its corners do not slide, and
what is large loses only the fourth power of the size beside it: a ball of radius 50 smoothed by 5 is out by under 0.002. One step
of plain averaging takes off the square. The fourth power costs no more than the square, since it is solved as one
system in complex numbers, `(1 + i t B) z = p`, whose real part it is.

The surface meets what is outside the area in place, and bends there as it would if everything round it had been smoothed
too, which is found first from as far out as the size. Filters as sharp as this overshoot a little: beside a step there is a
faint wave, of a few parts in the hundred of its height. **A limb that is less round than the size is detail too**: it is drawn
out thin, as a spike, and at a size several times as large its triangles begin to turn over, which is told.

**Filling** first puts every corner of the gap at the mean of those it shares an edge with, so how they lay before is
forgotten and a crowded part makes no spikes. Then it lays the plate, which has the least sum of squared bends of all that go on from the rest in place
and slope, three times, each on the shape the last had. A bump on a plane comes back to the plane, and its corners evenly spread. Out of a ball a
plate is not quite round: with a cap gone that reaches 24 degrees from its middle it is out by 0.3 parts in the hundred of the radius, with 41
degrees 2.4, and with 60 degrees 10.

**An open rim** is a line of its own in both, done first, and the rest meets it. It is smoothed along itself. In filling, the part of it in the area is drawn
between what is left of it outside; a rim with fewer than two corners outside has nothing to go by and stays as it is.
So only these are refused: an area that holds all of a piece with no open rim, and one with only one or two corners of the surface round it.

**Triangles that are hardly any**, thin as a line or all in one place, are taken as if their three sides were a little longer, by
a ten thousandth of the longest. That is enough to work with, and leaves every other triangle as it is.

**The equations** are in `sparse`, which knows nothing of surfaces. Smoothing goes step by step, by conjugate gradients, since each corner hangs on
those within the size. In filling every corner hangs on all the others, where steps would be many thousands, so there the
matrix is taken apart exactly, with its unknowns in an order that keeps it small.

**Time.** In a release build on an Apple silicon Mac that was busy with other work, as time the processor worked. Smoothing 13 thousand rough faces takes 25, 41 and 51 ms
by 5, 20 and 50 times their size, and 200 thousand 0.8, 1.4 and 1.8 s, since a larger size takes more steps. Filling 3300 corners takes
35 ms, 7800 190 ms, 50 thousand 1.8 s and 120 thousand 16 s.

### A layer over a part of a surface

`cover(area, gap, thickness)` lays a layer of even thickness over the part of a surface where an area has one half or more: a sleeve on a
handle, a lining, a label, a shell round a casting. Its inner side lies `gap` millimetres out from the surface, or in where that is
below 0, and its outer side `thickness` farther. The answer is a surface of its own, and what there is to warn of.

**It is cut through the faces**, where `rims` has the edge of the area, so it ends in a clean line. A face that is cut more than
once gives a part for each run of its corners that are in. The cut is one straight line over a face, so on a face that is not convex it
may run outside it. What is covered holds only faces with some of their area in: a group's area times one half is
just that group's faces, and its area at 1 goes on half way over the faces beside them.

**It is always closed**, and no edge of it has more than two faces. A wall joins the two sides round every rim.

| where | the cover |
|---|---|
| a closed piece wholly in | has no rim, and is two closed shells, the inner one facing inwards |
| an open edge, or the edge of the area | ends in a wall |
| an edge with more than two faces, or two that face against each other | ends in a wall on every face there, and says so; the layers of those faces overlap near it |
| faces that share only a corner | is a piece for each, as far as they are not joined another way round |
| two faces cut between the same two places | is taken apart along one of the edges they share, with two walls back to back |

**Distance is measured square to the faces.** A corner goes out to where every face round it has gone out by just the distance, which is exact where
they lie in up to three different planes, as at the corner of a box. Where there are more it is the nearest to that, each face counting
by its angle there. A corner goes out four times the distance at most, which an edge reaches whose faces are 29 degrees
apart through the inside; over a sharper one the layer is thinner than asked, and it says over how many corners. At a cut edge the wall
stands square to the faces. Where the cut passes close to a corner, with too little room for that, the wall leans the way the
corner goes. A face with no area has no say, and a corner with no other faces goes up along Z.

**Where the surface bends in more sharply than the layer is thick** the layer is held back: every side of a face keeps a tenth of its length,
measured along itself, and every face a hundredth of its area, seen square to it. Corners are pulled in until that is so, 30 times over at
most, both sides of the layer together where they go the same way, so they never meet. It says how many corners were pulled in and where
the first is, and how many faces are folded over in spite of it.

**What remains** is what no one face can see. Two walls of a groove that is narrower than twice the layer come through each other, as does the
layer over two leaves that face each other, or two parts of an area that are close. In a sharp inward fold whose faces are small beside the
thickness only the corners in the fold itself are held back, and those beside it stand out at full distance through the other side.
Nothing finds that out or says so, except that corners were pulled in. The cover is closed all the same.

| it has | what |
|---|---|
| `surface` | the faces of the outer side, those of the inner side in the same order, and the walls; the corners of the outer side and then of the inner |
| `origins` | for each of its corners the place it came from: an edge of the old surface and how far along, or twice the same corner |
| `carried(numbers)` | what each of its corners has of something the old surface has one number of a corner |
| `outer`, `inner`, `rim` | the names of the three groups that are added; where the surface has a group of that name, the new one has the first of `outer_2`, `outer_3` and on that is free |
| `pulled`, `first_pulled`, `notes` | what there is to warn of |

The faces of both sides keep the groups of the faces they came from, and walls are in `rim` alone; with no rim there is no such group.

**Time.** 200 thousand four-sided faces wholly covered take about 70 ms, and 90 to 150 where every corner is pulled in, in a release
build on an Apple silicon Mac.

## The layers

| layer | what |
|---|---|
| kernel | `sysl-lang/manifold`: watertight booleans and primitives |
| viewport | SDL_GPU through `sysl-lang/sdl3`, with a depth buffer |
| cameras | `lens`: a camera or a range finder in the scene as plain numbers, under `script`, `document`, `facts` and `renderer` (§ Cameras in the scene) |
| interface | `sysl-lang/syslui` on `sysl-lang/syslui-sdl`, drawn over the viewport |
| model files | `models`: other programs' files into closed solids (§ Reading model files) |
| pictures | `picture`: a PNG, and how it lies on a solid, under `data`, `document` and `renderer` (§ Pictures on parts) |
| drawing | `drawing`: shapes, words and pixels into a picture, over `picture` and `lettering`, under `script` (§ Pictures that a script draws) |
| surfaces | `surface`: a mesh as it was drawn, over `models` for its words, its filling and its mending, and over `skin` for a solid's flat faces; nothing below it knows of it (§ Surfaces as they were drawn) |
| files | a text document format through `sysl-lang/hocon`; binary STL export |
| scripting | slate, embedded in the application (§ Scripting) |
| playing | the steps of a played parameter, and an item joined while the window goes on, over `script` and `document`, for the window and for `--frames` (§ Playing a parameter) |

SDL's `SDL_CreateGPURenderer` lets one GPU device drive both the 2D renderer syslui-sdl already uses
and the 3D pass, so the interface and the viewport share a window.

## Scripting

The scripting language is [slate](https://github.com/slate-language/slate), as it is: Tekton adds words to it, not
syntax. **What is built is `script/`: a function that runs a script and answers the parts it describes, or why there are
none, and the commands that keep its result in a document as a scripted item** (§ The document), which a file holds
(§ Files). The command line runs one (§ Modelling with an AI), and the window adds one, sets its
parameters and takes its source from a file again (The panel, below).

```slate
// A box for screws with a lid that drops in.
val width = param("width", 60, { min: 20, max: 200, step: 1, label: "Width" })
val wall = 2
val fit = 0.3

val body = box(width, 40, 30).rounded(3).hollow(wall, { open: true })
val lid = box(width, 40, wall) + box(width - 2 * (wall + fit), 40 - 2 * (wall + fit), 4).at(0, 0, wall)

show(body.colored("#3a7bd5"))
show(lid.at(0, 50, 0))
```

`script/hook.sl` is a longer one, a wall hook with countersunk screw holes. `script/rack.sl` is a rack for screwdrivers,
made of an outline, with its holes in a row. `script/crank_handle.sl` is a crank made of hulls, `script/name_tag.sl` a tag with words on it, `script/screw_jar.sl` a jar with a lid that screws on it. `script/bottle.sl` is a drawn surface changed by tables. `script/jug.sl` is a surface shaped by areas, `script/ripple_panel.sl` one shaped by numbers the script works out, and `script/grip_sleeve.sl` has a cover over one. `script/robot_arm.sl` is a machine with joints (§ Machines), `script/lizard.sl` is one solid with joints in it, `script/soft_lever.sl` another with a soft volume under its surface, `script/hose.sl` is one with other solids on it, `script/lamp.sl` is a drawn surface that came with its joints and shares, two are soft
(§ Soft shapes), `script/twist_vase.sl` is one mesh in several forms, `script/globe.sl` has a picture round a ball, `script/monitor.sl` a screen that the script draws, and `script/signals.sl` has lamps that blink. The tests run them all.

**A script describes a solid, and Tekton builds it.** The words answer values made of the document's own operations. No
triangle passes through slate, and the kernel builds the parts when the script has ended. **Two things are asked of it
sooner**: whether an outline makes a solid, so that one that makes none is refused at its line, and where the middle of a
combination is, to turn it in place. What was built for that is kept with the solid, and the outlines of the last run are
not made into solids again. `run_script` answers the parts,
the declared parameters and what was printed; `script_document` then puts the parts in a document of their own and has
the kernel build them, which is where a cut that leaves nothing, or a wall with no room inside it, is refused.

**Every shape stands on z = 0, in the middle of x and y**, and moves, turns, scales and reflections are all about the
origin, each after the ones before it. Lengths are millimetres and angles degrees, whole or real; there are no units of
measure.

| word | what it makes |
|---|---|
| `box(w, d, h)`, `wedge(w, d, h)`, `pyramid(w, d, h)` | sizes along x, y and z; a wedge rises towards x |
| `cylinder(d, h)`, `cone(d, h)`, `polygon_prism(d, h)` | `d` across; a prism's is across its corners |
| `sphere(d)`, `half_sphere(d)` | a half sphere is round side up |
| `torus(d)`, `torus(d, h)` | `d` across the outside; without `h` its ring is round |
| `tube(d, h, wall)` | `d` across the outside |
| `{ sides: n }` last | for every round shape and the prism, as in `cylinder(5, 20, { sides: 128 })` |
| `.at(x, y)`, `.at(x, y, z)` | moved by that much |
| `.turned(x, y, z)` | turned about x, then y, then z, as the panel shows a rotation |
| `.turned_in_place(x, y, z)` | the same turn, about its own middle, so it stays where it stands |
| `.in_row(n, x, y)`, `.in_row(n, x, y, z)` | `n` of it, each moved by that much from the one before, as one solid |
| `.in_ring(n)` | `n` of it, evenly round the z axis, as one solid |
| `.scaled(f)`, `.scaled(x, y, z)` | sized from the origin |
| `.mirrored("x")` | reflected through the plane where that axis is 0 |
| `.colored("#rrggbb")` | a part has one colour, and a combination has its first solid's |
| `.pictured("map.png", { wrap: "ball" })` | a PNG beside the script wrapped round the solid, `"ball"` or `"round"`, or laid on it, `"flat"`, with `axis`, `turn`, `repeat` and `move`, and with `glow`, another PNG, where it glows (§ Pictures on parts) |
| `picture(w, h, color)` and the words after its dot | a picture that the script draws, for `.pictured` in the place of a file's name (§ Pictures that a script draws) |
| `.glowing(0.5)`, `.glowing("#ffd080")`, `.glowing("#ffd080", 2)` | light of its own, from 0 for none to 10, where at 1 it shows its colour whatever the light; in another colour if one is given (§ Parts that glow) |
| `.light(name, { at, color, strength, reach, size })` | a light on it, which lights what is around (§ Lights) |
| `.rounded(r)`, `.chamfered(r)` | the edges of a box or a cylinder, before it is combined |
| `.hollow(wall)`, `.hollow(wall, { open: true })` | a shell, closed or open at the top |
| `.find(question)` | a list of the faces, edges or corners that answer, each a record of its facts |
| `.moved(question, out)`, `.moved(question, x, y, z)` | those faces moved out the way they look together, or any parts by an offset |
| `.turned(question, x, y, z)` | those parts turned, about the middle of the box round them |
| `.stretched(question, f)`, `.stretched(question, x, y, z)` | those parts made as many times as large, about the same middle |
| `.extruded(question, out)` | a new block pulled out of those faces, or a pocket below 0 |
| `{ about: [x, y, z] }` last | for `.turned` and `.stretched` with a question: the point that stays where it is |
| `a + b`, `a - b`, `a * b` | joined, cut, and what both share |
| `joined(list)`, `shared(list)` | the same for a list, so a loop can make the parts |
| `hull(a, b, ...)`, `hull(list)` | the smallest solid without dents that holds them all, a tight skin round them; of outlines, an outline (A hull, below) |
| `outline([[x, y], [x, y, r], ...])` | a flat outline through these points and back to the first; a third number rounds that corner |
| `circle(d)` | a round outline about the origin |
| `lettering("words")`, `lettering("words", { size, font, align, spacing, line })` | words as an outline, in Tekton's font or one beside the script (Lettering, below) |
| `thread(d, pitch, length)`, `thread("M8", length)` | a rod with a screw thread round it, or with `{ inside: true }` the room one turns in, to cut out of something (Screw threads, below) |
| `.at(x, y)` of an outline, `a - b` of two | moved by that much; an opening cut in it |
| `.pulled_up(h)` | a solid of an outline, straight up |
| `.spun()`, `.spun(degrees)` | an outline turned about the line where x is 0: x is how far out, y how high |
| `.lofted(top, h)` | from this outline on the ground to another at that height |
| `model(name)`, `model(name, { unit: "inch" })` | the solid in a model file beside the script |
| `text(name)` | what a data file beside the script holds, as text |
| `table(name)` | the numbers in one (Data files, below) |
| `table(rows)`, `table(rows, { names: ["a", "b"] })` | the same of a script's own numbers, a list of rows, each a list of numbers |
| `t.rows`, `t.columns`, `t.names` of a table | how many rows, how long the longest is, and the names of its columns, a list with nothing in it where the file gives none |
| `t.at(row, column)`, `t.row(i)`, `t.column(c)` | a number, and a row or a column as a list; rows and columns go by number from 0, and columns by name too |
| `surface(name)`, `surface(name, { unit: "inch" })`, `surface(solid)` | the surface in an OBJ beside the script as it was drawn, or a solid's own (Surfaces in a script, below) |
| `s.corners`, `s.faces`, `s.groups` of a surface | how many corners and faces, and the names of its groups, a list |
| `s.only("lid")`, `s.only(["lid", "rim"])`, `s.without(...)` | the faces of some groups, or all but those |
| `s.only(a)`, `s.without(a)` | the faces in an area, or all but those |
| `s.middle()`, `s.middle("lid")`, `s.corner(i)` | a place, `{ x, y, z, turn }` as `.where` answers, `turn` always 0; the middle is the mean of the corners the faces use |
| `s.box()`, `s.box("lid")` | `{ min, max, size }`, each `{ x, y, z }` |
| `s.at(x, y, z)`, `s.turned(x, y, z)`, `s.scaled(f)`, `s.scaled(x, y, z)` | as of a solid |
| `s.shifted(t, { amount: 1, scale: 1, first: 0 })` | the corners a table names, moved |
| `s.facts()` | what it is made of, as a record |
| `s.finer()`, `s.finer(2)`, `s.finer(2, { sharp: 40 })` | more faces on a smooth curve, 1 to 4 times over; an edge that turns by more than `sharp` degrees stays a crease |
| `s.solid()`, `s.solid({ smooth: true })` | the closed solid of it, mended as a model file is; `smooth` has it drawn with shading that runs across faces |
| `s.area()`, `s.area("lid")`, `s.area(["lid", "rim"])` | which part of a surface is meant: all of it, or some groups (Areas in a script, below) |
| `s.area([4, 5, 6])`, `s.area([[4, 1], [5, 0.5]])` | the corners of these numbers, wholly in, or each as far as it says, from 0 to 1 |
| `s.near(place, radius, { fade: 0 })` | the part in a ball |
| `s.inside({ min, max }, { fade: 0 })` | the part in a box, as `.box` answers one |
| `s.beside(place, direction, { fade: 0 })` | the part on the side of a plane that the direction points to |
| `s.along(a, b, radius, { end: radius, fade: 0 })` | the part near a line, `end` being the radius at b |
| `s.seen(places, direction, { fade: 0, facing: false })` | the part an outline goes round, seen looking along the direction |
| `s.piece(place)` | the whole piece nearest the place |
| `a + b`, `a - b`, `a.and(b)`, `a * 0.5`, `a.opposite()` of areas | the most of two, the first less the second, the least of two, so much of it, and what is out |
| `a.grown(mm)`, `a.shrunk(mm)`, `a.softened(mm)` | carried out or in along the surface, and its sides made gradual |
| `a.amount(i)`, `a.facts()` | how far in a corner is, from 0 to 1, and what the area comes to, as a record |
| `s.moved(a, x, y, z)`, `s.pushed(a, mm)` | the surface moved where the area is; pushed out the way it faces there, or in below 0 |
| `s.turned(a, x, y, z, { about: place })`, `s.stretched(a, x, y, z, { about: place })` | turned and stretched where the area is |
| `s.smoothed(a, mm)` | without detail smaller than that, from crest to crest, where the area is |
| `s.filled(a)` | with what is in the area rubbed out and filled smoothly from what is round it |
| `s.cover(a, { thick: 2, gap: 0 })` | a closed layer of even thickness over the area, a surface of its own (Covers in a script, below) |
| `s.shared({ arm: a, hand: [[12, 0.5], [13, 1]] })` | the surface with how much each corner follows each name, by an area of it or a list of `[corner, share]` (Shares that are given, in § One solid with joints in it) |
| `s.shares` of a surface | the names it has shares for, a list |
| `forms(base, { open: other })` | one mesh in several forms (§ One mesh in several forms) |
| `.blend({ open: 0.5 })` of forms | the solid between them, by how much of each |
| `.facts()`, `.facts({ open: 0.5 })` of forms | what each form moves, and what a blend comes to, as records |
| `param(name, default, options)` | a parameter's value |
| `jointed(solid)` | a machine of solids on joints, to which `.hinge` and its like add (§ Machines) |
| `skinned(solid)`, `skinned(surface)` | one solid with joints put inside it, which bends as one skin (§ One solid with joints in it) |
| `egg(...)`, `limb(points)`, `soft(lumps)` | lumps, and the solid they melt into (§ Soft shapes) |
| `show(solid, { name, fixed })` | hand over a part; a script calls it at least once. A machine is as many parts as it has solids. By its `name`, which no other has, it can be sent somewhere by itself while the scene runs, and with `fixed: true` it stays put there (§ A scene that runs) |

Every word answers a new solid and changes none. A shape that is scaled keeps the radius of its edges and the thickness
of its wall in millimetres, as one resized by hand does; inside a combination they are scaled with it. A stretch across a
turned solid shears it, by way of a group.

**The middle a solid turns about in place** is half way up the axis of a shape, so a triangular prism turns as a knob does,
and the middle of the box, along its own axes, of anything else. A cut is part of that: what is left of a half cut plate
turns about the middle of what is left. Another turn in place is about the same point.

**The faces, edges and corners of any solid** are found and changed by a question (§ Finding parts of a mesh by asking):

```slate
val plate = box(60, 40, 5)
val bent = plate.extruded("faces back", 5).extruded("faces up furthest back", 30)
val narrowed = bent.stretched("picked", 0.5, 1, 1)
val corner = bent.find("edges between faces up lowest and faces front highest")[0]

print(corner.middle, corner.length, corner.angle)
show(narrowed)
```

- **The answer is a solid like any other**, an editable mesh from then on: `.rounded` and `.chamfered` are no longer for it, since those
  are for a box or a cylinder as it was, and every other word is. A script's axes are the board's.
- **`picked` is what the change before took hold of**, and goes along where the solid is moved, turned, scaled or coloured. It is
  forgotten where the solid is combined, reflected or hollowed.
- **`.moved` keeps the faces there are, and `.extruded` makes new ones round what it pulls out**, even where they go on from one
  beside it, so that the next question can tell the new block from the old.
- A number goes into a question by `s"faces nearest ${x},0,5"`.
- What the kernel refuses is the script's error at that line, as "That would leave an edge or a face with no size".
- The meshes a run asks about and changes may come to a million triangles altogether, the least counting for 250.

`script/shelf_bracket.sl` is a bracket made of one box this way.

**A row and a ring** are at least one and at most 2000, the first being the solid itself, and one is that solid and no
combination. A row whose spacing is nothing is refused, unless it is of one. A row of a row is a grid. Each copy keeps its
place as a part of the combination, and all of them share one solid.

**An outline is the document's own** (§ Sketched shapes), and so is the solid made of it: after Ungroup it opens on the
drawing board. It may be drawn either way round. Its sides may not cross or touch each other, though the board allows that,
since from a script it is a mistake; and what is cut out of one must lie wholly inside it. A rounded corner is an arc, and
one with no room for its radius is refused. An outline is flat, and what else a solid can do it does once it is one.
`{ sides: n }` goes last here too.

**A hull** is the smallest solid without dents that holds everything it is given, and of outlines the smallest such outline:

```slate
val grip = hull(sphere(12), sphere(18).at(0, 0, 40))
val arm = hull(circle(22), circle(16).at(60, 0)).pulled_up(7)
```

- It is made of solids or of outlines, one or more, each where it stands. Dents, openings and hollows in them are covered. A mixture is
  refused, and so is what is neither, each by its place.
- **It has one colour, the first one's, unless it is given another**, as a combination has. What its parts are coloured is not seen, for no face
  of it is theirs alone.
- **It is an operation of the document**, a third kind of group beside union and intersection: the kernel makes it when the script has ended, what
  is cut from it is cut from the skin and not from its parts, and after Ungroup it is a thing called Hull that can be ungrouped once more into
  what it is round. A file says `mode = hull` of one, which needs format 13. In a script's item only the script is written.
- While a parameter changes the hull is shown, and never what is in it (An item shown by its parts, below). A part of one that is a hole counts as any other.
- A hull given straight to another gives its parts up to it, so one that grows in a loop is one of many parts.
- **A hull of outlines is straight from corner to corner**: a curve in it is the sides it is drawn with, 64 to a whole turn, whatever `sides` it is
  pulled up with, and a corner less than 10⁻⁸ mm off the line past it is left out.
- What leaves no volume is refused: a part of which a cut left nothing, by its own reason, and parts in one plane.

`script/crank_handle.sl` has both kinds.

**Lettering** is words as an outline, to pull up, cut in or do anything else with that an outline is good for (`lettering/`, which knows
nothing of slate; the word is `script/lettering_words.sysl`):

```slate
val name = lettering("WORKSHOP\nshelf 3", { size: 8, align: "middle" })

show(box(70, 30, 3) + name.pulled_up(1.8).at(0, 2, 2))
```

| option | what, and what it is without it |
|---|---|
| `size` | how high a capital H is, in mm, since that is what a ruler finds on a label: 0.5 to 1000, or 10. A round letter reaches a little past it, and `g` below the line |
| `font` | a font file beside the script, or Tekton's own font |
| `align` | `"start"`, `"middle"` or `"end"`: which point of each line stands where x is 0. It goes by what is drawn, so the first letter begins exactly there, and spaces at the ends of a line do nothing |
| `spacing` | how many times as far as the font has it each letter is from the one before: 0.1 to 10, or 1 |
| `line` | from one baseline to the next, in times the font's own size (its em, which is 1.43 times the capitals of Tekton's own font): 0.1 to 10, or 1.2 |

- **The letters of the first line stand on y = 0**, and the other lines, one after each `\n`, are below it.
- **A letter's curves are kept as the font has them**, so `sides` cuts them where they are pulled up. Letters that touch or overlap are one
  piece. Only the contours that meet are cut into straight sides for that, as many as keep each within 0.01 mm of its curve, whatever the size.
  Two letters that touch at a single point are neither joined nor apart, and are refused.
- **A longer text has all its curves cut so.** An outline may come to 5000 points, its curves counted at 64 sides to a whole turn, which is some
  30 letters of Tekton's font: a round letter is many short curves. Cut to 0.01 mm they need fewer sides the smaller they are. An English sentence of
  some 100 characters fits at a size of 5 mm, 74 at 12 mm and 32 at 100 mm, and a third more of it in capitals. What is longer still is refused, and
  is made in several pieces. `sides` does nothing to curves that are cut.
- **What is inside goes by the font's rule**: where its contours go round a point other than 0 times. An outline is filled where an odd number of loops
  go round, so a contour with the inside on both its sides is left out.
- **Pairs such as AV stand closer where the font says so**, as far as `stb` reads it: all of a font's `kern` table, or where the font has a GPOS
  table the plain pairs in that. It reads no Extension lookups, in which many newer fonts keep most of their pairs, and only the first part of the table that has the left letter.
  Of the 812 pairs Tekton's own font has among the letters, figures and signs of a plain keyboard it reads 748 right. A font without what it reads is set by its widths alone.
- **One character is one shape, from left to right.** There are no ligatures, no joined scripts such as Arabic, and no accents put on letters: `é` has to be
  one character, which it is as keyboards type it. Of a collection (`.ttc`) the first font is used, and of a variable font its usual weight.
- **A font file is TrueType or OpenType**, and is checked in every table before a letter is read of it. It goes by a data file's rule for its name, and the document holds it
  as bytes (§ Files), so a script opens the same elsewhere.
- **Tekton's own font is Barlow Medium, and it never changes.** It is in the program, and a document that uses it holds no font and does not name it; with another in its place
  old documents would come out otherwise. A second font would need a name of its own.
- Refused at their line: no words, only spaces, a character the font lacks, by name and number, what is no font or a broken one, and a font with no H to measure
  by.

`script/name_tag.sl` has a name that stands up from a tag and a line cut into it.

**A screw thread** is a solid that stands on z = 0 about the z axis (`threads/`, which knows nothing of slate; the word is
`script/thread_words.sysl`):

```slate
val bolt = polygon_prism(15, 5.3) + thread("M8", 20).at(0, 0, 4.3)
val nut = polygon_prism(15, 6.5) - thread("M8", 6.5, { inside: true })
val neck = thread(50, 4, 9, { profile: "round" })
```

It takes a diameter, a pitch and a length, or a metric size by its name, `"M1.6"` to `"M64"`, for its diameter and coarse pitch. The
diameter is across the crests of the outside thread, and the inside one that fits it is made with the same numbers.

| option | what, and what it is without it |
|---|---|
| `inside` | `true` for the room an outside thread turns in, which is cut out of a nut or a lid |
| `profile` | `"metric"`, or `"round"` for containers |
| `clearance` | of an inside thread: how far its surface is from that of the outside one, 0 to a quarter of the pitch. Without it, 0.15 mm, or a fifth of the pitch where that is less (below 0.75) |
| `left` | `true` for a left-handed one |
| `sides` | how many flat sides a turn has, 12 to 512, or 64 |

- **The metric profile is the basic one of ISO 68-1**: flanks 60 degrees apart, a flat of an eighth of the pitch on the crest and of a
  quarter in the groove. The diameters measured on the solid are those of ISO 724 to 0.0006 mm, for M3, M8 and M20.
- **The round profile is Tekton's own**: crests and grooves are equal arcs of 120 degrees, 0.289 of the pitch deep, and as steep as a metric flank
  only where they meet. An arc is six straight pieces. It fits its own inside thread, and is no bottle maker's.
- **The clearance is the gap, measured square to the two surfaces, when one is in the middle of the other**, and it is the same on the flanks, the
  crests and the grooves. All of it is in the inside thread; the outside one has its full size. So the crests and grooves of the inside thread are
  wider across by twice the clearance, a metric flank is farther out by twice it, and a metric nut slides along its bolt by 2.3 times it. 0.15 mm is
  chosen as what a filament printer with a nozzle of 0.4 mm should keep open; **no print has been tried**. A lid wants more, 0.2 to 0.3.
- **The flat sides never eat into the clearance**: an outside thread has the corners of its sides on the true surface, an inside one their middles. With 64
  sides the gap is so at most 0.0012 of the diameter wider than asked.
- **Both ends are chamfered at 45 degrees**, an outside thread's from just under its grooves and an inside one's from a twentieth of the pitch over its crests, so a
  thread begins as a ridge that grows from nothing on the rod, with nothing thin standing by itself. An inside thread as long as a block is high
  goes right through it and has its chamfers at the faces; one that sticks out of the block has them outside, where they cut nothing.
- **Where the two fit**: in both the middle of a crest is at z = 0 where y is 0 and x more than 0. One stays in the other when it is moved along z by h
  and turned by 360 h / pitch degrees, the other way round for a left one.
- The pitch is at most a third of the diameter, the length at least a pitch, and one thread at most 500000 triangles. Those and every option out of its range are refused at
  the line.
- **What it costs**, as a whole run of the program that writes an STL: M8 x 20 is 8772 triangles and 0.1 s, a round one 50 across and 40 long with 96 sides 23408 and 0.1 s, 500 turns
  256580 and 0.4 s. An empty run takes 0.05 s.

What it does badly:

- It has one start, and no way to leave a chamfer off: where a thread joins a head or a body, sink its end in by 0.7 of its pitch, or there is a small groove round the joint.
- There are no tolerance classes: a real nut or bolt may be tight on a printed one. A metric size has its coarse pitch only.
- A metric flank hangs over at 30 degrees from level when it is printed standing. Printers bridge so little, but the underside is rougher than the top.
- **It is a mesh once it is made.** After Ungroup it is a thing called Thread whose diameter and pitch cannot be changed, and it is made in a script only: the palette
  has none. `.hollow` takes it only up to 5000 triangles.

`script/screw_jar.sl` has both kinds, side by side as they are printed.

**A model file is a solid like any other** (`script/model.sysl`):

```slate
val mount = model("motor mount.stl")
val holes = cylinder(param("hole", 5, { min: 2, max: 10 }), 40).in_ring(4)
show(mount - holes)
```

- **It stands as every shape does**, on z = 0 in the middle of x and y, with the file's axes. A file of several parts is one
  combination of them, each where the file has it among the others, with its name and colour.
- **The name** is a path from the script's own folder, with `/`, to a `.stl`, `.obj` or `.3mf` file there or in a folder
  below. An absolute path, `~`, `..` and a link that leads out are refused. A capital letter is as good as a small one only
  where the disk says so, and a document tells them apart.
- **The unit** of an STL or an OBJ is `mm`, `cm`, `inch` or `m`, millimetres where it is not said, and a 3MF says its own. A
  size that looks like another unit is printed, and one a part cannot have is refused with the units that would do.
- **What was mended is printed**, a line each after the file's name, once a run.
- `.rounded` and `.chamfered` are refused, and `.hollow` where the models in the solid have more than 5000 triangles.
- **The models in what a script shows may come to 5 million triangles**, counting every copy, and those in what it has built
  before it ends to as many. A run asks for at most 100 files, models and data together.
- **A script never reaches the disk.** `model`, `text` and `table` ask whoever runs the script (a `Finder`): for a script from a file that is
  `files/beside.sysl`, which opens the file from the folder with no link left to follow, and for one in a document the files
  the document holds.
- **A slider step reads and mends nothing**: every run is handed the shape the item holds, with its solid. Cutting a ball of
  a million triangles takes 0.4 seconds a step with its mesh, most of it the kernel's cut, and one of a hundred thousand 0.1.
- **To choose between files by a parameter, ask for all of them first**, so that the item holds them:

  ```slate
  val round = model("round.stl")
  val square = model("square.stl")
  show(if param("round", true) then round else square)
  ```

`script/motor_mount.sl` is an example, with the motor it holds beside it.

**A data file is text**, and `table` reads the numbers in it (`data/`, which knows nothing of slate; the words are
`script/data_words.sysl`):

```slate
val points = table("wing_rib.csv")
val section = outline(map(array(0..<points.rows), i -> [points.at(i, "x") * 150, points.at(i, "y") * 150]))
show(section.pulled_up(4))
```

- **The name** goes by the rule of a model's, with any extension or none. A hidden file, one whose name or whose folder's
  begins with a dot, is refused, and so is a link to one. The text is UTF-8, without the mark some editors begin it with.
- **A row is a line**, its numbers parted by spaces, tabs, commas or semicolons. Blank lines and everything from a `#` on are
  passed over. Rows may differ in length, and a column that some row is too short for is refused, with the row.
- **The first line names the columns where no name in it is a number.** Names between commas, semicolons or tabs may hold
  spaces, and may stand in double quotes.
- **Anything else that is no finite number is refused with the file's line**, `nan` and `1e999` too, and so is a comma or a
  semicolon with no number before or after it: the numbers after one left out would move a column. Any run of spaces and tabs is
  one, so an empty cell between two tabs is not seen; and a comma always parts, so `1,5` is two numbers.
- **A table stays outside slate**: the script holds its number, and only the rows and columns it asks for become lists. What
  it takes out may come to 256 MB, a number counting for 16 bytes. A whole number is one in slate too, good to count by.
- A file may be 16 MB, and those of one script 64 MB together. A table is read once, and a slider step reads none again.
- `print(t)` says how many rows and columns there are, and the names.
- **A list of rows makes the same kind of table** of numbers a script has worked out or has read from a file of another form, good wherever
  one from a file is, `.shifted` among them. Rows may differ in length and may be empty. `names` names the columns, and there are none without it.

  ```slate
  val moves = table(map(array(0..<s.corners), i -> [i, 0, 0, 2 * sin(s.corner(i).x / 5)]))
  val read = parseJSON(text("moves.json")).value
  val more = table(read.rows, { names: ["corner", "x", "y", "z"] })
  ```

  It is of the numbers as they were: the list may change afterwards. What is no finite number is refused with its row and its place in that, both from 0. It counts against
  the 256 MB as what is taken out does, with 1 KB for the table itself. A list of 20 thousand rows of four numbers is a table in under 3 ms on an Apple silicon Mac.

`script/wing_rib.sl` is an example, a rib of a wing whose outline is the file of points beside it.

**Surfaces in a script.** Where `model` answers a solid, `surface` answers what somebody drew (§ Surfaces as they were drawn),
to measure by its groups and to change by numbers (`script/surface_words.sysl`):

```slate
val drawn = surface("bottle.obj")
val bottle = drawn.shifted(table("bottle_waist.txt"), { amount: param("waist", 0.5, { min: 0, max: 1 }), first: 1 })

print(bottle.box("mouth").size.x)
show(bottle.solid())
```

- **It stands where it was drawn**, in the file's own axes and about the file's own origin, and so does the solid of it. `model` puts
  what it reads in the middle on z = 0.
- **The name** goes by a data file's rule and ends in `.obj`. An STL and a 3MF have no numbering to keep and are refused with a
  sentence that points to `model`. `unit` is as `model` has it. What was passed over is printed once a run, and so is a size that looks like
  another unit, though any size may be worked on; `.solid()` refuses one no part can have.
- **Corners are numbered from 0 as the file gives them**, and keep their numbers through every change. So a table drawn for the
  file is good for the surface after `.only`, `.at` and other tables.
- **`.shifted` moves each corner a row names** by `amount` x `scale` x (x, y, z), along the surface's axes as it stands now. A row is four
  numbers: corner, x, y, z. `first` is the number the table gives the first corner, 0 or 1; `scale` is for a table in another unit;
  `amount` is from -10 to 10. A corner named twice moves by both. So several tables, one after another, each with its own amount,
  mix several drawn variants of one thing. A row with another count of numbers, a corner that is no whole number and one the surface has
  not are refused with the row, counted from 0 as `.row` counts.
- **A surface drawn with few faces** is made to look smooth in two ways. `.finer` gives it more faces, by which its shape changes and what is printed too;
  the old corners keep their numbers, so a table drawn for the file is still good, but it then moves one corner among many, so tables go first and
  `.finer` last. `.solid({ smooth: true })` changes only how the solid is drawn: an edge that turns by more than 40 degrees still shows.
- **What was asked to be drawn smooth stays so** when it is moved, turned, scaled, mirrored, coloured, hollowed, joined or cut, and what it is joined
  to is then drawn so too. It is not any more once it is an editable mesh, as after `.moved` and `.stretched` of a solid, or once its item is
  ungrouped, saved and opened: a file says nothing of it.
- **`.facts()`** answers `corners`, `faces`, `threes`, `fours` and `more` (faces by their sides), `pieces`, `open_edges`, `rims` (how many),
  `longest_rims` (up to 100 of `{ corners, length, closed }`, the longest first), `crowded_edges` (with more than two faces) and `against_edges`
  (whose two faces face against each other).
- **A surface cannot be shown, joined or cut**: `.solid()` makes a solid of it first, prints what was mended, and says at its line why there
  is none. Its groups are not in the solid. The mending is done again on every run, where a `model` is mended once when it is loaded.
- **A document holds the file as text, as it holds a data file**, under the same limits: 16 MB, UTF-8, 64 MB for one script. So it opens
  the same elsewhere, in the format data files have. A file asked for by `model` too is held twice, as a model and as text.
- **Limits.** The surfaces of a run may come to 10 million corners altogether, counting every one made and the sides of its faces where
  it has faces of its own, the smallest counting for 250; and the questions and changes may go through a billion corners, sides and rows, which is some 20 seconds
  of the dearest of them on an Apple silicon Mac and less of the rest.
- A surface of 20 thousand corners with ten tables of 20 thousand rows each shifted in, made into a solid, takes 0.19 s from
  the start of the program, reading the 8 MB of files included, on an Apple silicon Mac.

- **`.only` and `.without` take an area** too. A face is in it where the amount of every one of its corners is one half or more, so faces are hidden by the
  numbers of their corners: `s.without(s.area([4, 5, 6, 7]))`. Corners keep their numbers and groups what is left of them, as with names. To leave no face is refused.

`script/bottle.sl` is an example, a bottle with a slider for each of the two tables beside it, made finer and drawn smooth, and a stopper measured from its mouth.

**Areas in a script.** An area says which part of a surface is meant, softly or sharply (§ Which part of a surface is meant), and a change takes one to
change that part alone (`script/area_words.sysl`):

```slate
val s = surface("bottle.obj")
val top = s.box().max.z
val upper = s.beside([0, 0, top * 0.6], [0, 0, 1], { fade: top * 0.3 })

print(upper)
show(s.turned(upper, 0, 20, 0).solid())
```

- **A place** is `[x, y, z]`, or what `.middle`, `.corner` and `.where` answer, or one corner of a box. A direction is `[x, y, z]` of any length.
- **A list of numbers** is the corners with those numbers, wholly in, and a list of `[corner, amount]` has each as far in as it says. A corner named twice is in by the most said
  of it. So what a script works out, or reads from a file, says which part is meant. A list is all names, all numbers or all pairs. An empty one is refused, since
  nothing says what it was to be of: an area with nothing in it is `s.area() * 0`.
- **A `fade`** is how many millimetres outside the shape the amount goes on, falling smoothly from 1 to 0. Without one a shape is sharp.
- **Every corner goes its amount of the way**: one that is half in moves half as far, and turns by half the angle along the arc.
  `about` is the middle of the area, by its amounts, where it is not given, and the whole surface's words, as `s.turned(x, y, z)`, go on being
  about the origin.
- **An area fits every surface with as many corners**, by their numbers, so one made of a surface is good for what was made of that by
  `.moved`, `.scaled` or `.only`. On a surface with another number of corners it is refused. `.finer` makes new corners, so make areas after it.
- **An area goes by the lengths of the surface it was made of**, in `.grown`, `.shrunk` and `.softened`, and in what `.facts()` and `print` tell. That is not the
  surface it is used on: after a stretch, make the area anew where the new lengths are meant. What is made of two areas goes by the surface of the first.
- **`+` is the most of two and no sum**, so two areas that overlap do not count twice. `a * 2` is held to 1.
- **`.facts()`** answers `within`, `partly` and `out` (corners), `square` (mm², by the amounts), and `min` and `max` of the box round the corners
  at least half in, `null` where there are none. `s.inside(a.facts())` takes it as a box.
- An area with nothing in it is no error, and a change by it changes nothing; `print(a)` shows that it is so.
- **`.pushed` moves the two skins of a thin wall apart or together**, since they face against each other. To dent a wall and keep its thickness, use `.moved`.
- **`.smoothed` and `.filled`** (§ Making part of a surface smooth) print how many triangles of theirs now face against the surface round them, where any do.
  What is thinner than the size `.smoothed` is given, as a stalk or a fin, is drawn out by it: leave such a part out of the area, as in `s.smoothed(s.area() - s.near(stalk, 5), 8)`.
- **Limits.** An area counts as a surface of as many corners does against the 10 million of a run. Of the billion that may be gone through,
  an entry of a list of corners counts for four, keeping or leaving out the faces in an area takes twice the corners and sides, growing, shrinking and softening take four times the corners and sides of the surface, a push twice, and `.seen` a quarter of the corners for each place of its outline.
  Smoothing takes 3 for every corner it works on, those of the area and those round it within the size, times the root of their number, and filling 10 for every corner times
  that root, and more by as many times as there are more than 50 thousand. So one run may smooth all of a surface of 200 thousand corners three times, or one of
  13 thousand over two hundred times, and fill a part of some 115 thousand corners once.
- **What these are measured by**: a script of one word again and again, as time the processor worked, for each 100 million counted. Filling takes 1.3 to 2.7 s,
  smoothing 0.1 to 2.3 s, the more the larger the size, growing 0.8 to 3.8 s, softening 0.8 to 1.4 s, a cover 0.1 to 1.3 s, `.finer` 0.8 to 1 s, `.near` 0.2 s and the other changes under 1 s, on surfaces of
  16 to 390 thousand corners on an Apple silicon Mac. So the dearest run the limit lets through is some 20 to 25 s of filling.

`script/jug.sl` is an example, a jug turned on a lathe whose spout, neck and hollows for the fingers are areas, with a slider for each. `script/ripple_panel.sl` is
another, a front panel whose ripples are a table worked out in the script and whose opening is the faces between corners it picks by number.

**Covers in a script.** `s.cover(a, { thick: 2, gap: 0.5 })` answers a closed layer over the part of the surface where the area is one half or more
(`script/cover_words.sysl`), such as a sleeve, a boot or a pad that follows what it lies on:

```slate
val s = surface("bottle.obj")
val top = s.box().max.z
val band = s.beside([0, 0, top * 0.2], [0, 0, 1], { fade: 4 }) - s.beside([0, 0, top * 0.5], [0, 0, 1], { fade: 4 })

show(s.solid())
show(s.cover(band, { thick: 2, gap: 0.3 }).solid().colored("#e8862e"))
```

- **`thick` must be given**, in millimetres and above 0. `gap` is how far off the surface the inner side lies, 0 when not given; below 0 it is sunk in.
- **Its edge runs where the area is at one half**, through the faces. **An area of only 0 and 1 is cut in a zigzag**, since the edge then goes halfway between corners that
  are in and corners that are out, from face to face. A `fade` of two or three faces, or `.softened` by as much, gives a smooth edge; a `fade` puts it half
  of the fade outside the shape.
- **It is a surface as any other**, and every word of one works on it. It has the groups `outer`, `inner` and `rim`, the walls round its edges, besides those
  it came with; there is no `rim` where what is covered has no edge. A name that is taken gets a number, as `outer_2` on the cover of a cover.
- **Its corners are new ones**, so an area or a table of the surface under it does not fit it: make areas of the cover itself.
- **An area of another surface with as many corners is used as it is**, since corners keep their numbers. So the area may be chosen on a surface as it was drawn and
  cover a smoothed form of it, which lies evenly over small detail: `s.smoothed(a, 20).cover(a, { thick: 2 })`.
- **What it warns of is printed**: where the surface bends in too sharply for the layer, whose corners are then pulled in, and where an edge is too sharp for it.
- **Limits.** A cover takes 10 for each corner and side of the surface it is made on, whatever the area, and what comes out counts as a surface with faces of its own.

`script/grip_sleeve.sl` is an example, a sleeve with a window in it for the handle of a screwdriver, with sliders for its thickness, its length and the window.

**Parameters** are numbers, true or false, or a choice from a list of texts. The options are `min`, `max`, `step`, `label`
and, for a choice, `choices`. A value set outside the range is brought into it, and one of another kind is passed over
for the default, which suits a slider whose range a script has since changed; the command line refuses both. A number whose default, step and range are all whole is always whole, so a count is good in a loop.

**The words are host functions, the methods and operators among them**, because slate reports what is wrong with a call
of one at the line that made it. A word written in slate would be blamed at its own line, which is no line of the
script. The price is that their arguments cannot be named (`box(w = 3)`), so what is optional is in a record at the end.

**A script is not trusted**, since one may come in a file somebody sent. Each run has an interpreter of its own, in slate's
restricted mode, with every module and every timer taken away and `random()` seeded, so the same script and values
always answer the same parts. A run is held to 64 MB of slate's memory, 5 million steps, 500,000 calls of a word, 2000
nodes, combinations nested 100 deep, 256 KB of source and 64 KB of printing. Each limit ends in a sentence, and none is
near what a real part needs: the hook takes under 2 ms, and the slowest endless loop tried was stopped within a second.
**The limits do not bound the kernel**, which runs after the script and may be slow on a model a file could equally hold.

What slate needed first it has had since 0.6.0: a way to stop a run (a step limit and a cancel), a restricted mode, and
a build without OpenSSL. Tekton carries libuv, which slate cannot be built without.

**The panel** (`interface/script_panel.sysl`). With one scripted item selected, the panel is headed by the script's name
and has a control for each parameter, in the order declared, above the fields every item has:

- a number with a `min` and a `max` is a slider beside a field, any other number a field, a flag a check box, and a choice
  one option under another. A slider moves by the script's `step`, or where there is none by a round number that cuts the
  range into a hundred or more. What is typed is held to the range;
- **a drag of a slider is live and one undo step.** A frame runs the script once at most, at the value the pointer is at
  then, so a slow script lags and never queues, and the last value is always run. The drag ends when the slider is no
  longer what the pointer holds: the button came up, another item was selected, or the slider went. The slider that comes
  to stand in its place does not take the drag up. While it lasts, no other command is taken;
- **a change that is refused changes nothing.** The control goes back to what the item has, and under it stands the
  sentence with its line, until a change is taken or something else is selected. A slider under the pointer stays with it,
  and goes back when it is let go;
- an item whose script failed on opening says why under its name, with the line, and is brought back by a change that works;
- what the last run printed is in a box that scrolls, of at most 88 points, and shows the first 4000 bytes;
- **Reload script…** takes the source from a file, keeping the values (`replace_source`), and **Ungroup into its parts**
  gives the script up. There is no Union / Intersect pair, since the script says how its parts are combined.

What stands above a slider keeps its height during a drag, because a canvas knows what the pointer holds by where it is: a
sentence that no longer holds leaves its room empty until the drag is over.

File → Add Script… adds a script to the document as an item, and one that fails leaves the document alone and says why in
the status line. A `.sl` file named on the command line with no batch option, or chosen in File → Open, opens as a new
document that holds it, selected. That document has no file, so saving asks where and never writes over the script.
Dragging the item never rewrites source, and the window has no editor for it.

### An item shown by its parts

A changed parameter costs the running of the script and the parts that became others. **The parts are not joined for it** (`document/apart.sysl`).

- **While it changes an item is drawn from its parts**, each by the triangles of its own solid where it stands, and so it is picked, measured by range finders
  and given its box, outline, shadow and handles. A part that is what it was, or only stands elsewhere, is on the graphics device already.
- **Where parts of different colours have a face in one plane, the first part's is drawn over the other's**, as on the joined one. What two parts have in one
  plane is kept from run to run for as long as they stand so to one another, so a joint that turns costs only what is at that joint.
- **What is inside of another part is behind its faces.** So an item that is a hole, and any while a mesh is edited, which are seen through, are joined at once.
  So is one that is hollowed, one with a part that has more than one colour, and a group somebody put together by hand.
- **A hull is one part**, and what it is round is never drawn.
- **The outline of a part is taken to be a little farther away than it is**, so that none is drawn where two parts are flush. Where a part stands close before
  another the joined one has a line that this has not.
- **Once nothing has changed for a quarter of a second the item is joined on a thread of its own** (`playing/joining`), from its text as a step of playing is, and
  those triangles are drawn from then on. They are for the picture alone: no command, file or figure rests on them.
- **The solid itself is made by whoever asks**: an export, a report, a picture to a file, a cut or a group with other things, Hollow, Split, Edit Mesh, and Rigid where
  the boxes of two things meet. It is drawn then, too.
- **Each part is checked as soon as it is made**, and one the kernel makes nothing of is named. That the kernel cannot join parts which are each sound is found
  by what joins them: an export or a report is refused, and the window goes on showing the parts.

Of a scene of 90 parts on joints, 278,000 triangles, a step of a slider took:

| | joined at each step | from its parts |
|---|---|---|
| from one step to the next | 133 ms | 57 to 63 ms |
| processor time, all threads | 315 to 352 ms | 58 to 63 ms |

Other work kept the machine busy, about 40 tasks waiting to run. Of a step from its parts, about 24 ms went to the change itself, most of it
the running of the script, and 16 ms to painting the panels. An engine of 17 parts went from 65 to 73 ms a step to 58 to 62.

### Playing a parameter

A number with a `min` and a `max` may have **`play`**, the seconds it takes from the one to the other, more than 0 and at most 600:

```slate
val angle = param("angle", 30, { min: 0, max: 360, play: 3 })
val lift = param("lift", 0, { min: 0, max: 40, play: { seconds: 2, back: true } })
```

The first goes round and round, its greatest value being its least again, so that is not shown twice. The second goes there and back.
A script plays one parameter, and a second with `play` is refused at its line. To a run `play` is nothing: the parameter has its value as ever.

**In the window** the parameter has a button under its slider, and Space does the same where nothing is being typed. It starts from the value
it stands at, the slider and its number follow, and it goes on until it is stopped or its slider is taken hold of. Beside the button
it says how many steps are ready, and then how many there are. While it plays, the outline, box, handles and sizes of the
selection are not drawn over the item, which stays selected, and **a drag that begins on it turns the view**, as one beside it does,
so that it is not moved by mistake. Opening the drawing board or Edit Mesh stops it.

**The document knows nothing of it.** What is seen is drawn in the place of the item, so there is nothing to undo and nothing to save. Where
it is stopped, the item and the controls stand at the value shown. The next parameter that is changed takes that value into the document
with it, in the same undo step, and an export or a picture from the window has it. Save writes the document, whose value is the old one.

**The steps are worked out ahead** (`playing`), since a run takes longer than a picture may. One step of an engine with a
belt and gears, of 17 parts, took on the machine this was measured on:

| | ms |
|---|---|
| running the script, and its parts built and checked | 11 |
| joining them into the item's solid, and its triangles, which a slider's step does without | 40 to 100, by what else the machine does |
| which part's colour each triangle is drawn in, and the planes parts share | 5 to 6.5 |
| taking the triangles apart into pieces | 1.4 |
| copying those, 500 KB, to the graphics device, the first time it is shown | 1 |

- **A pass is cut into 30 steps a second**, in eights, or into fewer: as many as there are whole values, for a parameter that is whole, or as
  many as can be made in a minute, which the second step tells. The panel says so.
- **They are made on threads of their own**, as many as half the processors and at most eight. A slate interpreter, a document and its
  solids belong to one thread, so each thread reads the item from its text, as a file is read, and has all of its own. What crosses
  is frozen: a `Step`, which is triangles and where they stand, and holds no solid.
- **They are made from far apart to near**, every eighth and so on, so that it plays coarsely as soon as eight are there.
- **A step is the item's own triangles at that value**, joined as the item's are and in its colours, so it looks as the item does standing still to the
  last pixel. The triangles are taken apart into the pieces that hang together, so that one which stands still is kept and sent
  to the device once. That holds while the box round the whole item stays the same, since the kernel orders its triangles by it; and parts that
  touch are one piece, so most of the engine is kept anew for each step.
- **The colours are worked out once, with the step**, and never while it plays. Where nothing but colour, picture and glow differs from the step before, no solid is joined.
- **What is kept comes to at most 1 GB**, the device's copy counted and the pictures on the parts too. Where the steps do not fit, every second or fourth of them is
  kept, which the panel says too.
- **Any other change throws them away**: another parameter, the script, the item's place or size, or anything else in the document. This is seen
  by the document's root, once each frame.
- **A step whose run fails stops it**, and the panel has the run's sentence, after the value it failed at.

The engine's 120 steps are ready in 2.5 to 5 seconds on a busy machine and hold about 120 MB, the device's copy counted. They play at the display's 120 pictures a second, with
the view being turned or not.

**`--frames <directory>`** writes the steps as pictures with no window, `0000.png` and on, for a film. `--steps` says how many, and otherwise it is as
many as the window would have were the script fast. They are all of one size and through one camera. Which way it looks is known beforehand, so of
every step it is noted how far anything goes towards the four sides of the picture, and the camera stands as near as
holds all of that (`Framing`). So every step is made before the first picture is drawn. They are drawn in turn, on the one device. A
directory with something in it is refused, and so is `--set` of the parameter that is played. README.md has the line that joins them.

## Machines

A script can make a thing with joints and put it in a position: a robot arm, a crane, a lamp. What is known of joints is in the
module `joints`, which knows nothing of slate or of a document.

**A machine is a tree of named joints**, each standing in a place of the part it is on: fixed, a hinge with a
range or without end, a slider, and a ball, whose range is a cone and a twist or three angles. A **pose** is what every
joint is set to, a plain value that is compared, copied and blended. From a pose come the places of all the parts. `reach`
sets the joints between the ground and a part so that a point of it comes to a target, and the part is turned as asked
if that was asked. It goes step by step (damped least squares) from up to ten beginnings that are always the same, keeps
every joint in its range, always ends, and says how far off it stopped. It is the first answer found; `.aim`, and a scene that runs (§ A scene that
runs), take of all that are found the one that moves the joints least.

**One rule for ranges.** A number a script writes is refused at its line when it is past a joint's range. What Tekton works
out, by reaching or by blending, is held at the range, and a part that falls short is
said in what the script prints: "`hook` cannot reach there: it stops 12.7 mm away". In a blend every joint turns or slides, so
no part changes its length.

```slate
// A crane half way from rest to its load, with a crate on its hook.
val crane = jointed(box(100, 100, 20)).
    hinge("post", box(10, 10, 100), { at: [0, 0, 20] }).
    hinge("boom", box(10, 10, 80), { at: [0, 0, 100], axis: "y", from: -90, to: 120 }).
    slider("hook", box(4, 4, 10), { at: [0, 0, 80], from: 0, to: 40 })
val there = crane.reach("hook", [60, 60, 180])
val half = blend(crane, there, 0.5)

show(half)
show(half.hold("hook", box(20, 20, 20).at(0, 0, 10)))
```

| word | what it does |
|---|---|
| `jointed(solid)` | what stands still, or nothing |
| `.hinge(name, solid, { on, at, turned, axis, from, to, start })` | a part that turns about `axis`. The solid is made about its hinge; `at` is where that is on the part `on`, which is the one added last if none is named. Without `from` and `to` it goes round for ever |
| `.slider(name, solid, options)` | the same for one that slides along its axis, in millimetres |
| `.ball(name, solid, { on, at, turned, axis, cone, twist })` | one that leans up to `cone` degrees and twists up to `twist` either way |
| `.fixed(name, solid, { on, at, turned })` | one that does not move by itself |
| `.set({ boom: 40, neck: { bend: 10, turn: 30 } })` | joints in degrees or millimetres. A ball has `bend`, `out` and `turn`, and one that is not named stays as it was |
| `.reach(name, [x, y, z], { point, turn, along, way, from })` | a point of that part brought to a target, and the part `turn`ed like that, or its direction `along` pointing that `way`. Only the joints from the one named `from` on move |
| `.aim(name, [x, y, z], { point, along, from })` | the machine set so that the direction `along` of that part, from `point`, goes through a target, with the least movement |
| `blend(a, b, t)` | the part `t` of the way from one setting of a machine to another; `t` may be a slider |
| `.where(name, { point })` | `{ x, y, z, turn }` of a part, or of a point of it |
| `.hold(name, solid)` | the solid put where that part is. It is made about the origin of the part |
| `.at`, `.turned`, `.parts()` | moved and turned as a solid is; its solids, to cut or join |
| `.camera(name, { on, at, to or along, up, fov, size, background, creases, halo })` | a camera on the part `on` (§ Cameras in the scene) |
| `.light(name, { on, at, to or along, up, color, strength, reach, size, cone })` | a light on the part `on` (§ Lights) |
| `.range_finder(name, { on, at, to or along, up, reach, rays, spread })` | a range finder on the part `on` (§ Range finders in the scene) |

`script/robot_arm.sl` is an example, with its target on three sliders.

**What a tree of joints cannot do**, and where it would go:

- **A loop**: a four-bar linkage, a crank and its piston, a ring of atoms. It would be a list of pairs of points that must
  meet beside the tree, which `reach` would solve for all at once as it now does for one.
- **Joints that drive each other**, as gears do. It would be a rule by which one joint's value follows another's, applied before the places
  of the parts are worked out.
- **Forces**, weight and balance. Nothing knows how heavy a part is, or whether what is made would fall over.

One more limit: a document holds no machine of its own, only the script that makes it.

### One solid with joints in it

`skinned(solid)` is for what should bend and not come apart at its joints: an animal, a cable, a model read from a file. **It is a machine
with one solid for all its joints**, so it has the words of a machine with the same names, options, ranges and refusals, and two things differ:

```slate
val rod = skinned(cylinder(20, 200)).
    hinge("low", { at: [0, 0, 70], axis: "y", from: -90, to: 90 }).
    hinge("high", { at: [0, 0, 140], axis: "y", from: -90, to: 90 })

show(rod.set({ low: 30, high: 40 }))
for f in rod.facts() do print(f)
```

- **A joint has no solid of its own**, only a name and its options. There may be 400 of them, as in any machine.
- **`at` is where the joint is in the solid as it stands**, whatever it is on, as the solid is there before its joints are. `axis` is along the
  solid's own axes too, unless the joint is `turned`.

| word | what it does |
|---|---|
| `skinned(solid, { soft })` | the solid, with no joints yet. `soft` is how many times as long as usual the stretch is in which it bends, from 0.25 to 4 |
| `skinned(surface, { smooth, soft, others })` | the same of a surface (§ Surfaces as they were drawn). One that has shares is bent by those (Shares that are given, below), and `others` is the joint that takes the names with none of their own. Any other is made a solid first, as `.solid({ smooth })` does |
| `.hinge`, `.slider`, `.ball`, `.fixed` `(name, { on, at, turned, axis, ..., end })` | a joint. Its part runs from `at` to the joints on it. `end` says where it runs to instead, and it then reaches out from there to each joint on it that stands aside |
| `.set`, `.reach`, `.aim`, `.where`, `.hold`, `.at`, `.turned`, `.parts()`, `blend` | as a machine's. `.parts()[0]` is the bent solid, to cut, colour or join |
| `.carry(name, solid)` | another solid that lies on it and bends with it, a layer (What goes with the joints, below) |
| `.carry(name, solid, { on: joint })` | a stiff thing, which goes whole with that joint |
| `.bulge(name, { from, at, to, end, thick, ... })` | a soft volume under its surface, which swells as its ends come together (Soft volumes, below) |
| `.facts()` | a list with a record for what stands still, whose `joint` is `null`, and one for each joint: how much of the surface `follows` it, from 0 to 1, the box that is in now as `min` and `max`, and how much of its bone is `inside` the solid. Then one for each thing carried: its `name`, its `joint` or `null`, its box now, and how far its `nearest` and its `farthest` corner are from the surface with the joints at rest, less than nothing for one inside the solid |

**Where a part goes.** The last joint of a limb goes on the way the one before it went, out to the skin. One that stands alone, or is one of several
on the same part, or stands elsewhere than where the part under it ends, is asked for an `end`. What stands still is what lies behind the first joint. To say so
oneself, and to have several joints on it, begin with `.fixed("body", { at, end })`.

**How far a bend reaches.** As usual, the skin of a limb goes over from one part to the next, from a twentieth to all but a twentieth, within half the limb's thickness on
either side of the joint. A limb takes hold of what it stands on as far. So a joint close under the skin bends it sharply: 2 mm under it, the skin goes over within about that. In a crossbar 16 mm thick, with a limb on one end leaning by 40 degrees,
the bar moves 0.6 mm beside the limb, 0.04 mm in the middle and nothing at the far end; with `soft: 0.25`, 0.2 mm beside the limb and nothing in the middle. **A stiff thing wants a small `soft`** and its joint at
the face the limb stands on, and not in the middle of the bar, or the part of the bar above the joint goes with the limb.

**What is said without being asked**, among what the script prints: a joint outside the solid, one that nothing follows, and a position in
which the surface goes through itself, with the two parts, the place and how many millimetres across it is. That last is exact, and a small one is the crease inside a sharp
bend: a straight rod has one from about 75 degrees. Its faces cross there and the solid is not clean to print.

Which of the surface follows which joint is worked out when it is first needed, once in a run for a solid and its joints, and not
again for another position. `script/lizard.sl` is the example: a soft shape with 17 joints, in three positions.

**Shares that are given.** How much of the surface follows each joint is worked out for a solid. Models often come with that already decided, corner by corner, which other programs call
skin weights or vertex groups, and a script may want to decide it itself. Then the surface is given its shares, and `skinned` takes the surface:

```slate
val file = parseJSON(text("lamp.json")).value
var lamp = skinned(surface("lamp.obj").shared(file.shares))

for j in file.joints do
    lamp = if j.parent == null then lamp.fixed(j.name, { at: j.at }) else lamp.ball(j.name, { on: j.parent, at: j.at })
```

| | worked out | given |
|---|---|---|
| what it takes | any solid, and a joint's `at` and sometimes its `end` | a surface whose corners have shares for the joints' names |
| good for | what has none, and where one does not want to think of it | a model that came with them, or a part that must stay stiff or go over in just one place |
| how it bends | by the joints and a bone half way through each, with corners added where it bends | by the joints, each corner where they would take it, averaged by its shares, and mended after that; no corner is added |
| what closes it | it is a solid already | each open edge gets a lid after the bending; nothing is mended |

- **Given shares are made for that plain way of bending**, so that is what they get, and two things it does badly are mended without being asked: a part that turns about its own line does not sweep along what lies beside it, and what is left is made a
  little more even (§ Skins on joints). Nothing moves at rest, and what goes with one part alone goes just where that part does. Where more corners are wanted, `.finer` on the surface makes them, and mixes the shares as it does the places.
- **`.shared` takes a record**, with an area of that surface (§ Which part of a surface is meant) or a list of `[corner, share]` for each name, corners by their numbers from 0; those not listed have 0. Called again, it adds
  names and replaces those given again. A corner listed twice under one name is refused, and so is a share below 0.
- **Shares go along** with the surface through every word that answers one. Only what comes of a solid has none.
- **Each corner's are divided by their sum**, so they need not add up to one. A corner that has none takes those of the nearest along the surface that has some. Where a whole piece has none, it goes with what stands still, and that is said.
- **Names and joints.** A joint without shares of its name moves only what is on it. Shares for names with no joint are refused, as most likely a joint was forgotten, unless the script says who takes them: `skinned(s, { others: "arm" })`.
- **Bones are not asked about**, so no `end` is ever needed, nothing is said of joints outside the solid, and `inside` in `.facts()` is null.
- **The surface is bent as it was drawn**, so every corner it had is there by its number. It must therefore be sound as it is: no edge with more than two faces, no faces against each other, and no two openings that meet at a corner. Corners drawn
  twice in one place, as some programs write them along a seam, make the surface fall into pieces there, each closed for itself.
- **What bends is drawn smooth**, as any solid with joints in it, whatever `smooth` says. `soft` has only to do with how finely a layer carried on it is divided.
- **It is made for many joints.** On an Apple silicon Mac, `.shared` takes 60 thousand pairs for 20 thousand corners in 10 ms. A surface of 55 thousand triangles with 160 joints is bound in 20 ms, and a position
  of it is bent, closed and made a shape in about 80 ms, with about as long again to look for where it goes through itself. `.reach` with a chain of 400 joints takes at most 60 ms.

`script/lamp.sl` is the example: a desk lamp with 14 joints, read in a loop from `lamp.json` with the shares of its 1026 corners, in two positions.

**What goes with the joints.** A hose has a sleeve over it and a clamp on it, an arm its soft boots, an animal a collar and a saddle cloth:

```slate
val k = rod.carry("sleeve", tube(24, 120, 1).at(0, 0, 40).colored("#8d99ae")).
    carry("clamp", tube(28, 10, 4).at(0, 0, 170).colored("#c0c6cc"), { on: "high" })

show(k.set({ low: 30, high: 40 }))
```

- **A layer bends as what is under it does**: each of its corners takes the shares of the place on the surface it lies over. It gets more corners where it bends, as the
  solid itself does, so a box of 12 triangles will do for a strip.
- **A stiff thing keeps its shape to the last bit**, whatever bends beside it, and the gap to what bends is the script's to leave. `on: null` is refused: what stands still
  can be carried by a `.fixed` joint.
- **Both are given where they stand with the joints at rest**, and go along with every word of the solid. Joints may be added after them too.
- `.parts()` is the skinned solid and then what it carries, in the order it was given, and `show` shows them all, each in its own colour. A layer is drawn smooth, as the skinned
  solid is, and a stiff thing as it was.
- **A layer farther off than a quarter of the solid's size** is spoken of, as it is most likely in the wrong place. Only the solid itself is looked at for going through itself.

`script/hose.sl` is the example: a hose with three joints, a ribbed sleeve, a bellows, a clamp and a nozzle.

**Soft volumes.** A cushion between two boards grows thicker as they close. Nothing of that is in the joints, which only take
the surface along. `.bulge` puts a soft volume under the surface, fastened at its two ends to two parts:

```slate
val k = lever.bulge("inside", { from: "foot", at: [9, 0, 45], to: "arm", end: [7, 0, 185], thick: 30, reach: 14, swell: 2 })

show(k.set({ arm: 75 }))
```

| option | what it says |
|---|---|
| `from`, `to` | the joint that each end goes with. One that is not said is on what stands still |
| `at`, `end` | where the two ends are, in the solid as it stands with its joints at rest |
| `thick` | how thick it is at rest, where it is thickest |
| `swell` | how much it thickens as it shortens, from 0 to 12: 1, which is usual, keeps its volume, 0 keeps its thickness, and more makes more of it |
| `peak` | how far along it is thickest, from 0.1 to 0.9, and half way where it is not said |
| `reach` | how many millimetres outside it the surface still goes with it, half of `thick` where it is not said |
| `against` | the name of a joint, or several in a list, whose parts it gives way to: it is pressed flat there and does not go in |

- **Its thickness comes from how long it is now**: `thick` times the root of (length at rest / length now), to the power of `swell`. It never gets more than four times as thick. Drawn out longer than at rest it thins as its volume has it, whatever `swell` says.
- **With the joints at rest nothing moves**, and neither does it where no bulge has another length than at rest. The shape is that of the position and nothing else, so the frames of a film may be drawn in any order.
- **`swell: 1` is often less than one expects.** One that becomes a third shorter is a fifth thicker, and no more. What looks right is found by eye.
- **What one of them is against, all of them give way to**, and the parts named there do not bulge themselves.
- A layer goes out with the surface it lies on. A stiff thing goes with its joint alone.
- `.facts()` has a record for each after all else: its `name`, the joints it goes `from` and `to`, how `long` and how `thick` it is now, and how long it was at `rest`.

`script/soft_lever.sl` is the example: a lever that bends, without a bulge and with one, with sliders for both the bend and the swell.

**In a running Tekton** a script item's state (`GET /tekton/state`) has `printed`, so the facts and the warnings are read there too.

## Cameras in the scene

A script can put cameras in its scene and pictures are taken through them. What they are made of is in the module `lens`, apart from
`camera`, which is the window's own view.

```slate
camera("front", { at: [0, -300, 100], to: [0, 0, 40], fov: 40, size: [800, 600] })
show(crane.camera("hook", { on: "trolley", at: [16, 0, -2], along: [0, 0, -1], up: "x" }).set({ boom: 40 }))
```

| word | what it does |
|---|---|
| `camera(name, { at, to or along, up, fov, size, background, creases, halo })` | a camera that stands still in the scene. It needs no `show` |
| `.camera(name, { on, at, to or along, up, fov, size, background })` | one on a part of a machine or a joint of `skinned`, in the scene where that is shown. `on` and `at` are as for `.hinge`: the part added last if none is named |

`at` and `to` are points, lists or what `.where` answers. `along`, in the place of `to`, is the way it looks, and `up` the way that is
up in its picture: `"x"`, `"y"`, `"z"` or a list. Without `up` that is z, and for a camera that looks straight up or down, the way that has x
to the right. `fov` is from the bottom of the picture to its top, 1 to 170 degrees, 50 if not said; `size` is in pixels, 16 to 4096 a
side, 640 by 480 if not said; `background` is a colour, and without one the picture is clear where there is nothing. `creases` is how dark its creases are, 0 to 1 (§ Creases), and `halo` how strong the halo round what glows is (§ Parts that glow). A name has up to 60 bytes
and is for one camera; a script has up to 64.

- **A camera is no solid.** It is no part, and the export, the sizes in the report and every other picture are as they were without it.
- **It goes with what carries it**: a joint, the machine's `.at` and `.turned`, and in a document the item its script made, whether that is moved by
  hand, turned, stretched, mirrored, grouped or played. A stretch takes it where it takes the point it stands at, and it looks at what it looked at; its
  field of view stays. **Its picture is never a mirror image**: mirrored, it stands on the other side and sees what an eye there would. Nothing is kept of it in a file but the script, so Ungroup and Edit Mesh, which drop the script,
  drop its cameras. `.parts()` gives solids only.
- **What is seen** is every solid in its own colours, the one that carries the camera too, and no bed, loose hole or selection. The back of a
  face is not drawn, so a camera inside a solid sees out of it.
- **The near limit is 0.1 mm and there is no far one.** Depth is 1 at the near limit and goes down to 0 at no end of distance, in 32 bit
  floats, which tells apart two faces at a like part of their distance wherever they are, so a small near limit costs nothing.
- **Two items with a camera of one name**, a copy among them, have `eye` and `eye 2`.

`./tekton --camera hook --picture down.png crane_camera.sl` takes a picture as large as the camera says, or as `--size` does, never trimmed;
with `--frames`, one of each step from where the camera is in it. `--report` ends with the `cameras`, where there are any: `name`, `item`
(`null` for a script), `at`, `along`, `up`, `fov`, `size` and `background`. A name that is not there is refused with those that are. In the
window **View > Camera hook** looks through it, with a line where its picture ends, and choosing it again, Escape, Frame All or a named view goes back; nothing is picked or turned
meanwhile. `script/crane_camera.sl` is an example.

## Range finders in the scene

A script can stand range finders in its scene, each of which says how far it is to the first thing in its way. Where one stands and how it
is called is as for a camera (`lens`, over what both have in common, `Stand`); what it finds is worked out in `facts`.

```slate
range_finder("front", { at: [0, -50, 20], along: "y", reach: 400 })
show(crane.range_finder("hook", { on: "trolley", along: [0, 0, -1], rays: [9, 5], spread: [40, 20] }).set({ boom: 40 }))
```

| word | what it does |
|---|---|
| `range_finder(name, { at, to or along, up, reach, rays, spread })` | a range finder that stands still in the scene. It needs no `show` |
| `.range_finder(name, { on, at, to or along, up, reach, rays, spread })` | one on a part of a machine or a joint of `skinned`, as `.camera` is |

`reach` is the greatest distance it measures, and without one it measures any. `rays` and `spread` are for several rays at once: how many go
side by side and how many degrees are between the first and the last, or both as `[across, down]`, at most 360 and 180 degrees. The
angles between them are equal, the middle one goes `along`, and `up` says which way is up in them. A script has up to 64 range finders, which send
up to 10000 rays altogether.

- **It is no solid**, and changes no export, size or picture. It goes with what carries it as a camera does, and a stretch leaves its `reach`
  as it is.
- **It measures against the triangles that are shown**, with no picture made: every solid where it stands, holes cut, and the one that carries the
  finder too. A loose hole is not in the way. The corners of the triangles have seven digits, so a distance is good to some microns in a
  scene of a metre.
- **Only a face that is turned toward it stops it.** So on a face it measures away from that with nothing in the way, and into
  that, 0. Within a micron of a face it is on it. Inside a solid it measures out of it, to the first thing beyond, from where it stands.
- **Solids that touch or press into each other are as one**, as they are to a printer: what is buried is no surface. So a script's parts
  measure the same whether each stands by itself, as on the command line, or all are joined as one item.

`--report` ends with the `range_finders`, where there are any, and `GET /tekton/range_finder` answers them (§ Driving it without a person):

```json
{"name":"height","item":null,"at":[-60,0,94],"along":[0,0,-1],"up":[0,1,0],"reach":200,"distance":66,
 "met":{"at":[-60,0,28],"item":null,"name":"height_gauge","part":4,"joint":null}}
```

`distance` is `null` with nothing in reach, and so is `met`. In `met`, `item` is the thing that was met, in a group the one in it, and `null` for a script on the
command line; `part` is which of its script's parts, from 1 in the order they were shown, and `joint` the one that part is on. They are `null` where that is not
known: on a face that a hole of a group cut, in a mesh that bends, and while a parameter is played. With several rays the `distance` is the
shortest, and `distances` has them all, a list for each row from the top, each from the left.

**A script is not told what its finders find.** The scene is whole only once the script has ended, so an answer in the script would be of what was shown before that line,
and each would have the kernel build it once more. `script/height_gauge.sl` is an example.

## A scene that runs

Press **Run** beside a script that has joints or names, or View > Run the Scene, and time passes in the scene: a program sends its things to other places and sets its
joints (§ Driving it without a person), and its cameras and range finders answer for where everything is at that moment. **Stop** puts the document's picture back.
`running` holds it, and knows of no window and no clock.

- **The document is not changed.** What runs is made from it and is never saved, exported or undone. Whatever changes the document meanwhile, a
  script's parameter too, ends it, and the state says so: what ran would be of things that are no longer so.
- **Nothing is made again.** What is drawn is a document made aside, the stage, whose things are the finished parts with the very triangles they have, and a moment is
  only where each of them stands (`Stands`). So no script runs and no solid is built, and a joint set here stands where the script's own `set` has it.
- **What is moved by itself is a body**: each thing on the ground, and each that a script shows by a `name`, which goes with its script's item. It has a place, a
  turn, and how fast both change. Joints carry what is on them, cameras, range finders and what `.hold` put there too.
- **Time goes in steps of 1/120 s**, and the window runs as many as the clock has gone on. A movement is worked out from the step it began at and not from
  the step before, so nothing drifts and the same commands give the same scene to the last digit.
- **A movement eases** in and out, or goes evenly with `ease=no`. A command for what is already moving takes over from the place and, where it eases, the speed it has. Of two in
  one instant the later holds. A way and a turn are apart, and so is each joint.
- **A joint told to go past its range is refused**, in the words a script is refused with, and the command does nothing at all. One sent back at great speed is held at
  the end of its range on the way.
- **A place and an angle are the scene's**, also for what goes with something else, and where that is when it is told. `to` turns the short way; `by` turns all
  the way, as many times round as it says.

**A person moves things in it with the mouse**, running or paused, by the gestures of the ordinary window:

| gesture | what it does |
|---|---|
| press a thing and drag | slides it level, by the grid |
| drag the arrow over what was last pressed | raises and lowers it, down to the ground |
| drag the curve at its foot | turns it about the vertical through its middle, by 15° |
| Shift, with any of them | no grid and no steps |
| Option, and press | takes the whole thing on the ground, where a part of it has a name of its own |
| click | stops a thing that is moving, and puts the arrow and the curve on it |
| drag beside the things | turns the view; panning and zooming wait while something is held |

- **What is taken is a body**: what a script shows by a `name`, by itself, or else the whole thing on the ground. A part on a joint takes all that it is a part of; no joint is bent by hand.
- **It changes the running scene and nothing else**, not the document, undo or the file, and Stop puts all back. A scene that ends in the middle of a drag ends that too.
- **A press takes a thing at once**, so one that is moving is stopped under the pointer. The command that moved and turned it ends; its joints, what stands on it and all else go on.
- **A command to move or turn what is held is refused** with a 409 and does nothing: a hand and a program would pull at one thing. Its joints are set all the same.
- **What is held stays where the hand has it in the scene**, though what carries it moves. Let go, it goes with its carrier again from there.
- **The state says so** in `hand`: what it `holds`, what was last `let_go`, when and from where to where, and how many `times`. A press that changed nothing is not told of.
- Things go through one another, `Rigid` or not, and nothing climbs onto what is under it or falls: a thing stays at the height it has until the arrow is dragged.
  What is held counts as standing still: its `speed` is 0 and it has `arrived`.

**A chain of joints works out its own values** for where a point of its last part is to come, or what a direction of it is to point at:

```
reach?joint=hand&point=0,0,40&thing=crate&where=0,0,1&gap=20&along=z&way=0,0,-1&from=shoulder&in=2
aim?range_finder=tip&thing=crate&in=1
```

| parameter | what it says |
|---|---|
| `joint`, `point`, `along` | the part, a point of it and a direction of it, in its own coordinates. `id` or `name` says whose joint, where two have one. A `camera` or a `range_finder` on a joint says all three by itself |
| `to`, or `thing` or `thing_id` | a place in the scene, or a thing there |
| `where` | which place of the thing: its `middle`, which is that of the box round it along its own axes, as where nothing is said; the nearest place on its `surface`; or a direction in the scene, for the last place of it that way from its middle |
| `gap` | how many millimetres short of that the point stops, on the way it comes, or out to the side that `where` names. For `reach` alone, as `way` and `straight` |
| `way` | the way `along` is to point in the scene at the end. The part may be turned about that in any way |
| `from`, or `joints` | the joint the chain begins with, or a list of those that may move. Without them all do that carry the part |
| `near=yes` | go as near as it gets where it cannot arrive, which is refused otherwise |
| `straight=yes` | the point goes along a straight line, and `speed` is its own. Otherwise each joint goes straight to its value, so the point goes by an arc, and `speed` is that of the joint with the longest way |

- **The answer** has what the joints are `set` to, as `joints?to=` takes it, whether it is `reached`, and what is left: `off` in millimetres, for `aim` how far past the place the
  line goes, and `off_degrees`. `held_by` are the joints whose range keeps it from coming nearer. With `--run` the `answers` are in the state at the end.
- **The joints move as little as they can**, every one within its range (`joints/reaching`). One command from one setting always has one answer. Ten beginnings are tried, which
  nothing proves to be enough: a chain among narrow ranges may have a setting that is not found.
- **What is aimed keeps its distance**: its point comes to no less than half as far from the place as it was, unless there is no other way. So it points and does not arrive.
- **Everything is taken as it stands when it is told.** A target, a carrier or another joint that is moving goes on and is not followed, and the answer names it under `moving`.
- **Nothing is avoided**: the chain goes through what is in its way, itself too.
- A straight line is refused where the joints cannot follow it from the setting they are in, though the end of it could be reached another way.

**What a script shows with `fixed: true` stays put**, with a name or without: a board, a wall, a machine that is bolted down, whose joints move all the same. No command moves, turns or takes it, and a
drag on it turns the view. What it is in stays put too, so without a name that is all of the script's that has none. The state has `fixed` for each of the `things`. It changes nothing where no scene runs.

**A part takes hold of a thing and lets it go** (`running/holding`):

```
take?joint=hand&thing=crate&within=2
release?thing=crate
```

- **What is held goes with the part as it stood at that moment**, without a jump, and its joints, cameras and what it holds itself go with it. Nothing pulls or falls, and nothing is in its
  way: it simply goes along. Let go, it stays where it is, goes again with what carried it before, and may be sent about.
- `joint`, with `id` or `name` where two have one, is the part that holds; `name` or `id` alone is a thing that does, which needs no joints. `thing` or `thing_id` is what it takes.
- **`within` takes it only if the surfaces are that near**, and refuses with the distance there is otherwise. That is between the triangles as they stand, those of the part with what is fixed to it
  and those of the thing with what goes with it: 0 where they touch or cross, and for one wholly inside the other the way to the surface round it. It takes some 5 ms for a part with the thing beside it, and
  a tenth of a second where there are a quarter of a million triangles.
- **The answer** has where it is held, `at`: its origin in the part's own coordinates, which is a `point` that `reach` takes, so `reach?joint=hand&point=<at>&to=50,0,20` sets it down there. And the
  `distance` where `within` was given, and `taken_from`.
- **What another holds is handed over**, and `taken_from` names who had it. **A person's hand takes it from the part too**, for good, and the state's `hand` has the same `taken_from`; what a hand has,
  nothing else takes until that lets go. **Nothing takes itself or what carries it**, or would carry it again once let go.
- **What is held is not sent anywhere**: `move` and `turn` are refused, naming who holds it. One that is moving when it is taken is taken where it is, and that movement is over.
- **A part that is stretched or a mirror image of itself** holds as well. What it holds is never stretched: its origin goes with the part as a point of it, and it turns as the part's axes do.
- `release?joint=hand` lets go of all that the part holds, `release?name=arm` of all that the thing and its joints do, and `release` alone of everything. The answer has the names, `let_go`.
- In the state each of the `things` has who it is `held_by`: the `id` and `name` of a thing and the `joint`, or `null`.
- `reach` and `aim` refuse a thing that the very joints that would move carry. With `from` or `joints` without those, one arm reaches for what another holds.

**What glows is switched, and a colour changed** (`running/shining`), and no solid or triangle is made for it:

```
glow?name=lamp&to=1
glow?name=lamp&to=0.2&color=ff8a2a&in=0.5
color?name=sign&to=c8553d&in=1
light?name=desk&to=0&in=0.5
light?name=desk&to=2&color=ff8a2a
```

- `name`, `id` and `joint` say what, as for `move` and `joints`. A thing is taken with its joints and what goes with it, but for what has a name of its own.
- **`glow`** takes `to`, from 0 to 10 (§ Parts that glow), or `color`, what it glows in, or both. **Where the script says of some faces how they glow, be it 0, those alone are switched**, so the cap of a lamp
  that is one solid with its glass stays dark. Otherwise all of it is.
- **`color`** takes `to`, six hexadecimal digits. It is the colour of all of it. A picture stays over it.
- **`light`** is for a light (§ Lights), by its `name`, which may be left out where there is one: `to` is its strength, from 0 to 100, and `color` what it shines in. It changes the light alone, and the glass that glows round it is switched by `glow`.
  The state has the `lights` as they shine now.
- **`in`** is how many seconds it fades for, eased unless `ease=no`; without it it is there at once. A command for what is fading goes on from what is seen. `halt` leaves it as it stands.
- A thing counts as at rest once it has faded, for `wait` and for the end of a film.

**A program can be answered when something has arrived**, over the socket:

```
move?name=cart&to=150,-60,0&in=2&wait=yes
wait?name=crane&limit=20
```

- **`wait=yes`** beside any command waits for what that command sends. **`wait`** by itself waits until a thing with its joints and all that goes with it is at rest, or a `joint`, or with nothing named
  everything, whatever is told meanwhile. `limit` is the most seconds; without it that is the time it takes and ten more.
- **The answer is the state**, in which `arrived` is whether what was waited for has, `arrives_in` being everything's still, and then what the command itself tells. `ended_by` is its `arrival`, or the
  `limit`, or what left nothing to wait for: another `command` that sends it elsewhere or stops it, a person's `hand` that took it, a `pause`, or the `stop` or the end of the scene. Those answer at once, with `arrived` false.
- The window goes on drawing and others are answered meanwhile (`running/waiting`).

`script/pointer.sl` and `script/pointer.txt` are an example. A command takes 1 to 3 ms on a chain of 7 joints and 3 to 11 on one of 20, a straight line among them.

What it does not do: the joints of `skinned` bend one solid, which would have to be made again, so they stand as the script set them and a command for one is
refused. What is in a group that cuts, or an item that is hollowed or is a hole, moves as one thing. A `turn` goes about the thing's own origin.
Parts that touch are drawn each by itself, so two faces in one place may show through one another.

**Without a window** a file has the commands, each line the seconds and then what is asked over the socket:

```
0     move?name=cart&to=150,-60,0&in=2
0.5   joints?to={"mast":-22,"trolley":160}&in=2
2.5   joints?to={"hook":110}&speed=60
```

`./tekton --run yard.txt yard.sl` prints the state once all has arrived, or with `--at 3` after three seconds, with what the cameras and range finders have then. `--picture`
draws that moment and `--frames` all of it, 30 pictures a second, through `--camera` too. A line that is refused is named, and nothing is written. An empty line and one
that begins with `#` say nothing. Nothing waits there, since each line has its time. `script/yard.sl` and `script/yard.txt` are an example.

## Skins on joints

`skinning` bends any closed mesh by any tree of joints (§ Machines). It knows nothing of documents or slate: a tail,
a lamp's hose and a fork are bent by the same code, and its tests bend those.

- **A `Skin`** is a mesh as it was drawn, with up to four bones and their shares at each corner. It may be open: `solid_of` closes every
  open edge with a lid made after the bending, so what comes out is a closed solid that can be cut and exported.
- **A `Rig`** says, for each part of the tree, where it stood in the drawing and what its joint wants. A joint may have a bone that goes
  **half way**, for what lies over the joint itself; a limb may **share its twist** along its length, as a forearm does; and a joint may
  ask that the **fold** inside it be smoothed as it closes. These are numbers for each joint and no code for any one of them.
- **A `Layer`** is a loose sheet over a skin: how far each of its corners is lifted off the surface, and the least it may ever be. It is bent
  with what is under it, laid again on what has come to face up, evened where it folds, and its open edges are evened too, so a hem
  stays a clean line and nothing comes through it.
- **`seated`** brings the edge of a mesh onto another solid's surface through a stretch of a given length, so the two meet with no step.
- **`closed_round`** (in `joints`) closes a chain of hinges round a thing that is known only by how far a point is from it: each joint turns
  until its link touches, or until the next one would have no room.

**Bones are blended linearly**, corner by corner. What that does badly is cured where it can be, and how depends on where the shares come from:

- **Worked-out shares get the half-way bones** and the shared twist. They reach no farther than half a limb's thickness, so that is enough.
- **Given shares are mended after the blending** (`mending.sysl`), as they often reach far: part of a limb's joint is in the side of what it stands on, 100 mm off. When the limb is then raised and turned about its
  own line, that turn sweeps the far corners round, and they stand up as a ridge beside the limb. The blending is not what is wrong there, nor how the raise is divided among the joints: without the turn there is no ridge.
  - **A turn about a part's own line is taken by place.** A corner that a part shares with what carries the part takes of it by how far along the part it lies: none at the joint, all at the next one. One that goes wholly with the part, or with what is on it, takes all. What is
    taken back is smoothed over the surface. It is let go again between 150 and 180 degrees of turn, so that half a turn to the left and to the right are the same place, and no angle has a step.
  - **Then a quarter of a delta mush** (Mancewicz and others, 2014): the bent surface is smoothed, more where a corner is shared by halves and far from the joint, and what the same smoothing took off it at rest is put back, turned as the surface is. All of it took the swell of the joint away too.
  - Corners of one part alone, and those of an open edge, are held in all of this.
  - **It is quick enough for every picture of a film**: of 55,000 triangles with 3,500 corners to smooth, a position takes 2.5 ms, and with 12,700 of them 23 ms. Binding takes 12 and 31 ms. Both smoothings are by conjugate gradients, as the shares are (below).

These were compared on a limb raised by 166 degrees in three joints, with shares from a file, and on rods of known size:

| way | the raised limb | rods |
|---|---|---|
| linear | a ridge beside the limb, 6 to 7 mm deep; the volume as it was | bent by 140 degrees 0.96 of the volume, wrung by 140 0.93 |
| dual quaternions | no ridge, but 12 % more volume, a bulge | 1.00, both |
| half-way bones | the ridge as before | 0.98 and 0.97 |
| delta mush or its direct form (Le and Lewis, 2019), all of it | the ridge a little rounder | 0.97 bent, with half-way bones |
| as rigid as possible (Sorkine and Alexa, 2007) | the side falls in, 13 % less | 0.95 bent |
| the turn by place, and a quarter of a delta mush | the ridge about 3 mm deep and rounder; 3 % more volume | 0.96 bent, 0.96 wrung |

**The shares of any closed surface are worked out from its joints** (`bound`), as heat that spreads from each bone over the surface (Baran and
Popović, "Automatic Rigging and Animation of 3D Characters", 2007): a Laplacian with cotangent weights, and each corner drawn to its nearest bone with the
strength 4 / distance². Where two parts have some of a corner, the bone half way between them takes as much from both. They sum to one, and
**a corner goes with every bone that has some of it**: where a neck and two legs meet there are seven, and keeping the four largest left the skin there ragged.

- **The equations are solved by conjugate gradients**, scaled by the diagonal. The matrix is symmetric and has seven numbers in a row; a direct solver would
  fill it in, and its steps here go as the corners across a limb and not as their number. It stops where no share would change by a hundred-millionth, and
  the same input gives the same bits.
- **Shares cannot be negative.** Every weight of the Laplacian is held between 0.01 and 10, so no corner is ever warmer than the warmest beside it, however thin or
  blunt the triangles are. What that costs is that over needles the heat spreads a little unevenly.
- **How near a bone is counts through the solid and along its skin, and never across the air between two limbs.** A corner that sees a bone is as far from it
  as the straight way is long. Where that way leaves the solid and goes into it again, the bone is as far as the way over the skin to a corner that does
  see it, and on. So a finger does not take the skin of the next, and the end of a crossbar still knows its own stem. A way into a hollow and no
  further is clear, so a hose has its bone in its hollow. It costs a ray or two for each corner. What it cannot tell apart is two limbs that are
  joined where they touch: those are one.
- **A piece of the surface that sees no bone**, as a ring round a finger, goes with the nearest bones, seen or not. It bends with them, and is not kept stiff.
- **A coarse surface gets more corners where it bends** (`refined`). A side is divided until it is no longer than 0.35 of its distance from the nearest joint, and
  flat faces are divided as Delaunay would, so that a box of 12 triangles bends and a cylinder's strips do not turn into needles. No point of the surface moves by more than a
  ten-millionth of its size. A rod takes some 1,800 triangles for each joint.
- **At most 400,000 triangles**, those added among them; past that it is refused.
- **Where a position crosses itself** every side is tried against every triangle that is near it, and a crossing that was there before the joints moved does not count.

Times on an M5 Pro, for a solid with 8 joints: 10 ms for 1,000 triangles (which become 3,000), 40 ms for 10,000 and 1.1 s for 100,000, once; and then for each position 4 ms,
15 ms and 0.11 s, three quarters of it to see whether it crosses itself.

More joints, for a long solid with one after another, which takes the longest, and for a ball with all of them round its middle:

| triangles | 10 joints | 36 joints | 60 joints |
|---|---|---|---|
| 12,800 | 0.06 s, 0.04 s | 0.17 s, 0.09 s | 0.28 s, 0.12 s |
| 49,928 | 0.40 s, 0.26 s | 1.2 s, 0.56 s | 2.0 s, 0.75 s |
| 100,352 | 1.1 s, 0.69 s | 3.4 s, 1.5 s | 5.4 s, 1.9 s |

That is 3 billionths of a second for each joint and each triangle, times the square root of the triangles, and some less for the ball. **One run may come to 10 s by that count**, in which the triangles
are those there are once the solid is divided at its joints; it is asked before the shares are worked out, so what is too much is refused at once.

**Shares that were decided elsewhere are used as they are** (`bound_as_given`): each joint has one bone and no other, a corner's shares are divided by their sum, and no corner is added; what the blending does badly is mended after it. The surface may be open, as a `Skin` may.

**A soft volume under the surface pushes it out** (`bulging.sysl`). It is a spindle between two places, each taken along by its part, and its thickness is worked out from how long it now is. For a position:

1. The joints bend the surface and it is mended, as without any.
2. Each corner goes out along the way the surface looks there, by as much as the spindle has grown at that place along it. It goes less the farther it was from the spindle at rest, and not at all where
   it faced the spindle, as the next limb does. Where several push one corner, the third root of the sum of their cubes counts, so there is no edge between two of them.
3. That is spread over the surface twice, over 0.7 of the reach, by the equations that mend given shares (`smoothing.sysl`). Spread once it would leave a point where the push is strongest. It fades out between one reach and two
   from the bulge, so there is no step where it ends. Ways that go out all round a rod are shorter once they are spread, so how far they go is spread by itself, and each is made as long as that, but never more than 1.6 times what it was: with more, faces turn over on the inside of a bend.
4. What is given way to is a wall: the triangles whose corners have 0.7 or more of their shares in its parts. Each corner stops on its way out where it would go in through the wall, a little before it. How much it was drawn back by
   is spread too, over 0.45 of the reach, three times, and last each is stopped once more. Where nothing is pressed nothing changes by that. A corner with less of its shares in those parts is pushed the less the more it has, so the wall itself stands still and there is no step beside it.

- **Nothing of this is done where no bulge has another length than at rest**, and then the surface is to the last bit what it is without them. So is that of a solid that has none.
- **What moves the surface moves a layer on it**, by the same way as the mending does.
- **Which corners a bulge has, and by how much, is worked out once**: about 15 ms on a surface of 45,000 corners. Then each position of it takes about 17 ms longer with six of them and 18 ms with twelve, where it takes 86 ms in all without any.

**What bulges do badly.** No forces are worked out: nothing sags, shakes or slides under the surface, and what is pressed away in one place does not come out in another, so there volume is lost.
A rod between two blocks that is pressed shorter by a tenth to a half, with a bulge as thick as itself and `swell: 1`, still loses between a half and three fifths of what it loses without one, as a spindle is thin at its ends. A bulge is straight from end to end and does not lie round what is between, so one over the outside of a hinge goes through it. Only what is named in `against`
stops it, and only corners are stopped, so a sharp edge of the wall may show between two. Swollen past its volume it folds the surface in a narrow hollow: on a rod that bends round a bulge no face turns over up to 120 degrees with `swell: 1`, nor up to 60 with `swell: 4`, but from about 75 some do with `swell: 2`. The surface that bulges has no more corners for it, so a coarse one bulges in facets.

**What it does badly.** The inside of a bend past about 75 degrees crosses itself, as nothing pushes the skin apart. A twist of a hinge or a ball is taken up within the
limb's thickness, and not along the whole limb. Skin has no weight, and a limb bulges only where it was given something that does: a rod loses 0.2 % of its volume at 45 degrees and 1 % at 90. Two limbs that a position brings together go through each other, which is said and not prevented. And the joints are put in by hand, in
numbers.

With given shares, what stands beside a raised limb comes out up to 11 mm wider than by blending alone, on a thing 1,700 mm high, as the turn no longer draws it in. A hinge bent by 140 degrees still loses 5 % of the volume of a rod ten times as long as it is thick, and what stands on
the outside of it is drawn together by a quarter. On top of a joint that is folded right up, the surface is pressed into a notch. None of that is mended.

**What lies on a skin takes its shares from the place it lies over** (`lying_on`), mixed evenly between the three corners of the face there.

- **Which place that is** is not always the nearest: between two limbs that lie close, the outer side of one's sleeve is nearer to the other limb. Nor does a corner's own side tell, as the
  outer side of one sleeve there looks just like the inner side of the other's. So each corner is first asked how much farther off the nearest face is that looks the other way, which is how sure its
  place is. Each piece of the layer is then gone over from its surest corner on, always to the surest beside those done, and a corner takes the nearest place whose face does not look
  against what its neighbours lie on. The corners between the limbs come last, between others that are settled. So the inner and the outer side of a layer always go with the same
  limb, and nothing is asked about which side is which.
- **The nearest face that looks some way** is found in the boxes that the surface keeps its triangles in, each of which also knows which ways its triangles look.
- **It is worked out once in a run** for a solid and a skin, and counts against the same limits. 48,672 triangles over 100,352 take 0.15 s, and then 1 ms for a position and 9 ms to make a solid of it;
  12 ms in all in a script.
- **What mends the surface under it moves it too**, by as much, so it stays over the same place. In a rod wrung by 90 degrees a layer that lay 1 mm off lies from 0.66 to 1 mm off, and by 140 from 0.25.
- **Where a layer goes across a hollow**, as under a limb that hangs close, two of its corners side by side lie over places far apart, one on the limb and one beside it: 3 mm and 35 mm in one case. Raised, the
  side between them would be drawn out as far as the two go apart, and the faces there fold over. So where the places of a side are more than three times as far apart as its ends, and their shares differ by more than a
  fiftieth, the corners round it are laid along the surface between the two (`evening.sysl`): down into the hollow and up again, as far off on either side as that way is long. They are then
  laid evenly among each other, 30 times over. So they still go with places of the surface. Every other corner keeps its place to the last bit, and at rest nothing moves.
  - In a shell 7 mm off a block with a limb beside it, lifted by 160 degrees, the longest side in the hollow was drawn out 105 times, and is 6.6; 123 sides were folded, and 12 are. Up to 100 degrees none is.
  - To smooth the shares over the layer itself is simpler and no cure: halfway between two parts far turned, a corner goes straight across and not round, so the layer went up to 9 mm under the surface and its edge was drawn in.
  - It costs about a microsecond for each corner that is moved and each time: 0.18 s for 7,000 of them, once. A position takes no longer.
  - **Not where the way over the surface is more than five times as long as straight across**, as from one of two long limbs side by side to the other, or where there is none. A band round both is still drawn out between them.
  - An open edge that goes across a hollow sinks a little into it, and a thin layer that is drawn out far may still have its two sides come through each other there, which shows as a dark speck at most.
- **Nothing pushes a layer out.** A sleeve 1 mm off a rod 20 mm thick is from 0.85 to 1.11 mm off it in a bend by 45 degrees, and in one by 90 from 0.99 to 1.19 on the outside, while inside the bend, where the
  rod goes through itself, it is up to 0.54 mm in the rod. So a thin layer shows through at a sharp bend, and waves as high as a bellows' go through each other inside one. A larger `soft` helps: with 2.5, the sleeve and the
  bellows of `script/hose.sl`, 0.4 mm off, do not touch the hose bent by 72 degrees.
- **What it cannot tell** is where a whole piece of a layer lies between two limbs and nowhere else, as a button there: it goes with the nearer. And a layer thicker than the limb under it, with
  another as close, may take some of that one's.

## One mesh in several forms

`forms/` holds one mesh drawn in several forms, what other programs call shape keys or morph targets, and answers the mesh between
them for any amount of each. So one model has a slider from slim to stout, from shut to open, from new to worn. Nothing in it
knows what the mesh is of.

```slate
val cup = model("cup.obj")
val f = forms(cup, { open: model("cup open.obj"), worn: model("cup worn.obj") })

print(f)
show(f.blend({ open: param("open", 0.4, { min: 0, max: 1 }), worn: 1 }).colored("#4f8f8b"))
```

- **A blend is the base and, for each form, its amount times the way each corner goes from the base to it.** 0 is the base and 1 the
  form, corner for corner, amounts add, and a form that is not named has 0. The order of the names means nothing. An amount may be from -10 to 10: past
  1 is further than the form, and below 0 the other way.
- **A corner goes along a straight line.** So half of a form that is turned is not half the turn but the straight way across, which is
  narrower: 1.5% at 20 degrees, 13% at 60. What turns about an axis is a joint (§ Machines), or has a form for each step of its turn.
- **The plainest way to say it is a record**, in both words: the names are the script's own, a slider goes where its amount is, and `{ belly, twist }` is
  enough where the parameters are called as the forms are.
- **What `.blend` answers is a solid like any other**, a mesh: placed, coloured, hollowed, cut, joined, found and changed by asking, exported. It stands
  where its corners came to, and has the colour of the base.

**A form is another solid of the same build**, and corner 7 of one is corner 7 of the other: as many corners, and the same three in
every triangle. **A match is never guessed.** What does not match is refused at the line of `forms`, with how many corners each has, or the first triangle
that differs and where. Two solids are of one build where

- one was made of the other by `.moved`, `.turned` or `.stretched` with a question, or by moving, turning and scaling the whole;
- both were read from files that were written of one mesh, its corners moved and nothing else done. These keep what the reading gave them, of any
  size up to its limits. A model of several parts is one solid of them all, as below;
- or both come out alike as editable meshes, which is what any other solid is taken as, with its limit of 10,000 faces. **The kernel numbers the corners of
  what it builds by where they stand**, so two solids built by the same words with other sizes are often not drawn alike, and then they are refused. Where one of the solids was changed by asking, all of them
  are taken as editable meshes, so that a model and what was made of it still match.

**Which triangles fill a flat face is no difference.** A form that lifts one corner of a box folds its top along a diagonal, and the base
is then drawn with that diagonal too, its surface the same. Two forms that fold one face along different lines have no mesh in common and are refused.

**What reading a file does to the order of corners:**

| file | the order |
|---|---|
| OBJ | corners are numbered as the lines of faces first name them, and those no face names go. Two files with the same lines of faces agree, wherever their corners are |
| 3MF | the file's own order, less the corners no triangle has |
| STL | it has no numbers: a corner is a place, numbered as the triangles first come to it. Two agree where they have the same triangles in the same order and the same corners meet in both |
| mended | what closes, drops or joins something numbers anew. Two files mended alike still agree; where pieces that overlap were joined by the kernel they seldom do |

So a list of moves by the corner numbers of an OBJ, as some programs keep their morph targets, cannot be used: `table` or `text` reads the
file, but nothing keeps those numbers. It would take the file's own number of each corner carried through the reading, the mending and a saved document.

**What a blend can break is told.** One that encloses nothing, or is inside out, is refused at its line with the amounts. One that touches or passes through itself, or is folded
over so that triangles lie back on those beside them, is made, and a line is printed saying so, as it is for a model file. `.facts` tells the same of any amounts without making anything,
so that a script, or whoever writes it, can look before it chooses:

- `f.facts()` has how many `corners` and `triangles` there are, and for each of `forms` its `name`, how many `corners` it moves, the `furthest` of them in
  millimetres, and the box of what moves as `min` and `max`, over the base and the form. `print(f)` says the same in lines.
- `f.facts({ open: 2 })` has the `size`, the `volume`, which is below 0 for one inside out, how many triangles are `turned_over`, and a place where it `crosses`
  itself, or null. Where the base has pieces that touch already, only what passes right through is told.

**The forms are matched once in a run**, and a blend is adding up. Ten forms of a mesh of 100,000 triangles are matched in a few hundredths of a second, and each blend of them,
looked at and made a solid, takes 0.12 seconds.
The meshes of all the forms and blends of a run may come to 10 million triangles, and a mesh has at most 200 forms.

`script/twist_vase.sl` is a vase of one prism with a slider each for its belly, its twist and its lip.

## Soft shapes

A handle or an animal is made of **lumps that melt into one another**. The module is `soft`; it knows of no document or
script, and the script's words are made with it.

```slate
val body = limb([[0, -30, 40, 28], [0, 30, 40, 24]])
val leg = limb([[9, -26, 36, 13], [9, -26, 0, 9]])
val eye = egg(6).at(6, -42, 48).scooped()

show(soft([body, leg, leg.mirrored("x"), eye, eye.mirrored("x")], { blend: 6 }).colored("#b98a5e"))
```

What is soft is **drawn smooth**: its shape says so, and its mesh carries the surface's normals, with an edge kept wherever two faces
meet at more than 40 degrees. So are a solid bent by joints inside it and the solid of a surface that asks for it, and nothing else.

| word | what it does |
|---|---|
| `egg(d)`, `egg(w, d, h)` | a lump about the origin, so many millimetres across |
| `limb(points)` | a lump along a smooth curve through 2 to 32 points, round at both ends. A point is `[x, y, z, width]`, `[x, y, z, width, depth]`, or `{ at: [x, y, z], width, front, back }`, where `front` and `back` are how far the skin is from the line on those sides |
| `{ front: [x, y, z] }` of `limb` | which way its front is; `-y` where it is not said, and up for a limb that goes from the front to the back |
| `{ blend: mm }` of either | how widely it melts into what is before it: half its thickness where it is not said, and 0 for a crease |
| `{ full: true }` of either | it melts as widely where it runs along another lump, and the two swell there |
| `.at(x, y, z)`, `.turned(x, y, z)`, `.mirrored("x")` | as of a solid |
| `.scooped()` | taken away from the lumps before it in the list, with a soft rim |
| `soft(lumps, { blend, fine })` | the solid they melt into, of at most 64. `blend` is for those that do not say their own, and `fine` how large a triangle is |

A lump is no solid until `soft` has made one of it, and then it is one like any other: cut, joined, coloured, sized and exported. It does
not stand on the ground by itself, as a shape does. The examples are `script/soft_handle.sl` and `script/soft_dog.sl`.

**The surface is where the distance to the lumps is nothing**, blended where two are near (Quilez's smooth minimum) and found on a grid by the
kernel's `level_set`. Four rules keep it clean, for whatever is made with it:

- **Two skins melt as far as they cross**, by the angle between them: fully at a right angle, and not at all where they run the same way. So two
  limbs in one line have no ring where they meet, and folded, the same two fill the crease.
- **A skin's direction leans as its limb tapers**, so two limbs that are thinnest where they meet do not count as running the same way, and no
  crease is left there.
- **A round end goes on as the limb was going**, wider or thinner, and closes from there. An end that began at once drew a ring.
- **A section is four quarters of ovals**, so its front may be fuller than its back, and one side than the other.

**What it cannot do.** A limb may not bend more sharply than it is thick, which `limb` refuses with the point; two limbs that meet do that. Nothing in it is
sharp, so an edge is cut by the kernel afterwards. A detail much smaller than `fine` is lost. Two lumps that lie close by each other melt though
they should not touch, as a finger and a thigh would, unless their blend is small.

Most of the grid is far from the skin, and a coarse table that says so is what makes it quick. One shape may take 12 million points of the grid and a script's
shapes 60 million together, which bounds what a script can make the window wait for.

## Modelling with an AI

An AI models by writing a script, running it, looking at what it made and correcting it. The control socket and
`--shot` (§ Driving it without a person) already show a frame and report the document. This adds two ways to
judge a model, for a file on the command line and for a running application over its socket:

- **Several views in one picture** (`sheet`): `--views sheet.png`, or `GET /tekton/views`. Six panels: angled, front,
  right and top, then the solid sliced both ways, the cut face in a colour of its own. One view hides a mistake, and a
  slice shows how thick a wall is and whether a hole goes through. The straight views and the slices are at one
  scale, and each title gives the lengths it shows. A slice goes through the middle, or through the middle of the
  largest piece where the middle falls between pieces. No window opens, but the graphics device needs the desktop
  session; elsewhere it is refused with that reason.
- **Facts as text** (`facts`): `--report`, or `GET /tekton/report`, answers one line of JSON about the solid a printer
  would be sent: `size`, `min`, `max`, `volume`, `area`, `on_bed`, `fits_printer`, `thinnest_wall` (how thick, and the
  two points it is between), `cavities` (hollows closed inside), `loose_holes` (which cut nothing), and `pieces`, each
  with its box, volume, `through_holes`, and the `nearest` other piece and the `gap` to it. A picture can be misjudged
  where a number cannot. A wall is measured by rays straight in from points over every face to a face looking the
  other way within about 30 degrees, so it is exact between parallel sides and the least of the places measured
  between slanted ones; an edge or a tip where faces meet is not a wall. Past 200 pieces `nearest` is `null`.

A document with nothing solid is refused by both, with the export's reason.

**The faces, edges and corners of an object are found by asking and changed by a command** (§ Finding parts of a mesh by asking),
in a script by its words (§ Scripting) and in a running application over its socket. A plate bent up into a bracket from outside:

```
t() { curl -s --unix-socket tekton.sock "$@"; }
t -X POST 'http://tekton/click?ref=palette.box'
t http://tekton/tekton/mesh -G -d id=1 --data-urlencode 'find=faces up'
t http://tekton/tekton/mesh/edit -d id=1
t http://tekton/tekton/mesh/stretch -d find=faces -d by=3,2,0.25 -d about=0,0,0
t http://tekton/tekton/mesh/extrude -d 'find=faces back' -d by=5
t http://tekton/tekton/mesh/extrude -d 'find=faces up furthest back' -d by=30
t http://tekton/tekton/mesh/stretch -d by=0.5,1,1
t -X POST http://tekton/tekton/mesh/done
t http://tekton/tekton/views -o views.png
```

**A script is run by naming it**, a file ending in `.sl` in any case, where a document would be named:

```
tekton --views sheet.png --report hook.sl
tekton --set width=40 --set screws=3 --export hook.stl hook.sl
tekton --parameters hook.sl
tekton --save hook.tekton hook.sl
```

- `--views`, `--picture`, `--export`, `--report`, `--parameters` and `--save` go together in any mix, in one run of the
  script. With none of them it is refused, since no window opens a script yet.
- **`--set name=value`**, as often as wanted, sets a parameter. The kind the script declared decides what the value is, so
  `10` is a number for one parameter and a text for another. A name the script does not declare, a value of the wrong kind,
  one outside the range, a fraction for a parameter that is always whole, and a name given twice are each refused in a
  sentence: somebody typed them, and a part made of another value than the one asked for is a wrong answer.
- **`--parameters`** lists what may be set, in the script's order. Every parameter has every key: `name`, `kind`
  (`number`, `flag` or `choice`), `value` (used in this run), `default`, `min`, `max`, `step`, `whole`, `label` and
  `choices`, those its kind has not being `null`, `false` or `[]`.
- **Standard output is one line of JSON or nothing**: `--report` alone is the facts as they are for a document,
  `--parameters` alone is `{"parameters":[...]}`, and both are `{"parameters":[...],"report":{...}}`.
- **`--save part.tekton`** writes a document that holds the script as one scripted item with the values `--set` gave it,
  standing where the script put it, and the model files the script used, so the window can open it and go on. Ungroup gives its plain parts. Like an export
  it replaces what is there. No option may write over the script itself, or a model it uses, by any name or link they have.
- **What the script prints goes to standard error**, and so does a failure, after it, as one line with status 1:
  ``error: hook.sl:3: the width of `box` must be more than 0, and this is 0``. Nothing is written then: everything is
  built, measured and drawn before the first file is.

Not built yet:

- **Edges finished after combining.** `.rounded` and `.chamfered` are for a box or a cylinder before it is combined. The
  kernel has no operation for the edges of any other solid, and nothing that says which edges a person means. Taking a
  faceted ball off a solid and putting it back (its Minkowski operations) would round every outward edge at once and none
  exactly, and its smoothing bends the flat faces too.

- **A shared model**: when a script's file changes on disk, the open window runs it again, so one side writes while the
  other watches, moves the sliders and says what is wrong. Slider values the person set are kept where the parameter
  still exists and its range still allows them.

## Driving it without a person

Everything runs without a window, so a test or an agent can use the application the way a person does:

- **The document is a library.** Every edit is a command with no interface attached, so model
  behaviour is tested directly, and undo is tested against every command.
- **A running application can be controlled live, the way a browser is through its developer tools.**
  Started with `--control <socket>`, it serves HTTP on a private Unix socket through `syslui-sdl`, so
  `curl --unix-socket <socket> http://tekton/snapshot` is a complete client. The routes are `GET /snapshot`
  (the controls on screen, each with a reference; the palette's are `palette.box` and so on),
  `POST /click?ref=<name>`, and sdl3's `/click`, `/drag`, `/key`, `/type`, `/wait`, `/state` and `/shot`.
  Input feeds the same event path a real window does, so a click that misses a handle misses here too, and
  `/shot` is the real frame, the 3D viewport included. Without the flag, nothing listens.
  **A person can watch it happen.** Control runs in the real window, and the controlled pointer is drawn
  over the frame with a mark while a button is held; a drag moves at a watchable pace.
  **Tekton's own routes**, added through `syslui-sdl`'s `routes` (asked before the built-ins; everything
  else passes on to them):
  - `GET /tekton/state` answers one line of JSON: `items` (the document's tree: each node's `id`, `kind`, `hole`,
    `position`, `size` in millimetres along its own axes, `rotation` as `[w,x,y,z]`, for a round shape its `segments`,
    for one with a hole clearance its `clearance`, for a box or cylinder with finished edges its `edge_radius` and
    (chamfered) `edge_style`, for a polygon prism its `sides`, for a tube its `tube_wall`, for an intersection or a hull `mode`,
    for a sketched shape its `outline` with an extrusion's `height` and `top`, a revolved shape's `angle` or a loft's
    `height` and `top_outline`, for a hollow node `wall` and `open_top`, for a group its `children`, for a mesh its `name` and how many
    `triangles` it has, for an editable mesh its `name` and how many `faces`, `edges` and `corners`, and for a scripted
    item also `script`: its `name`, `parameters` as `--parameters` prints them, what the script `printed`, `values`, and `failure`, which is `null`
    or the `sentence`, `line` and `printed` of the run that left it with no parts), `selection` (ids, in the order
    chosen), `camera` (`target`, `distance`, `yaw`, `tilt`, `fov`, `projection` as `perspective` or `orthographic`, and
    `view`: the named view it is at or turning to, or `custom`), `file` (the path, or `null`), `dirty`, `rigid` and
    `drawing`: `null`, or the outline on the drawing board as the `id` of its shape (`null` for a new one, which has a
    `making`, `extrude` or `revolve`), its `end` as `bottom` or `top` for a loft's or for an extrusion's new top, the
    `tool` (`select`, `pen`, `rectangle` or `circle`), the `selection` (`part` as `corner`, `edge` or `loop`, with its
    `loop` and `index`), whether it is `usable` as an outline now and if not the `problem`, and where the sheet is: its
    `scale` in points a millimetre, the `center` of the view in millimetres and the outline's `origin` in the window, so
    (x, y) is at `origin` + (x, -y) times `scale`. `editing` is `null`, or the object whose mesh is being edited: its `id`,
    what is `picked` (`faces`, `edges`, each as its two corners, and `corners`) by their numbers in its skin, the `place` in the middle of them on
    the board and whether the next drag is `extruding`. `cameras` are those in the scene, as `--report` has them, and `through` the
    name of the one the window looks through, or `null`; `range_finders` is what the range finders in the scene find. A number JSON cannot spell is `null`.
  - `GET /tekton/report` and `GET /tekton/views` answer the facts and the sheet of § Modelling with an AI, or a 409 with
    the reason when nothing is solid.
  - **`GET /tekton/camera?name=hook`** answers the PNG through that camera in the scene, as large as it says or as `&size=WxH` does. The name may be left
    out where there is one camera. The window's view stays as it is, and what is played is seen as it is shown. It takes some hundredths of a second, and has no creases
    (§ Creases) unless `&creases=0.8` asks for them, which is slower, and no halo without `&halo=0.6`. 404 for a
    name that is not there, with those that are, and 400 for a size that cannot be.
  - **`GET /tekton/range_finder?name=front`** answers what that range finder finds in the scene as it is shown, or without a name what each does,
    as `{"range_finders":[...]}` (§ Range finders in the scene). No picture is made for it: in
    a scene of a hundred parts one ray takes some milliseconds and ten thousand from one finder some 30. 404 for a name that is not there, with those that are.
  - **`GET /tekton/mesh`** answers which parts of an object answer the question `find`, `faces` where there is none, and changes
    nothing: the object need not be an editable mesh. `id` is the object, or else the one being edited or the only one selected.
    `POST /tekton/mesh/edit` begins to edit it as Edit Mesh does; `/pick` picks what `find` asks for; `/move` (`by` one number, out, or
    x,y,z), `/turn` (`by` degrees about x,y,z), `/stretch` (`by` one factor or three) and `/extrude` (`by` a distance) change what
    `find` asks for, or what is picked where there is none; and `/done` ends it. `/turn` and `/stretch` take a point `about` which to do it.
    Parameters go in the query or, as `curl -d` sends them, in the body.

    **Each is what a person would have done**: on the screen at once, one undo step, and what it changed is picked. All but `/done` answer
    one line: the object's `id`, how many `faces`, `edges` and `corners` it has, the box round it as `min` and `max`, after a
    change whether anything was `changed` and what the counts `was`, and then `found`, how many parts answered or are picked now, with the facts
    of at most `limit` (20, up to 1000) of them in `parts`, `from` the one that is asked for; `next` is where the rest begin, or `null`.

    A refusal is `{"error":"why"}` and leaves the shape and what is picked as they were: 400 for a request that cannot be read, 404 for no
    such object, and 409 for a question nothing answers, an edit the kernel refuses, an object that is not the one being edited,
    **and anything that comes while a person is dragging**, drawing an outline or being asked about a file. It is to be sent again, and
    never waits.
  - `POST /tekton/undo` and `/tekton/redo` go one step back and forward, and answer whether there is another and, in `editing`, the
    mesh being edited as above. With nothing to undo it is a 409.
  - **`POST /tekton/run`** runs the scene (§ A scene that runs), or goes on with one that is paused; `/tekton/run/pause` holds it and `/tekton/run/stop` ends it. Each
    answers what `GET /tekton/run` does: the `time`, whether all has `arrived` and in how many seconds it will, `arrives_in`; the `things`, each with its
    `position`, `rotation`, `velocity`, `spin`, `target`, who it is `held_by` and whether it is `fixed`; and the `joints`, each with its `value`, its range `from` and `to`, `speed` and `target`;
    and `hand`: what a person `holds`, `null` or its `id` and `name`, `since` when and whether it `took_over` from a command or from what held it, `taken_from`, what was last `let_go`, `at` which second, `from` where
    and its `position` and `rotation` now, and how many `times` something was. `/drag` and `/click` move things as a person's mouse does.
  - While it runs, **`/tekton/run/move?name=crate&to=100,0,0&in=2`** sends a thing to a place in the scene, or `by` a way; **`/tekton/run/turn?id=1&by=90&axis=z&in=2`** turns it by an
    angle, or `to` one; **`/tekton/run/joints?to={"boom":40,"neck":{"bend":10}}&speed=60`** sets joints, which arrive together, or moves them `by` so much;
    **`/tekton/run/reach?joint=hand&to=100,0,50&in=2`** brings a part to a place or a thing, and **`/tekton/run/aim?range_finder=tip&thing=crate`** points one at it (§ A scene that runs);
    **`/tekton/run/take?joint=hand&thing=crate&within=2`** has a part take hold of a thing that is near enough, and **`/tekton/run/release?thing=crate`** let it go; **`/tekton/run/glow?name=lamp&to=1`** and **`/tekton/run/color?name=sign&to=c8553d`** change its light and colour; **`/tekton/run/light?name=desk&to=0`** switch a light; and
    **`/tekton/run/halt?name=crate`** stops a thing with its joints, `&joint=boom` one joint, and nothing named everything. `in` is the seconds it takes, 1 where nothing is said and 0 for at once, and `speed`
    the millimetres or degrees a second it goes at its fastest. A thing is named by `id`, by the `name` its script shows it by, or by both where two have one name.
  - **Each answers at once with `arrives_in`**, the seconds until it is there, which is known beforehand and not a guess. **With `&wait=yes` it answers when that is there**, and
    **`/tekton/run/wait?name=crate&limit=20`** when a thing, a joint or everything is at rest, either with the state and whether it has `arrived` (§ A scene that runs).
  - `POST /tekton/play` and `/tekton/pause` do what the button at a script's parameter does (§ Playing a parameter), and
    answer `playing` as the state has it: `null`, or the `item`, the `parameter`, whether it is `playing`, the `value` shown, and how
    many steps are `prepared`, `of` how many, and whether that is `done`. To play where there is nothing to play is a 409.
  - `POST /tekton/quit` quits at once, asking nothing about unsaved changes, so a session nobody can answer
    can be ended; the answer is sent, and the program exits on the next frame. A `GET` of it is refused.
    The window's own close still asks.

  **`--no-confirm`** never asks about unsaved changes: Quit, closing the window, a signal to end (`kill`), New and Open go on as if
  Don't Save had been chosen. It is for a program that starts and stops Tekton, with the window shown or not. `--hidden` has it in it.

  **`--hidden`**, meant with `--control`, creates the window hidden: it paints every frame as usual,
  `/shot` reads it back, and nothing appears on the screen. It still needs a desktop session (Aqua) to
  open at all; there is no headless mode below that.
- **Work with no window at all** is `batch`: `--export`, `--views`, `--picture` and `--report` for a document, and those with
  `--set`, `--parameters`, `--frames` and `--save` for a script (§ Modelling with an AI). `--camera` has a picture seen through a camera in the scene. **A model file is taken as a document is**:
  `--picture part.png part.stl`. `--save part.tekton part.stl` writes a document that holds it, and `--import lid.3mf`, as
  often as wanted, brings a model into the document that is named, or into a new one. `--unit cm`, or `mm`, `inch` or `m`,
  says what the numbers of the STL and OBJ files named are in; without it they are millimetres, and a size that looks wrong
  for that has a line saying so, or the end of the sentence that refuses it. What was mended or left out of a
  model is on standard error, a line each after the file's name. Standard output holds only what was asked
  to be told, and any failure, a mistake in the options too, is one line on standard error and status 1.
- **Screenshots are real frames**: the same GPU pass and interface, read back into a PNG. Pixel
  assertions run against a fixed camera and size. `--menu <title>` takes one with that menu open.

Most of this belongs below Tekton, so every application gets it. sdl3 owns the socket, input
by coordinates through `SDL_PushEvent` (the real event path), and reading a frame back into a PNG, so any
SDL program can be controlled. syslUI adds what SDL cannot know: named controls and the snapshot of what
is on screen. syslui-sdl joins the two. Tekton adds only its own `state` and `quit` routes and its viewport.

**Building stays fast by keeping layers apart.** The document, kernel glue and renderer are modules with
their own tests, so most changes never need the whole application linked or a window opened.

## Stages

**The order of what is left** is by use, not by the numbers below, which say what each item is:

1. In slate: stopping a run, and the restricted mode. **Done**, since slate 0.6.0 (§ Scripting).
2. The loop in § Modelling with an AI, over the shapes there are now.
3. Sketching (in item 7), by mouse and from slate alike. **Done** (§ Sketched shapes, and the outline words in
   § Scripting).
4. Importing models as mesh shapes. A model file is read (§ Reading model files), held, edited and saved as a mesh (§ The
   document), brought in from the command line and from the window (§ The interface), and used by a script (§ Scripting).
5. Edit Mesh and Smooth, on what was imported and on any other item. An item is turned into an editable mesh, and what is
   picked of it moved, turned, stretched and extruded, held and saved (§ Editable meshes), with no way to it in the window.
6. Text and threads.
7. The rest of item 7.

1. SDL_GPU in the sdl3 binding, proved by rendering offscreen and reading the pixels back.
2. A viewport in syslUI and syslui-sdl: a view whose rectangle the application draws 3D into, plus the
   offscreen driver.
3. Shapes, orbit camera, picking, and handles.
4. Solid or hole, groups, undo.
5. Saving and opening, then STL and 3MF export.
6. Printing: the printer's bed in the viewport, control over facets on round shapes, measuring, align, mirror
   and array, hole clearances, chamfers, text.
   The bed is done: the Prusa CORE One's 250 × 220 mm bed, gridded and bordered, with its 270 mm build
   volume outlined (View → Build Volume), all from one `Printer` value, and `/tekton/state` reports
   `outside_volume` when a solid reaches past it.
   - **Facets are done**: every round shape (cylinder, sphere, cone, torus) has its own `segments`, 64 unless
     set, edited in the panel, held to 3–512, one undo step, saved in the file and used by the STL export.
   - Mirror and align, in an Arrange menu: Mirror X/Y/Z reflects the selection along a ground axis through the
     middle of its box, stored as a node's reflection along its own nearest axis (`mirror` in a file) so a
     transform's scale stays positive and exported triangles face outward; Align lines up the low side, middle
     or high side of two or more boxes on one axis; Drop to Bed (Cmd+B) lowers or raises the selection onto z = 0.
     Each is one undo step.
   - Duplicate and array: Duplicate (Edit menu, Cmd+D) copies the selection, groups with all their parts, one grid
     step along x, each node with a fresh id and everything else kept, and selects the copies; Array… (Arrange
     menu) puts up a small panel for 1–200 copies in a line along x, y or z at a spacing in mm, or in a ring about
     an upright axis through the selection's middle or the origin, each turned a given angle further. The copies
     stand as things of their own, selected, sharing their originals' triangles. Each is one undo step.
   - **Hole clearances are done**: a box, cylinder, sphere or cone set to Hole has a "Clearance, mm" field (0–2,
     clamped, one undo step) that grows it by that much on every side before it cuts, by stretching it in its own
     frame by twice the clearance per axis, so it is exact on a box, cylinder and sphere however turned, and on a
     cone across its base and height. A torus and a group take none. A solid keeps the value and ignores it; the
     file says `clearance` only when it is not zero; the export, the on-screen hole and `/tekton/state` use it.
   - **Rounded and chamfered edges are done**: a box (all twelve edges and eight corners) or a cylinder (its two
     rims) has an "Edge radius, mm" field and a Round / Chamfer choice in the panel, the radius held to half the
     smallest side, each edit one undo step. The kernel solid (a box made ring by ring, since the kernel's
     hull of eight balls had folds along its rounds, or a revolved profile) is built at the shape's real size, then brought back into the palette's 20 mm box so the transform's
     scale lands it exactly there: sizes and handles are unchanged, and a 40 × 20 × 10 box has 3 mm circular
     rounds, not stretched ellipses. A new scale, or a hole's clearance, builds it again at the new size, keeping
     the radius. A rounded box takes `segments` for smoothness. The file says `edge_radius` and `edge_style =
     chamfer` only when set; the export and `/tekton/state` carry them.
   - **Measuring is done**: the selection's axis-aligned box (joined over a multi-selection) is labelled with its
     width, depth and height in mm on light labels beside the edges facing the camera, and with exactly two
     selected each axis they are apart on gets a thin line between the facing faces labelled "X gap 5" (0 where
     they touch, nothing where they overlap). View → Dimensions shows and hides both; `/tekton/state` reports
     `measure`: `size`, and `gaps` along x, y, z for a pair.
7. The basics every modeller has, at the level of Tinkercad plus sketching, and rigid solids. Each item is one
   undo step per command, saved in the file where it is state, reported in `/tekton/state` where a test or a
   driver would want it, and tested through the document without a window.
   - **Rigid solids** (Arrange → Rigid, on by default, saved with the document): a solid cannot be moved, turned
     or resized into another solid. A drag stops at contact (Manifold's `min_gap`, searched along the move), a
     new shape and Drop to Bed land on whatever is beneath them, so things stack. Holes pass through solids,
     since cutting is their job, and the members of one group do not collide with each other. Shift, which
     already means no snapping, also means no collision for that drag. Off, everything behaves as before.
     **Done** (`document/rigid.sysl`): a body drag, the arrows, the size handles, the arcs and the panel's typed
     numbers all stop at contact; touching is allowed, overlapping (an intersection volume above 10⁻⁴ mm³) is not.
     A motion is followed from where it starts, never judged only where it ends: the kernel's `min_gap` says how
     far nothing can meet, so a step ends at a contact and never past one, and things already touching go on in
     0.25 mm steps checked by volume, so even a 1 mm wall turned 45° stops a fast drag. Boxes are compared before
     the kernel is asked, so a face sliding along a face costs nothing. A move that meets something slides on
     along each axis in turn. A selection moves as one body. Things that already overlap (an old file, or made
     with Rigid off) may move as long as no overlap grows along the way, so they can be pulled apart but not
     pushed further in. Duplicate and Array push a set of copies that would overlap on by further steps (a grid
     step, the spacing, the angle) until clear, and the next set follows it; where no step clears it (no
     spacing, or a ring turning a thing in its own place) the command is refused and says to turn Rigid off.
     Paste pushes its copies on the same way, and the arrow keys stop at contact as a drag does. Mirror, Align and
     Split, being explicit, may overlap or touch (Split's halves meet along the cut and stay there), as may turning
     a hole back into a solid. Everything collides by its own solid: an intersection by what it keeps, a tube's
     bore lets a peg through, and a hollow shell by its walls, so a box open at the top holds what is dropped into
     it. Toggling Rigid is one undo step, a change to save, and `/tekton/state` says `rigid`.
   - **Editing**: Cut, Copy, Paste (Cmd+X/C/V; a paste lands beside the original, a second paste beside that),
     Select All (Cmd+A), arrow keys nudge the selection one grid step in the plan (Shift: one millimetre; Up and
     Down with Cmd: along z), and Shift+drag on empty space selects every item its rectangle touches.
   - **Combining is done**: a group is a Union (the default) or an Intersection, which keeps only what all its
     solids share, its holes then cutting that (the order makes no difference: cutting each part first leaves the
     same). Edit → Intersect (Cmd+Shift+I) groups the selection as one; a group's panel has a Union / Intersect pair.
     One whose solids share nothing is refused, by name, as a group cut away entirely is. Arrange → Split X/Y/Z cuts
     each selected thing the plane through the middle of the selection's box passes through, square to that axis;
     each half is a group of the thing and a box-shaped hole that cuts the other half off, so a half is anything a
     group can be and ungroups back to the whole thing and its cutter (a hole is halved into hole halves, its
     clearance spent on its transform). Arrange → Hollow… (a panel: wall 0.4–20 mm, Closed or Open top) makes each
     selected solid a shell; the wall is the node's, so its panel has a "Shell wall, mm" field (0 fills it again) and a
     Closed / Open top pair, and a resize rebuilds it keeping the wall. A box, cylinder, sphere or cone builds its
     cavity exactly (moved in by the wall, rounds and chamfers with it, a cone's slope parallel); a torus, wedge,
     pyramid, tube, half sphere, polygon prism or group is eroded by a ball (Minkowski difference; about a second for
     a torus), whose wall is nowhere thinner than asked and at most 4.8% thicker, as it is at a level face; a sketched
     shape's cavity is exact but for the few kinds listed under Sketched shapes; a tube's shell is made inside its own wall,
     which stays the tube's. Open carries the whole cavity straight up
     through the node's own top, so a shape that narrows upward (a cone, a sphere, a rounded box) is cut to a sharp rim
     (a sketched shape's only by its topmost section, with its wall kept to the rim: see
     Sketched shapes). A wall that leaves no room is refused. Each command is one undo step; the file says `mode =
     intersect`, `wall` and `open_top` (format 3, written only when used); `/tekton/state` reports `mode`, `wall` and
     `open_top`.
   - **Shapes**: wedge, pyramid, tube (its own wall thickness: "Tube wall, mm", `tube_wall` in the file and in
     `/tekton/state`, apart from a shell's `wall`), half sphere, polygon prism (3–64 sides), each with the
     fields its shape needs, and text (a line of characters, font size, depth) once its kerning is settled.
   - **Interface redesign**: the shape library on the left as icon tiles (a drawn glyph and a short label)
     in collapsible groups — Basic, More, Threads & Text, Imported; on the right the object list above the
     selection's properties; along the top, under the menus, a toolbar of icon buttons with tooltips (undo,
     redo, group, ungroup, align, mirror, Rigid, snap step); a status line along the bottom for the hints the
     panel prints today. Both side panels' widths are dragged, and remembered. The viewport keeps the middle.
   - **Object list**: a panel naming every top-level item (renamable), with hide, show and lock; a hidden item
     is not drawn, picked or exported; a locked one cannot be selected by a click in the viewport.
   - **Workplane**: a new shape is placed on the face under the pointer, standing on it; a Workplane tool
     moves the grid onto a face, so dragging and sketching happen in its plane; a Ruler measures between points.
   - **Snapping to objects**: while dragging, a box's faces, edges and middle snap to another's within a few
     pixels, with a guide line drawn where they meet.
   - **Views**: Top, Front, Right and Home views, perspective or orthographic, and a view cube in the corner.
   - **Files**: import STL, OBJ and 3MF as mesh shapes (moved, turned, scaled, grouped and cut like any
     other), import an SVG's outlines extruded to a depth, export OBJ, and a colour per item carried into 3MF.
   - **Threads**: a thread shape, outside (a bolt, a bottle's neck) or inside (a nut, a lid), from a diameter,
     a pitch, a length and a profile (ISO metric, or a rounder container thread), with a clearance so a lid
     printed with an inside thread fits a neck printed with the matching outside one. It is a shape like any
     other, so it is grouped with a cylinder to make a neck, or with a hole to make a lid. **Done in a script**, as the word `thread`
     (§ Scripting); not yet in the palette.
   - **Section view**: View → Section cuts the view (not the model) along a plane the user drags, so the walls,
     the fit of a lid and the inside of a hollow are seen in cross-section, the cut faces filled.
   - **Push/pull**: dragging a flat face of a shape moves that face along its normal, lengthening or
     shortening the shape on that side only, the opposite face staying where it was.
   - **Printability check**: View → Check for Printing marks walls thinner than the nozzle allows, overhangs
     steeper than the printer bridges without support, and parts too small to print, from the `Printer` value.
   - **Sketching**: on the workplane, draw a closed profile from lines, rectangles, circles, arcs and spline
     curves with typed lengths; Extrude it to a height (straight or tapered) or Revolve it about an axis by an
     angle, or Loft between two profiles on parallel planes. The result is a shape like any other that keeps
     its profiles, so it can be opened and edited again. **Edit outline** on a palette shape, which turns it
     into the sketch that makes it, is done (§ Sketched shapes).
   - **Edit Mesh** (built, with moving and extruding by hand: § Editing a mesh in the window; turning and stretching a pick have commands and no
     handles): any item (a shape, a
     group, an import) can be turned into an editable mesh, a kind of item
     like any other: grouped, cut by holes, arrayed, mirrored, saved. Opened for editing, its vertices, edges
     and faces are selected and moved with the same handles, snapping and typed values as items, and faces are
     extruded and inset, edge loops cut, and edges bevelled. **It stays printable by construction**: every edit
     is checked for a closed, non-self-intersecting surface, and one that would break it is refused with the
     reason, rather than left for the slicer to find.
   - **Smooth**: an editable mesh can be smoothed by subdivision (levels 0–4), its edited cage staying the
     thing that is edited, so organic shapes, a grip that fits a hand, are made by shaping a rough cage. Edges
     can be marked sharp so a smooth body keeps a crisp rim.
8. slate scripting (§ Scripting). Built: scripted items in the document, in files, on the command line and in the panel.
