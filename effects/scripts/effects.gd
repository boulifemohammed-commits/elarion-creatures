extends Node3D
## Natural effects for the six ELARION regions.
## Use:  var fx = preload("res://scripts/effects.gd").new(); add_child(fx)
##       fx.setup(environment, sun); fx.follow = camera; fx.set_region("frostheim")

var follow: Node3D
var environment: Environment
var sun: DirectionalLight3D
var _layers: Array[Node] = []
var _sky: ShaderMaterial
var _storm := false
var _next_flash := 5.0
var _flash := 0.0
var _sun_energy := 1.0

# sky top, horizon, fog colour, fog density, sun energy, cloud cover, aurora
const REGIONS := {
	"verdania":  ["3f7fd6", "bfe0f5", "b9d6e8", 0.004, 1.1, 0.45, 0.0],
	"frostheim": ["14244a", "7d9cc0", "a9bdd4", 0.012, 0.7, 0.35, 1.0],
	"solhara":   ["7aa7d8", "f0cf94", "e3bd80", 0.022, 1.3, 0.1, 0.0],
	"ignivar":   ["1c1016", "7a2e1c", "4a211b", 0.018, 0.6, 0.75, 0.0],
	"sylvaris":  ["101c33", "33605a", "2f5650", 0.014, 0.45, 0.3, 0.0],
	"aetherion": ["4a86e0", "eef4ff", "e6eefc", 0.006, 1.2, 0.65, 0.0],
}


func setup(env: Environment, light: DirectionalLight3D) -> void:
	environment = env
	sun = light
	_sky = ShaderMaterial.new()
	_sky.shader = preload("res://shaders/sky.gdshader")
	var sky := Sky.new()
	sky.sky_material = _sky
	sky.process_mode = Sky.PROCESS_MODE_INCREMENTAL
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	env.glow_enabled = true


func set_region(region: String, storm: bool = false) -> void:
	if not REGIONS.has(region):
		push_warning("unknown region: " + region)
		return
	for n in _layers:
		n.queue_free()
	_layers.clear()
	_storm = storm
	var p: Array = REGIONS[region]
	_sun_energy = p[4] * (0.5 if storm else 1.0)
	sun.light_energy = _sun_energy
	_sky.set_shader_parameter("top_color", Color(p[0]))
	_sky.set_shader_parameter("horizon_color", Color(p[1]))
	_sky.set_shader_parameter("cloud_cover", 0.9 if storm else p[5])
	_sky.set_shader_parameter("aurora", p[6])
	environment.ambient_light_color = Color(p[1])
	environment.ambient_light_energy = 0.6
	environment.fog_enabled = true
	environment.fog_light_color = Color(p[2])
	environment.fog_density = p[3] * (2.0 if storm else 1.0)
	environment.fog_sky_affect = 0.2
	var k := 2 if storm else 1
	match region:
		"verdania":
			if storm:
				_rain(1400)
			else:
				_motes("dot", 120, Color("fff3a0"), 0.06, Vector3(0.6, 0.05, 0.2), true)
				_motes("leaf", 40, Color("f2a9c4"), 0.14, Vector3(1.2, -0.4, 0.3), false)
		"frostheim":
			_fall("snow", 700 * k, Color(1, 1, 1, 0.9), 0.09, 1.4, Vector3(0.8 * k * k, 0, 0.2), 9.0)
		"solhara":
			_wind("puff", 90 * k, Color(0.87, 0.69, 0.43, 0.28), 2.6, 7.0 * k)
			_wind("dot", 500 * k, Color(0.93, 0.8, 0.55, 0.8), 0.05, 11.0 * k)
		"ignivar":
			_rise("dot", 260 * k, Color(1.0, 0.45, 0.08), 0.08)
			_fall("leaf", 300 * k, Color(0.3, 0.27, 0.27, 0.8), 0.07, 0.6, Vector3(0.5, 0, 0.1), 10.0)
		"sylvaris":
			_motes("dot", 160, Color("9dffb0"), 0.1, Vector3(0.1, 0.02, 0.1), true)
			_motes("dot", 60, Color("c49bff"), 0.14, Vector3(0.05, 0.1, 0.0), true)
			_fall("leaf", 60 * k, Color("6fc27a"), 0.16, 0.7, Vector3(0.6 * k, 0, 0.3), 8.0)
			if storm:
				_rain(900)
		"aetherion":
			_motes("dot", 120, Color("ffe7a8"), 0.09, Vector3(0.1, 0.35, 0.0), true)
			_wind("puff", 24 * k, Color(1, 1, 1, 0.3), 6.0, 1.2 * k)


func _process(delta: float) -> void:
	if follow:
		global_position = Vector3(follow.global_position.x, 0.0, follow.global_position.z)
	if not sun:
		return
	if _storm:
		_next_flash -= delta
		if _next_flash <= 0.0:
			_next_flash = randf_range(4.0, 11.0)
			_flash = 1.0
	_flash = max(0.0, _flash - delta * 4.0)
	# two quick pulses per strike
	var pulse: float = _flash * absf(sin(_flash * 9.0))
	sun.light_energy = _sun_energy + pulse * 4.0


func _particles(tex: String, amount: int, life: float, mat: ParticleProcessMaterial, size: Vector2,
		additive: bool = false, billboard: int = BaseMaterial3D.BILLBOARD_PARTICLES) -> void:
	var m := StandardMaterial3D.new()
	m.albedo_texture = load("res://textures/%s.png" % tex)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.billboard_mode = billboard
	m.billboard_keep_scale = true
	m.vertex_color_use_as_albedo = true
	if additive:
		m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	var quad := QuadMesh.new()
	quad.size = size
	quad.material = m
	var g := GPUParticles3D.new()
	g.amount = amount
	g.lifetime = life
	g.preprocess = life
	g.local_coords = false
	g.process_material = mat
	g.draw_pass_1 = quad
	g.visibility_aabb = AABB(Vector3(-60, -20, -60), Vector3(120, 60, 120))
	add_child(g)
	_layers.append(g)


func _box(y: float, ext: Vector3, color: Color) -> ParticleProcessMaterial:
	var m := ParticleProcessMaterial.new()
	m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	m.emission_box_extents = ext
	m.emission_shape_offset = Vector3(0, y, 0)
	m.color = color
	# fade in and out so particles never pop
	var grad := Gradient.new()
	grad.offsets = PackedFloat32Array([0.0, 0.15, 0.8, 1.0])
	grad.colors = PackedColorArray([Color(1, 1, 1, 0), Color.WHITE, Color.WHITE, Color(1, 1, 1, 0)])
	var ramp := GradientTexture1D.new()
	ramp.gradient = grad
	m.color_ramp = ramp
	m.gravity = Vector3.ZERO
	m.scale_min = 0.6
	m.scale_max = 1.4
	return m


func _rain(amount: int) -> void:
	var m := _box(14.0, Vector3(20, 1, 20), Color(0.75, 0.83, 0.95, 0.6))
	m.direction = Vector3(0.08, -1, 0)
	m.spread = 2.0
	m.initial_velocity_min = 16.0
	m.initial_velocity_max = 20.0
	_particles("rain", amount, 0.85, m, Vector2(0.05, 0.9), false, BaseMaterial3D.BILLBOARD_FIXED_Y)


func _fall(tex: String, amount: int, color: Color, size: float, speed: float, wind: Vector3, height: float) -> void:
	var m := _box(height, Vector3(22, 1, 22), color)
	m.direction = Vector3.DOWN
	m.spread = 15.0
	m.initial_velocity_min = speed * 0.7
	m.initial_velocity_max = speed * 1.3
	m.gravity = wind * 0.15
	m.angle_min = -180.0
	m.angle_max = 180.0
	m.angular_velocity_min = -60.0
	m.angular_velocity_max = 60.0
	m.turbulence_enabled = true
	m.turbulence_noise_strength = 0.4
	_particles(tex, amount, height / speed, m, Vector2(size, size))


func _rise(tex: String, amount: int, color: Color, size: float) -> void:
	var m := _box(0.3, Vector3(20, 0.2, 20), color)
	m.direction = Vector3.UP
	m.spread = 25.0
	m.initial_velocity_min = 0.6
	m.initial_velocity_max = 2.0
	m.turbulence_enabled = true
	m.turbulence_noise_strength = 1.0
	_particles(tex, amount, 5.0, m, Vector2(size, size), true)


func _wind(tex: String, amount: int, color: Color, size: float, speed: float) -> void:
	var m := _box(2.5, Vector3(26, 2.5, 26), color)
	m.direction = Vector3.RIGHT
	m.spread = 6.0
	m.initial_velocity_min = speed * 0.7
	m.initial_velocity_max = speed * 1.3
	_particles(tex, amount, 5.0, m, Vector2(size, size))


func _motes(tex: String, amount: int, color: Color, size: float, drift: Vector3, glow: bool) -> void:
	var m := _box(2.0, Vector3(18, 2, 18), color)
	m.direction = drift.normalized()
	m.spread = 60.0
	m.initial_velocity_min = drift.length() * 0.5
	m.initial_velocity_max = drift.length() * 1.5
	m.turbulence_enabled = true
	m.turbulence_noise_strength = 0.6
	_particles(tex, amount, 7.0, m, Vector2(size, size), glow)
