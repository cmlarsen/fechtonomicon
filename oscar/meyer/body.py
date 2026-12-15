"""Shared dimensions (metres) and rest skeleton. Figure faces -Y, his left is +X, Z up."""
import numpy as np
HIP_Z=.915; HIP_X=.098; THIGH=.425; SHIN=.41; ANKLE_Z=.08
J=[.095,.185,.275]            # spine joints above the hip line
CLAV=np.array([.035,-.005,.50]) # sternal end, above hip line
SHO=np.array([.185,.0,.515])  # shoulder centre above hip line
NECK=.565; HEADJ=.635; HEADC=.742
UARM=.285; FARM=.25
GRIP_C=np.array([0,.086,-.031]) # handle axis in hand space (y distal, z dorsal, wrist at 0)
# feder: origin at the cross, +Z to the point, +X long edge, Y flat normal
BLADE=.96; GRIP_L=.265; POMMEL=.325; HANDLE_R=.0145
R_HAND=-.071; L_HAND=-.234
BLADE_R=.0100; BLADE_DZ=.0045   # half-sword: the palm closes on the blade as if on a thin rod
def grip_c(tau,dz=0):
    """Handle centre in hand space. The more the hand tilts along the handle (tau), the further the handle slides to the heel of the palm."""
    return GRIP_C-np.array([0,.0150*np.tan(tau),.0065*np.tan(tau)-dz])
