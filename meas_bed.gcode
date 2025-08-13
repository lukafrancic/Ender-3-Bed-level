; Handwritten gcode file for bed offset measurement on 4 different corners

M420 S0 ; disable current bed mesh
G28 ; home

;pt1
G01 X50 Y50 Z12 ; move to
G30 ; probe bed

;pt2
G01 X200 Y50 Z12
G30

;pt3
G01 X200 Y200 Z12
G30

;pt4
G01 X50 Y200 Z12
G30
