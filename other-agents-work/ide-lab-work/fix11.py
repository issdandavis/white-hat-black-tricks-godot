p='test_runner.gd'; s=open(p).read()
i=s.index('# ---------------------------------------------------------------- lab mode')
head, tail = s[:i], s[i:]
tail = tail.replace('ide.make_desk_station(self,', 'ide.make_desk_station(world,').replace('ide.make_vr_rig(self)', 'ide.make_vr_rig(world)')
tail = tail.replace('func t_labs() -> void:\n', 'func t_labs() -> void:\n\tvar world := Node3D.new()\n\tadd_child(world)\n',1)
tail = tail.replace('func t_presence() -> void:\n', 'func t_presence() -> void:\n\tvar world := Node3D.new()\n\tadd_child(world)\n',1)
tail = tail.replace('\tdesk.open(null if DisplayServer.get_name() == "headless" else null)\n', '\tdesk.open(null)\n')
open(p,'w').write(head+tail)
print('ok')
