"""RX9070_Measure_实测.pdf. Dimensions in mm as written, before conversion to FF04 axes."""
W, B, A = -4., 51., 43.5
READINGS = dict(
    W_to_E=[43,85], B_to_E=35.6, B_to_I=17, W_to_I=[43,64,85,107], B_to_video=8.9,
    B_to_T=10.5, W_to_T1=51.7, T1_to_T3=57,
    A_to_P1=185.7, A_to_P2=205.7, A_to_L=312, H=10.6, D=0, A_to_F=46,
    beyond_W=8, beyond_B=14.5)
def coordinates(r):
    xy=dict(OutsideA=W+r['W_to_E'][0],OutsideB=W+r['W_to_E'][1],
            OutsideY=B-r['B_to_E'],InnerY=B-r['B_to_I'],PortY=B-r['B_to_video'],
            TailX=W+r['W_to_T1'],TailPitch=r['T1_to_T3']/2,TopRowY=B-r['B_to_T'],
            CardLength=r['A_to_L'],PcieStart=r['A_to_F'],FirstSocket=r['A_to_P1'],
            SecondSocket=r['A_to_P2'],SocketX=W+r['D'],SocketY=B-r['H'],SeatZ=A,
            Outboard=r['beyond_W'],RearOverhang=r['beyond_B'])
    xy.update({'InnerX'+str(i):v+W for i,v in enumerate(r['W_to_I'],1)})
    return {k:round(v,4) for k,v in xy.items()}
RX=coordinates(READINGS)
# Identical ASUS views place the additional socket one pitch closer to the I/O end.
# This is an estimate, not a measurement of the XT.
XT_NEAR=round(2*RX['FirstSocket']-RX['SecondSocket'],3)
# User measurement, PRIME RX 9070 OC, 2026-12-17: one 180-degree adapter
# measures 30.4 x 18 mm (assumed across card thickness x along card length).
# Keep the wider CAD envelope so the shell and T1 both retain a 42.5 mm window.
PLUG_WIDTH=18.5
# Design clearance for the two 180-degree adapters, independent of the XT estimate.
SHELL_MARGIN=2.
WINDOW_LOW=round(A+RX['FirstSocket']-PLUG_WIDTH/2-SHELL_MARGIN,4)
WINDOW_HIGH=round(A+RX['SecondSocket']+PLUG_WIDTH/2+SHELL_MARGIN,4)
COMMON='FF04_PRIME_2x3x_Adaptive'
