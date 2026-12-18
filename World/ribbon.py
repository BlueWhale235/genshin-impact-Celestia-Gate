"""Registration to the 2560 x 1440 take. One camera, one continuous path.
Only geometry to either side of the way changes phase. The camera, footing,
leaves, supports and threshold stay together in the same world coordinates."""
from dolly import sample,FX,FZ,TAN,FOC,CX,CY,OFF
from math import pi
# Original meters span exactly 25 stone bays per architectural period.
PHASE=10*1714./25
ZOOM=.85478
OX=959.88
OY=670.32
LENS=FOC*ZOOM
def course():
    # Cubic tangents give a restrained approach, with no reversed frames.
    # Smooth the pauses of the capture before the first trip to the gate.
    pts=[(1,642.),(1715,2356.),(2450,3091.),(2640,3281.),
         (2880,3533.),(3021,3686.12),(3043,3707.97),
         (3056,3720.2),(3082,3737.5),(3108,3751.),(3134,3774.1),
         (3161,3793.51),(3187,3818.34),(3213,3846.46),(3239,3872.78),
         (3265,3899.35),(3292,3929.12),(3318,3962.48),(3344,3996.45),(3357,4013.32),
         (3371,4029.95),(3384,4045.62),(3399,4062.84),(3404,4068.44),
         (3409,4073.79),(3415,4079.96),(3420,4085.35),(3426,4090.99),
         (3431,4095.76),(3434,4098.80),(3442,4106.07),(3463,4121.89),
         (3483,4132.04),(3506,4141.29),(3515,4143.43),(3526,4145.27),
         (3536,4145.75),(3543,4145.79),(3574,4145.79),
         (3575,4148.19),(3576,4150.66),(3577,4152.82),(3578,4156.02),
         (3579,4159.56),(3580,4163.34),(3581,4168.33),(3582,4174.23),
         (3583,4182.08),(3584,4186.56),(3585,4199.1),(3586,4213.96),
         (3587,4223.5),(3588,4228.16),(3590,4236.1),(3600,4276.1)]
    return [sample(pts,f) for f in range(1,3601)]
def register(sc,cam):
    cam.data.lens=LENS*36/1920.
    cam.data.shift_x=(960.-OX)/1920.
    cam.data.shift_y=(OY-540.-(CY-540.)*ZOOM)/1920.
    cam.data.name='晴昼 • 录屏标定  /  %.3f mm'%cam.data.lens
    for coll in sc.collection.children:
        if coll.name[:2] in ('02','03','04'):
            for obj in coll.objects:
                if not obj.parent:obj.location.y-=PHASE
    sc['cycle_dolly']=1714.
    sc['reference_offset']=PHASE
    sc['camera_scale']=ZOOM
    sc['first_gate_frame']=3399
