"""Guards as fencers of today show them. Every pose is labelled as a modern interpretation."""
from sets_common import P,C,R,HANDS
G={
'Nebenhut2':dict(img='sets/modern/refs/nebenhut_photo.jpg',k=1,s=332,opp=1,yaw=(0,0),lead='L',
  text='Modern interpretation, from a photo: left foot forward, upright, right arm hanging, left hand at the belly, point on the ground behind.',
  px=P('head 585 135; shR 507 222; shL 660 215; elR 498 325; elL 685 310; wrR 495 405; wrL 605 345; cross 466 458; tip 228 708; pel 570 405; knR 490 515; anR 470 630; toR 405 665; knL 660 530; anL 655 665; toL 700 718'),
  hy=-.15,tipy=-.25,tw=6,edge=(.72,0,-.69),ew=8,ground=True,stance=.12,show='--',square=12,elback='R',hipz=.80,foot={'R':-55,'L':35},**HANDS),
}
R(G,'Nebenhut2',offthigh=.130)
