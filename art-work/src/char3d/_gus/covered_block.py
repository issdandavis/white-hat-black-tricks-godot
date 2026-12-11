def covered(p):
    x, z = abs(p.x), p.z
    torso = (hip_z - 0.04 < z < neck_z - 0.035) and x < sleeve_x - 0.04
    legs = (pant_hem + 0.03 < z < pelvis_z + 0.04) and x < 0.22
    feet = z < ankle_z + 0.02 and x < 0.25
    return torso or legs or feet
