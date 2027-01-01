"""Everything that is this person's and no method's: which drawings, what lengths, how much is softened, and where clothes and hair end.

Lengths marked H are parts of the height. All others are millimetres of a body 1750 high, and heights are above the hip joints.
Where there are two, they are the man's and the woman's."""

H=1750.                                  # the height everything is made for

# --- the drawings that are blended
PEOPLES=('caucasian','asian','african')  # taken in equal parts
MUSCLE=(.7,.4)                           # how far from average to most muscle
BUST_FULL='female-young-averagemuscle-averageweight-maxcup-averagefirmness'   # the woman's fullest bust,
BUST=.40                                 # and how far to it from the mean

# --- the skeleton it is fitted to, the same numbers as `measures` in figure/skeleton.sysl
MEASURES=(dict(hip=.0627,shoulder=.1078,thigh=.2397,shin=.2504,ankle=.0413,upper_arm=.160,forearm=.155,waist=.0595,chest=.1485,neck=.302,collar=.266),
          dict(hip=.0593,shoulder=.0966,thigh=.2322,shin=.2371,ankle=.0429,upper_arm=.158,forearm=.148,waist=.063,chest=.157,neck=.320,collar=.282))
HANDS=(.95,1.03)                         # how large the hands are made

# --- the shares of the bones
PULL=4.0                                 # how strongly a corner goes with its nearest bone
SMOOTH=8                                 # rounds of smoothing over the trunk
REACH=[('uarm',62,120),('clav',70,190),('thigh',100,165)]   # where a limb's hold on the trunk begins to end, and ends
HEAD_FROM=75                             # above the neck's joint, where everything goes with the head

# --- the face: an oval of it is laid smooth, and a softened relief of what was there is put back: a hint of brow, nose and mouth
FACE=dict(up=32,down=93,wide=59,square=3.,deep=45)   # the oval: above and below the eyes, either side, how square it is, and how far behind the eyes it goes
BLUR=6.5                                 # how far the relief is softened
RELIEF=1.15                              # how much of it is put back; what thins the head afterwards takes some away again

# --- his clothes
SLEEVE,SHORTS=.52,.60                    # where the hems are, along the upper arm and the thigh
HEM=62.                                  # the hem of the shirt
NECKLINE,NECKSLOPE=77.,.55               # the neckline above the shoulder joints, and how it climbs to the back
FALL=(.12,.50)                           # how far the shirt comes in as it hangs, by the height it falls
SEAT,SEAT_FADE=(-110.,110.),90.          # from where to where the shorts span what is hollow, and how soon they begin to
SEAT_SPAN,SEAT_FALL,SEAT_EVEN=.6,.3,16   # how much of it they span, how far they come in below the seat by the height, and how often they are smoothed
DRAPE=(26,8)                             # how much its shape from the chest down is evened
CLEAR=5.                                 # the least it lies off the skin
TIGHT=30.                                # how soon a smoothed patch forgets the shape it had

# --- her clothes, which are her skin moved out by a thickness and cut by a closed line, drawn as it is seen from before and from behind: how far
# to the side, and how high above the hip joints
TANK=dict(thick=4.5,hidden=28.,low=230.,under=75.,
          front=[(-60,35),(230,35),(205,300),(166,395),(132,425),(112,470),(104,520),(102,640),(58,640),(58,540),(50,478),(30,440),(0,428),(-60,428)],
          back=[(-60,35),(230,35),(205,300),(166,395),(128,430),(106,475),(102,520),(102,640),(58,640),(58,560),(48,520),(26,498),(0,492),(-60,492)])
LEGGINGS=dict(thick=2.8,end=.865)        # the end is along the shin
# how it is stretched: smoothed before, over the seat and after; how far apart its corners are; and from what height to what, how soon, how
# much of a hollow it spans, and how far it comes in below its widest place by the height
STRETCH=dict(even=14,seat=16,after=8,corners=7.,spans=[(190.,480.,70.,.9,.55),(-130.,130.,90.,.75,.6)])

# --- the hair, cut out of the head by a closed line drawn as it is seen from the side: how far behind the eyes and how far above them
HAIR=(dict(line=[(-60,74),(-12,72),(8,64),(24,50),(42,38),(47,-10),(61,-10),(62,8),(74,18),(91,11),(99,-12),(104,-42),(124,-60),(300,-66),(300,300),(-60,300)],sides=6.,top=18.,edge=34.),
      dict(line=[(-60,66),(-14,64),(14,54),(38,36),(55,16),(74,19),(93,10),(100,-12),(114,-38),(300,-52),(300,300),(-60,300)],sides=8.,top=14.,edge=36.))

# --- how far apart corners are left where the surface asks for no more
HEAD_CORNERS=dict(ear=3.6,face=5.5,under_hair=15.)
EVENED=3                                 # rounds of smoothing after that
