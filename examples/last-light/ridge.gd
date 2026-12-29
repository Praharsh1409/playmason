extends Node3D

const FIR = preload("res://fir.glb")
const HUT = preload("res://hut.glb")
const ICY = Color("c8e3fc")
const ROCK = Color("425673")
const FLAG = Color("ff4717")
var rng := RandomNumberGenerator.new()
var cells := {}
var worst_load_ms := 0.0
var snow: CPUParticles3D

static func trail(distance: float) -> float:
	return 6.0 * sin(distance * PI / 32.0)

static func height(x: float, distance: float) -> float:
	var bank := maxf(0, absf(x - trail(distance)) - 3)
	return 0.095 * distance + 0.4 * sin(distance * 0.22) + 0.026 * bank * bank

static func point(x: float, distance: float) -> Vector3:
	return Vector3(x, height(x, distance), -distance)

func place(parent: Node, item: Node3D, pos: Vector3) -> Node3D:
	parent.add_child(item)
	item.position = pos
	return item

func solid(parent: Node, mesh: PrimitiveMesh, pos: Vector3, color: Color) -> MeshInstance3D:
	var obj := MeshInstance3D.new()
	obj.mesh = mesh
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	obj.material_override = mat
	place(parent, obj, pos)
	return obj

func box(parent: Node, size: Vector3, pos: Vector3, color: Color) -> MeshInstance3D:
	var mesh := BoxMesh.new()
	mesh.size = size
	return solid(parent, mesh, pos, color)

func _ready() -> void:
	rng.seed = 14
	var world := WorldEnvironment.new()
	var env := Environment.new()
	world.environment = env
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	var sky := ProceduralSkyMaterial.new()
	sky.sky_top_color = Color("4b7fae")
	sky.sky_horizon_color = Color("ffdfbb")
	sky.ground_horizon_color = sky.sky_horizon_color
	sky.sky_curve = 0.24
	env.sky.sky_material = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("b1c7ef")
	env.ambient_light_energy = 0.73
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = .64
	env.fog_enabled = true
	env.fog_light_color = Color("bad3ed")
	env.fog_density = 0.006
	add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-32, -57, 0)
	sun.light_color = Color("ffe4c6")
	sun.light_energy = .69
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 48
	add_child(sun)
	for i in range(46):
		var angle := TAU * i / 46
		var base := Vector3(cos(angle) * 87, -1, sin(angle) * 119 - 32)
		var peak := CylinderMesh.new()
		peak.top_radius = 0
		peak.bottom_radius = rng.randf_range(22, 53)
		peak.height = rng.randf_range(40, 87)
		peak.radial_segments = 6
		var mountain := solid(self, peak, base, Color("536788"))
		mountain.rotation.z = rng.randf_range(-.38, .38)
		var cap := CylinderMesh.new()
		cap.bottom_radius = peak.bottom_radius * .39
		cap.top_radius = 0
		cap.height = peak.height * .38
		cap.radial_segments = 6
		solid(mountain, cap, Vector3.UP * peak.height * .316, ICY)
	place(self, HUT.instantiate(), point(1, -8))
	var relay := point(2.1, 32)
	box(self, Vector3(.8, 1.6, .58), relay + Vector3.UP * .8, FLAG)
	box(self, Vector3(.56, .42, .64), relay + Vector3.UP * 1.2, ROCK)
	box(self, Vector3(.075, 2, .075), relay + Vector3.UP * 2.5, ROCK)
	box(self, Vector3(.23, .26, .23), relay + Vector3.UP * 3.5, FLAG)
	for distance in range(4, 69, 8):
		var pos := point(trail(distance) + 3.85, distance)
		box(self, Vector3(.085, 2.55, .085), pos + Vector3.UP * 1.2, Color("322a38"))
		box(self, Vector3(.89, .5, .06), pos + Vector3(.43, 2.2, 0), FLAG)
		box(self, Vector3(.89, .1, .065), pos + Vector3(.43, 2.16, 0), Color.WHITE)
	snow = CPUParticles3D.new()
	snow.amount = 1100
	snow.lifetime = 4
	snow.preprocess = 4
	snow.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	snow.emission_box_extents = Vector3(14, 6, 16)
	snow.gravity = Vector3(-.45, -1.4, .1)
	snow.mesh = BoxMesh.new()
	snow.mesh.size = Vector3(.037, .037, .037)
	add_child(snow)
	update_cells(0)

func update_cells(distance: float) -> void:
	for id in [0, 1]:
		var near := distance <= 56 if id == 0 else distance >= 8
		if near and not cells.has(id):
			var start := Time.get_ticks_usec()
			cells[id] = make_cell(id)
			worst_load_ms = maxf(worst_load_ms, (Time.get_ticks_usec() - start) / 1000.0)
		elif not near and cells.has(id):
			cells[id].queue_free()
			cells.erase(id)

func make_cell(id: int) -> Node3D:
	var cell := Node3D.new()
	add_child(cell)
	var start := -24 if id == 0 else 32
	var end := 32 if id == 0 else 88
	rng.seed = 35 + id
	var terrain := SurfaceTool.new()
	terrain.begin(Mesh.PRIMITIVE_TRIANGLES)
	for d in range(start, end):
		for x in range(-28, 28):
			for offset in [Vector2i.ZERO, Vector2i.ONE, Vector2i.RIGHT, Vector2i.ZERO, Vector2i.DOWN, Vector2i.ONE]:
				var px: int = x + offset.x
				var pd: int = d + offset.y
				var width := absf(px - trail(pd))
				var tint := Color("acc6e4") if width < 1.7 else ICY
				terrain.set_color(tint)
				terrain.add_vertex(point(px, pd))
	terrain.index()
	terrain.generate_normals()
	var ground := MeshInstance3D.new()
	ground.mesh = terrain.commit()
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	ground.material_override = mat
	cell.add_child(ground)
	for i in range(110):
		var d := rng.randf_range(start, end)
		var x := trail(d) + rng.randf_range(6.1, 16.0) * signf(rng.randf_range(-1, 1))
		if d < -3 and absf(x - 1) < 5:
			continue
		var base := point(x, d)
		if i % 4 == 0:
			var boulder := SphereMesh.new()
			boulder.radial_segments = 6
			boulder.rings = 3
			var stone := solid(cell, boulder, base, ROCK)
			stone.scale = Vector3(3, rng.randf_range(1, 3), 3)
		else:
			var pine := place(cell, FIR.instantiate(), base - Vector3.UP * .4)
			pine.rotation.y = rng.randf_range(0, TAU)
			pine.scale *= rng.randf_range(.6, 1.5)
	return cell
