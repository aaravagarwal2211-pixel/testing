# Servo sizes used, and where they come from

All in mm. **None of these were measured on the user's own servos.**

| | MG995 (Tower Pro drawing) | MG996R (Tower Pro drawing) | In `SIZES` |
|---|---|---|---|
| Bottom of the case to the underside of the ears | 28.0 | 26.6 | `BIG_EARS=28.0` |
| Bottom to the top of the body | 38.0 | 36.6 | `BIG_TOP=38.0` |
| Bottom to the outer face of the horn | 47.2 | 47.6 | `BIG_HORN=47.2` |
| Body | 40 x 20 (shops say 40.7 to 40.9 x 19.7 to 20) | same | `BIG_L=40.8`, `BIG_W=20.2` |
| Over the ears | 54 | 54 | |
| Ear thickness | 2.5 | | `BIG_EAR_T=2.5` |
| Shaft to the near end of the body | assumed 10.4 | | `BIG_SHAFT=10.4` |
| Ear holes | 49.5 x 10 apart, assumed | | `SERVO_HOLES_L`, `SERVO_HOLES_W` |
| Round horn | assumed 20 across, 4 holes on a 14 circle | | `HORN_D`, `HORN_CIRCLE`; the servo arm has slots for 13 to 18 |

Electrical, from shop pages: stall torque 9.4 kgf.cm at 4.8 V and 11 at 6 V (one shop says 12); stall current 1.3 to 1.5 A
measured by one shop; 170 to 400 mA running; 10 mA idle; dead band 5 microseconds; working range 0 to 55 C; weight about 55 g.

Pages: https://components101.com/motors/mg995-servo-motor , https://protosupplies.com/product/servo-motor-mg995/ ,
and the Tower Pro MG996R sheet kept by Cornell (people.ece.cornell.edu, ECE 4760 projects, f2017, kmv48_rp625, MG996RTowerPro.pdf).
The shop (Robu.in) says its MG995 is not an original Tower Pro, so its sizes can differ.
