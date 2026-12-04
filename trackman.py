"""TrackMan PGA Tour averages: launch conditions and the results they produce.

Source: TrackMan's published PGA Tour averages table
(https://www.trackman.com/blog/golf/introducing-updated-tour-averages has the
newer 2023 update, which differs by a few yards for some clubs).
"""

# club: ball speed (mph), launch (deg), spin (rpm), max height (yd), land angle (deg), carry (yd)
TRACKMAN = {
    "Driver":  dict(speed=167, launch=10.9, spin=2686, apex=32, land=38, carry=275),
    "3-wood":  dict(speed=158, launch=9.2,  spin=3655, apex=30, land=43, carry=243),
    "5-wood":  dict(speed=152, launch=9.4,  spin=4350, apex=31, land=47, carry=230),
    "Hybrid":  dict(speed=146, launch=10.2, spin=4437, apex=29, land=47, carry=225),
    "3-iron":  dict(speed=142, launch=10.4, spin=4630, apex=27, land=46, carry=212),
    "4-iron":  dict(speed=137, launch=11.0, spin=4836, apex=28, land=48, carry=203),
    "5-iron":  dict(speed=132, launch=12.1, spin=5361, apex=31, land=49, carry=194),
    "6-iron":  dict(speed=127, launch=14.1, spin=6231, apex=30, land=50, carry=183),
    "7-iron":  dict(speed=120, launch=16.3, spin=7097, apex=32, land=50, carry=172),
    "8-iron":  dict(speed=115, launch=18.1, spin=7998, apex=31, land=50, carry=160),
    "9-iron":  dict(speed=109, launch=20.4, spin=8647, apex=30, land=51, carry=148),
    "PW":      dict(speed=102, launch=24.2, spin=9304, apex=29, land=52, carry=136),
}
