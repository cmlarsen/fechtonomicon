"""Shared dimensions (metres) and rest skeleton. Figure faces -Y, his left is +X, Z up."""
import numpy as np
HIP_Z=.915; HIP_X=.098; THIGH=.425; SHIN=.41; ANKLE_Z=.08
J=[.095,.185,.275]            # spine joints above the hip line
CLAV=np.array([.035,-.005,.50]) # sternal end, above hip line
SHO=np.array([.185,.0,.515])  # shoulder centre above hip line
NECK=.565; HEADJ=.635; HEADC=.742
UARM=.285; FARM=.25
# feder: origin at the cross, +Z to the point, +X long edge, Y flat normal
BLADE=.96; GRIP_L=.265; POMMEL=.325; HANDLE_R=.0145
TOE_Y=.118; TOE_Z=-.0535; TOE_F=.0265   # ball of the foot in foot space (y forward, z up, ankle at 0) and its height above the floor
def foot_lift(f,a):
    """Foot standing on its ball: f = flat direction, a = heel lift (radians). Returns foot rotation and toe rotation."""
    Z=np.array([0,0,1.]); x=np.cross(f,Z); c,s=np.cos(a),np.sin(a); Rf=np.c_[x,c*f-s*Z,c*Z+s*f]; return Rf,np.c_[x,f,Z] if a>=0 else Rf      # a < 0: the toes are up, only the heel lands
# where each hand sits on the sword: gripuse.py
