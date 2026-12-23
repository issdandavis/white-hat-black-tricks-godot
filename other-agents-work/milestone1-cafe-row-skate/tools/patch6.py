
p="/workspace/milestone1-cafe-row-skate/scripts/cafe_row_showcase.gd"
s=open(p).read()
rep=[
('_inst("arch", "SkateparkExitArch", Vector3(12.5, 0.0, 6.0), 0.0)','_inst("arch", "SkateparkExitArch", Vector3(12.5, 0.0, 6.0), 180.0)  # front/lantern face (+Z local) toward the street (-Z)'),
('_inst("signpost", "HarborWayfindingSignpost", Vector3(6.2, 0.18, 7.05), 0.0)','_inst("signpost", "HarborWayfindingSignpost", Vector3(6.2, 0.18, 7.05), 180.0)  # plaque fronts toward the street'),
('_inst("ledge", "WaxedPlanterLedge", Vector3(0.6, 0.18, 6.55), 0.0)','_inst("ledge", "WaxedPlanterLedge", Vector3(0.6, 0.18, 6.55), 0.0)\n\t_inst("ledge", "WaxedPlanterLedge_South", Vector3(-0.2, 0.0, -10.0), 0.0)'),
('"stair_ledge": [Vector3(-3.0, 2.6, -3.6), Vector3(-1.8, 0.6, -8.4), 55.0],','"stair_ledge": [Vector3(-2.2, 2.5, -4.6), Vector3(-2.3, 0.6, -9.6), 58.0],'),
('"signs": [Vector3(8.6, 2.3, 1.8), Vector3(9.4, 1.9, 6.5), 52.0],','"signs": [Vector3(9.3, 2.4, -0.6), Vector3(9.3, 1.8, 6.5), 58.0],'),
('"hero": [Vector3(-7.0, 1.7, -1.0), Vector3(6.0, 1.1, 5.8), 60.0],','"hero": [Vector3(-5.5, 1.6, -0.2), Vector3(6.5, 1.2, 5.8), 62.0],'),
('sun.light_energy = 0.55','sun.light_energy = 0.35'),
('env.tonemap_exposure = 1.05','env.tonemap_exposure = 0.85\n\t\tenv.background_energy_multiplier = 0.7'),
]
for a,b in rep:
    assert a in s, a
    s=s.replace(a,b)
open(p,"w").write(s); print("ok")
