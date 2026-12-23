G=/workspace/shared-tools/godot_headless/godot_headless.py
P=/workspace/bully2-compare/snap
python3 $G run --project $P --scene res://scenes/main.tscn --xvfb --lavapipe --rendering-driver vulkan --resolution 1280x720 --timeout 1500 --log /workspace/bully2-compare/campus.log -- --shots_campus --shots_base=300 --quality=medium
python3 $G run --project $P --scene res://scenes/main.tscn --xvfb --lavapipe --rendering-driver vulkan --resolution 1280x720 --timeout 1500 --log /workspace/bully2-compare/v10.log -- --shots_v10 --shots_base=400 --quality=medium
echo CHAIN_DONE
