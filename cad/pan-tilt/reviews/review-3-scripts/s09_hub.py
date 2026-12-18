from common import *
H=L('PanHub'); S=L('PanServo'); P=L('PanHead'); C=L('BearingCap'); Bg=L('Bearing')
def zh(m,x,y,z0=40): return [round(z0+h,3) for h in hits(m,[x,y,z0],[0,0,1])]
print('servo at horn hole (5,5):',zh(S,5,5)); print('servo at (6.5,6.5):',zh(S,6.5,6.5)); print('servo at (0,8.5):',zh(S,0,8.5))
print('servo at (0,0):',zh(S,0,0)); print('servo at (0,2.5):',zh(S,0,2.5))
print('hub at (5,5):',zh(H,5,5)); print('hub at (6.6,6.6):',zh(H,6.6,6.6)); print('hub at (0,9.9):',zh(H,0,9.9)); print('hub at (0,10.4):',zh(H,0,10.4))
for r in [3,4,9.5,10,10.2,10.6,11,12,12.6,13.1,13.4,14,14.5,15.1,16]:
    print(f'r{r} along +Y: hub',zh(H,0,r),' head',zh(P,0,r,60),' cap',zh(C,0,r))
# radial profile of servo horn and hub recess at 30 deg
for r in np.arange(9.0,11.01,0.1):
    a=np.radians(20); print(f'r{r:.1f} servo',zh(S,r*np.cos(a),r*np.sin(a))[-3:],' hub',zh(H,r*np.cos(a),r*np.sin(a))[:2])
