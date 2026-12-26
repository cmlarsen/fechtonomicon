"""weapon.py : dimensions and physical parameters per weapon ('feder' default, 'messer' one-handed Langes Messer)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from body import BLADE, GRIP_L, POMMEL, HANDLE_R

WEAPONS = {
    'feder': dict(
        name='feder',
        onehand=False,
        blade=BLADE,
        grip=GRIP_L,
        pommel=POMMEL,
        mass=1.45,
        com=0.07,
        inertia=0.135,
        hilt_mass=0.42,
        cross_half=0.113,
        nagel=0.0,
        joints=[.14, .26, .38, .50, .62, .74, .86],
        rows=[(-.0, .0115, .0030), (.010, .0125, .0030), (.015, .0255, .0030), (.021, .0285, .0030),
              (.055, .0270, .0029), (.085, .0215, .0028), (.112, .0150, .0027), (.14, .0135, .0027),
              (.50, .0122, .0021), (.86, .0110, .0014), (.925, .0125, .0013), (.945, .0130, .0012),
              (BLADE, .0060, .0010)],
        cuts=[.012, .055, .085, .112, .14, .20, .26, .32, .38, .44, .50, .56, .62, .68, .74, .80, .86, .925, BLADE],
    ),
    'messer': dict(
        name='messer',
        onehand=True,
        blade=0.75,
        grip=0.145,
        pommel=0.175,
        mass=0.95,
        com=0.10,
        inertia=0.055,
        hilt_mass=0.30,
        cross_half=0.082,
        nagel=0.052,
        joints=[.12, .22, .33, .44, .55, .65],
        rows=[(0.0, .0180, .0025), (.05, .0190, .0025), (.20, .0185, .0023), (.42, .0175, .0020),
              (.60, .0165, .0017), (.70, .0140, .0014), (.75, .0050, .0011)],
        cuts=[.01, .07, .12, .17, .22, .27, .33, .38, .44, .49, .55, .60, .65, .70, .75],
    ),
}


def get(obj=None):
    """Accepts a weapon name string, a spec/motion dict (checks 'weapon' or men[0][0]['hL']=='free'), or None."""
    if obj is None:
        return WEAPONS['feder']
    if isinstance(obj, str):
        return WEAPONS.get(obj, WEAPONS['feder'])
    if isinstance(obj, dict):
        if 'weapon' in obj:
            return WEAPONS.get(obj['weapon'], WEAPONS['feder'])
        if 'men' in obj and obj['men'] and obj['men'][0] and obj['men'][0][0].get('hL') == 'free':
            return WEAPONS['messer']
    return WEAPONS['feder']
