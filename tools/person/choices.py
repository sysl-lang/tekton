"""Everything that is this person's and no method's: which drawings, what lengths, how much is softened, and where clothes and hair end.

Lengths marked H are parts of the height. All others are millimetres of a body 1750 high, and heights are above the hip joints.
Where there are two, they are the man's and the woman's."""

H=1750.                                  # the height everything is made for

# --- the drawings that are blended
PEOPLES=('caucasian','asian','african')  # taken in equal parts
MUSCLE=(.7,.4)                           # how far from average to most muscle

# --- the skeleton it is fitted to, the same numbers as `measures` in figure/skeleton.sysl
MEASURES=(dict(hip=.0627,shoulder=.1078,thigh=.2397,shin=.2504,ankle=.0413,upper_arm=.160,forearm=.155,waist=.0595,chest=.1485,neck=.302,collar=.266),
          dict(hip=.0593,shoulder=.0966,thigh=.2322,shin=.2371,ankle=.0429,upper_arm=.158,forearm=.148,waist=.063,chest=.157,neck=.320,collar=.282))
HANDS=(.95,1.03)                         # how large the hands are made

# --- the shares of the bones
PULL=4.0                                 # how strongly a corner goes with its nearest bone
SMOOTH=8                                 # rounds of smoothing over the trunk
REACH=[('uarm',62,120),('clav',70,190),('thigh',100,165)]   # where a limb's hold on the trunk begins to end, and ends
HEAD_FROM=75                             # above the neck's joint, where everything goes with the head

# --- the face: an oval of it is laid smooth, and a softened relief of what was there may be put back
FACE=dict(up=32,down=93,wide=59,square=3.,deep=45)   # the oval: above and below the eyes, either side, how square it is, and how far behind the eyes it goes
RELIEF=dict(none=0.,hint=1.15)            # how much comes back: wholly smooth, or a hint of brow, nose and mouth
FACES='hint'                             # the one that is made
BLUR=6.5                                  # how far the relief is softened

# --- the clothes
SLEEVE,SHORTS=.52,.60                    # where the hems are, along the upper arm and the thigh
HEM=62.                                  # the hem of the shirt
NECKLINE,NECKSLOPE=77.,.55               # the neckline above the shoulder joints, and how it climbs to the back
FALL=(.14,.22)                           # how far the shirt comes in as it hangs, by the height it falls
TIGHT=30.                                # how soon a smoothed patch forgets the shape it had

# --- the hair, cut out of the head by a closed line drawn as it is seen from the side: how far behind the eyes and how far above them
HAIR=(dict(line=[(-60,74),(-12,72),(8,64),(24,50),(42,38),(47,-10),(61,-10),(62,8),(74,18),(91,11),(99,-12),(104,-42),(124,-60),(300,-66),(300,300),(-60,300)],sides=5.,top=12.,edge=22.),
      dict(line=[(-60,66),(-14,64),(14,54),(38,36),(55,16),(74,19),(93,10),(100,-12),(114,-38),(300,-52),(300,300),(-60,300)],sides=6.,top=9.,edge=26.))

# --- how far apart corners are left where the surface asks for no more
HEAD_CORNERS=dict(ear=3.6,face=5.5,under_hair=15.)
EVENED=3                                 # rounds of smoothing after that
