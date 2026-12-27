"""show: side of the (right, left) hand the plate shows, B = back of the hand, F = fingers; default FB.
Landmarks measured in pixels on the reference plates + Meyer's (1570) written constraints.
s = px per metre. yaw: 0 chest to viewer, +90 facing right, -90 facing left. opp: side of the opponent.
edge: wanted long-edge direction (world). hy: initial depth of the hilt (- = towards viewer)."""
G={
'Ochs':dict(img=8,k=1.9366,s=670,opp=1,yaw=(25,10),lead='L',
  text='Left foot forward, hilt beside the head on the right, point at the opponent\'s face.',
  px=dict(head=(418,245),shR=(335,300),shL=(515,305),elR=(285,258),elL=(492,240),wrR=(425,200),wrL=(378,197),
   cross=(525,205),tip=(1085,315),pel=(480,540),knL=(735,590),anL=(725,865),toL=(815,855),knR=(205,740),anR=(112,955),toR=(80,1030)),
  hy=-.22,tipy=-.1,edge=None,cross=(.15,0,1),near='L'),
'Pflug':dict(img=7,k=1,s=250,opp=-1,yaw=(-50,-50),lead='R',
  text='Right foot forward, hilt beside the forward knee, point turned up into the opponent\'s face.',
  px=dict(head=(322,65),shR=(280,95),shL=(360,112),elR=(283,132),elL=(378,155),wrR=(246,170),wrL=(318,188),
   cross=(212,173),tip=(15,115),pel=(390,185),knR=(240,212),anR=(290,303),toR=(250,320),knL=(470,215),anL=(535,308),toL=(562,337)),
  hy=-.25,tipy=-.25,edge=(0,0,-1)),
'Tag':dict(img=4,k=1,s=385,opp=1,yaw=(25,15),lead='L',
  text='Left foot forward, sword held high over the head, blade falling away behind.',
  px=dict(head=(330,275),shR=(283,312),shL=(368,306),elR=(260,272),elL=(402,288),wrR=(300,218),wrL=(378,238),
   cross=(280,167),tip=(0,28),pel=(325,462),knL=(440,520),anL=(445,665),toL=(512,690),knR=(192,562),anR=(88,662),toR=(45,702)),
  hy=-.05,tipy=.2,edge=None,show='-F',cross=(.42,0,.9)),
'Alber':dict(img=5,k=1,s=285,opp=-1,yaw=(-100,-100),lead='L',
  text='Left foot forward, point stretched out on the ground before the front foot, short edge up.',
  px=dict(head=(330,45),shL=(342,92),shR=(300,88),elL=(322,135),elR=(268,108),wrL=(268,138),wrR=(232,150),
   cross=(212,183),tip=(8,322),pel=(400,185),knL=(312,225),anL=(320,342),toL=(268,365),knR=(475,238),anR=(553,322),toR=(530,335)),
  hy=-.05,tipy=0,edge=(.6,0,-.8),ew=10,ground=True,inline=True),
'Zornhut':dict(img=6,k=1.9366,s=690,opp=1,yaw=(15,0),lead='L',
  text='Left foot forward, sword on the right shoulder, blade hanging down behind the back.',
  px=dict(head=(345,82),shR=(305,215),shL=(440,192),elL=(325,155),wrL=(205,100),
   cross=(290,118),tip=(880,328),pommel=(128,70),pel=(420,530),knR=(140,640),anR=(310,885),toR=(170,945),knL=(785,660),anL=(962,880),toL=(1055,950)),
  hy=.02,tipy=.40,edge=None,behind=True),
'Langort':dict(img=3,k=1,s=240,opp=-1,yaw=(-35,-45),lead='R',
  text='Arms stretched long before the face, point to the opponent\'s face. (Plate: right foot leads; text says left.)',
  px=dict(head=(402,60),shL=(420,118),shR=(385,108),elL=(372,140),elR=(328,112),wrL=(322,118),wrR=(275,104),
   cross=(232,95),tip=(5,40),pel=(432,215),knR=(312,238),anR=(315,350),toR=(268,355),knL=(475,282),anL=(540,362),toL=(562,395)),
  hy=-.1,tipy=-.05,edge=(0,0,-1)),
'Wechsel':dict(img=2,k=1,s=410,opp=-1,yaw=(-25,-15),lead='R',
  text='Right foot forward, point on the ground beside you, short edge toward the opponent.',
  px=dict(head=(150,70),shR=(128,150),shL=(222,108),elR=(143,217),elL=(320,145),wrR=(192,268),wrL=(246,185),
   cross=(238,297),tip=(323,645),pel=(235,315),knR=(92,385),anR=(160,528),toR=(88,552),knL=(372,390),anL=(490,520),toL=(548,562)),
  hy=-.3,tipy=-.6,edge=(1,0,.15),ew=12,tauL=40,back=.75,armL=2.2,ground=True),
'Nebenhut':dict(img=1,k=1,s=143,opp=1,yaw=(15,-10),lead='L',
  text='Left foot forward, sword at the right side, point on the ground behind, pommel up.',
  px=dict(head=(160,25),shR=(145,58),shL=(198,60),elR=(134,84),elL=(190,88),wrR=(133,112),wrL=(167,107),
   cross=(122,125),tip=(5,182),pel=(200,110),knR=(156,132),anR=(162,188),toR=(145,197),knL=(240,145),anL=(272,197),toL=(268,208)),
  hy=-.2,tipy=-.1,edge=(.45,0,-.9),ew=8,ground=True),
}
# ---- user's review, 15 December 2026
from sets_common import R,HANDS
R(G,'Ochs',foot={'R':5})
R(G,'Langort',foot={'R':-106})
R(G,'Pflug',edge=(0,-.7,-.7),ew=14,stance=.10,**HANDS)                     # cross 45 degrees to the ground, in line with the forearm
R(G,'Alber',yaw=(-85,-85),hy=0,tipy=0,cline=14,stance=.18,inline=None,show='--',**HANDS)  # sword on the centre line, feet a shoulder apart
R(G,'Wechsel',tauL=47,back=.35,stance=.08,show='-B',**dict(HANDS,wst=dict(R=1.5)))      # the left hand comes over the pommel from above
R(G,'Nebenhut',stance=.12,show='--',**HANDS)
R(G,'Nebenhut',s=118,yaw=(0,0),square=12,elback='R',foot={'R':-65,'L':8},straight='L',hy=-.12,tipy=0,armL=.6)
R(G,'Zornhut',px='elL 390 182;elR 160 255;wrR 225 118',near='L',aw=2,armL=3,hy=.06,tipy=.48,tw=14,hw=3)
R(G,'Ochs',hw=3,aw=2,armL=3,elhi=('L',-.13))
R(G,'Alber',near='L',tauL=18,wst=dict(R=1.5))
R(G,'Wechsel',aw=4,hw=3,hy=-.30,hyw=9,tipy=-.8,front=.32)
R(G,'Ochs',side=16)
R(G,'Wechsel',side=14)
R(G,'Alber',side=2,hipz=0.658)
PLACE=dict(Ochs=dict(cross=(.33,-.26,1.34),way=(.96,.16,-.20),edge=(.20,-.25,.95)))
R(G,'Ochs',upright=True,yaw=(38,45),crook=dict(R=55),level=.05,hy=-.25,hyw=20,tipy=-.09,tw=8,edge=(.20,-.25,.95),ew=6,cross=None,bare=.02,side=8,near=None,armL=None,aw=None,hw=None,elhi=None)
R(G,'Zornhut',upright=True,gaze=.8,handsoff=(.205,.165),guardoff=.01)
