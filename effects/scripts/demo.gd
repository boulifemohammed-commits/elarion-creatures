extends Node3D
## Demo: a button per region and a storm toggle.

const Effects := preload("res://scripts/effects.gd")
var fx: Node3D
var region := "verdania"
var storm := false
var camera: Camera3D
var ground_mat := StandardMaterial3D.new()
var grass: MultiMeshInstance3D
var water: MeshInstance3D
var lava: MeshInstance3D
var fall: MeshInstance3D
var angle := 0.0

const GROUND := {"verdania": "4f7f35", "frostheim": "dfe8f2", "solhara": "d9b273",
	"ignivar": "2a2326", "sylvaris": "274a35", "aetherion": "cfd9ee"}


func _ready() -> void:
	var env := Environment.new()
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-35, 40, 0)
	add_child(sun)
	camera = Camera3D.new()
	add_child(camera)

	ground_mat.roughness = 1.0
	_plane(Vector2(120, 120), ground_mat, Vector3.ZERO, 1)
	water = _plane(Vector2(14, 14), _shader("water"), Vector3(-9, 0.2, -6), 60)
	lava = _plane(Vector2(14, 14), _shader("lava"), Vector3(-9, 0.15, -6), 1)
	var q := QuadMesh.new()
	q.size = Vector2(4, 7)
	q.material = _shader("waterfall")
	fall = MeshInstance3D.new()
	fall.mesh = q
	fall.position = Vector3(-9, 3.6, -13)
	add_child(fall)
	grass = _grass(2500)

	fx = Effects.new()
	add_child(fx)
	fx.setup(env, sun)
	_ui()
	_apply()


func _process(delta: float) -> void:
	angle += delta * 0.08
	camera.position = Vector3(sin(angle) * 17.0, 4.5, cos(angle) * 17.0)
	camera.look_at(Vector3(0, 2.0, 0))


func _shader(name: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/%s.gdshader" % name)
	return m


func _plane(size: Vector2, mat: Material, at: Vector3, subdiv: int) -> MeshInstance3D:
	var p := PlaneMesh.new()
	p.size = size
	p.subdivide_width = subdiv
	p.subdivide_depth = subdiv
	p.material = mat
	var mi := MeshInstance3D.new()
	mi.mesh = p
	mi.position = at
	add_child(mi)
	return mi


func _grass(count: int) -> MultiMeshInstance3D:
	var q := QuadMesh.new()
	q.size = Vector2(0.14, 0.6)
	q.center_offset = Vector3(0, 0.3, 0)
	q.material = _shader("grass_wind")
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = q
	mm.instance_count = count
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	for i in count:
		var b := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * rng.randf_range(0.6, 1.4))
		mm.set_instance_transform(i, Transform3D(b, Vector3(rng.randf_range(-1, 16), 0, rng.randf_range(-14, 14))))
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	add_child(mi)
	return mi


func _apply() -> void:
	ground_mat.albedo_color = Color(GROUND[region])
	grass.visible = region == "verdania" or region == "sylvaris"
	lava.visible = region == "ignivar"
	water.visible = region != "ignivar" and region != "solhara"
	fall.visible = region in ["verdania", "sylvaris", "aetherion"]
	fx.set_region(region, storm)


func _ui() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	var box := HFlowContainer.new()
	box.set_anchors_preset(Control.PRESET_TOP_WIDE)
	layer.add_child(box)
	for r in GROUND:
		_button(box, r.capitalize(), func():
			region = r
			_apply())
	_button(box, "Storm", func():
		storm = not storm
		_apply())


func _button(parent: Node, text: String, action: Callable) -> void:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(150, 72)
	b.pressed.connect(action)
	parent.add_child(b)
