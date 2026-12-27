//! Narrow-phase collision against the rendered castle itself.
//! Static GLB triangles are baked to Bevy world space once and partitioned
//! off the main thread. Door leaves, casements and the mill keep local-space BVHs.
use bevy::{
    gltf::GltfMaterialName,
    math::Affine3A,
    prelude::*,
    tasks::{block_on, AsyncComputeTaskPool, Task},
    transform::TransformSystem,
};
use std::collections::HashMap;

pub struct SurfacePlugin;

impl Plugin for SurfacePlugin {
    fn build(&self, app: &mut App) {
        app.init_resource::<Surface>().add_systems(
            PostUpdate,
            index_scene.after(TransformSystem::TransformPropagate),
        );
    }
}

#[derive(Clone, Copy, Debug)]
pub struct Hit {
    pub point: Vec3,
    /// Always on the side from which the ray arrived.
    pub normal: Vec3,
    pub distance: f32,
    /// Stone/other = 0, timber = 1, soil/grass = 2.
    pub material: u8,
}

#[derive(Resource, Default)]
pub struct Surface {
    pub ready: bool,
    fixed: Vec<Tree>,
    moving: MovingGrid,
}

impl Surface {
    /// Touching a face, edge or vertex counts as overlap.
    pub fn overlaps_sphere(&self, center: Vec3, radius: f32) -> bool {
        !self.clear_segment(center, center, radius)
    }

    /// Test a complete sphere sweep, including both endpoints. Endpoints may
    /// also represent the lower and upper centres of a stationary body capsule.
    pub fn clear_segment(&self, start: Vec3, end: Vec3, radius: f32) -> bool {
        if !self.ready
            || !start.is_finite()
            || !end.is_finite()
            || !radius.is_finite()
            || radius < 0.
        {
            return false;
        }
        let margin = Vec3::splat(radius + 0.0001);
        let region = Bounds {
            lo: start.min(end) - margin,
            hi: start.max(end) + margin,
        };
        let capsule = CapsuleQuery {
            start,
            delta: end - start,
            radius2: radius * radius,
        };
        for tree in &self.fixed {
            if tree.touches(0, region, &capsule, None) {
                return false;
            }
        }
        for object in self.moving.candidates(region) {
            if object.bounds.overlaps(region)
                && object.tree.touches(
                    0,
                    region.transformed(object.inverse),
                    &capsule,
                    Some(object.pose),
                )
            {
                return false;
            }
        }
        true
    }

    /// Cast a finite ray in Bevy world coordinates. Distances are in metres,
    /// independent of the magnitude of the supplied direction.
    pub fn cast(&self, origin: Vec3, direction: Vec3, max: f32) -> Option<Hit> {
        if !self.ready || !origin.is_finite() || max <= 0. || max.is_nan() {
            return None;
        }
        let ray = Ray::new(origin, direction.try_normalize()?);
        let mut result = None;
        let mut limit = max;
        for tree in &self.fixed {
            tree.trace(0, &ray, &mut limit, &mut result);
        }
        let end = ray.origin + ray.dir * limit;
        let region = Bounds {
            lo: ray.origin.min(end),
            hi: ray.origin.max(end),
        };
        for object in self.moving.candidates(region) {
            if !object.bounds.intersects(&ray, limit) {
                continue;
            }
            let inv = object.inverse;
            // Preserve the parameter t by leaving the transformed ray unnormalised.
            let local = Ray::new(
                inv.transform_point3(ray.origin),
                inv.transform_vector3(ray.dir),
            );
            let mut hit = None;
            object.tree.trace(0, &local, &mut limit, &mut hit);
            if let Some(mut h) = hit {
                h.point = ray.origin + ray.dir * h.distance;
                h.normal = (inv.matrix3.transpose() * h.normal).normalize_or_zero();
                result = Some(h);
            }
        }
        result
    }
}

#[derive(Component)]
struct Articulated;

struct Moving {
    pose: Affine3A,
    inverse: Affine3A,
    bounds: Bounds,
    tree: Tree,
}

impl Moving {
    fn new(tree: Tree, pose: Affine3A) -> Self {
        Self {
            pose,
            inverse: pose.inverse(),
            bounds: tree.nodes[0].bounds.transformed(pose),
            tree,
        }
    }
}

// Index the current footprint, including the tips of long mill blades. Most
// camera and movement sweeps only visit one or two cells, even in dense wards.
#[derive(Default)]
struct MovingGrid {
    objects: HashMap<Entity, Moving>,
    cells: HashMap<IVec2, Vec<Entity>>,
}

fn cell_range(bounds: Bounds) -> (IVec2, IVec2) {
    let padding = Vec2::splat(0.0001);
    let lo = ((bounds.lo.xz() - padding) / 8.).floor().as_ivec2();
    let hi = ((bounds.hi.xz() + padding) / 8.).floor().as_ivec2();
    (lo, hi)
}

fn grid_cells((lo, hi): (IVec2, IVec2)) -> impl Iterator<Item = IVec2> {
    (lo.y..=hi.y).flat_map(move |y| (lo.x..=hi.x).map(move |x| IVec2::new(x, y)))
}

impl MovingGrid {
    fn add(&mut self, entity: Entity, mut tris: Vec<Triangle>, pose: Affine3A) {
        // Material primitives for a single hinge may arrive in separate batches.
        if let Some(previous) = self.objects.remove(&entity) {
            self.remove_cells(entity, previous.bounds);
            tris.extend(previous.tree.tris);
        }
        let object = Moving::new(Tree::build(tris), pose);
        self.add_cells(entity, object.bounds);
        self.objects.insert(entity, object);
    }

    fn set_pose(&mut self, entity: Entity, pose: Affine3A) {
        let Some(object) = self.objects.get_mut(&entity) else {
            return;
        };
        if object.pose == pose {
            return;
        }
        let previous = object.bounds;
        object.pose = pose;
        object.inverse = pose.inverse();
        let current = object.tree.nodes[0].bounds.transformed(pose);
        object.bounds = current;
        if cell_range(previous) != cell_range(current) {
            self.remove_cells(entity, previous);
            self.add_cells(entity, current);
        }
    }

    fn add_cells(&mut self, entity: Entity, bounds: Bounds) {
        for cell in grid_cells(cell_range(bounds)) {
            self.cells.entry(cell).or_default().push(entity);
        }
    }

    fn remove_cells(&mut self, entity: Entity, bounds: Bounds) {
        for cell in grid_cells(cell_range(bounds)) {
            let ids = self.cells.get_mut(&cell).unwrap();
            ids.retain(|&id| id != entity);
            if ids.is_empty() {
                self.cells.remove(&cell);
            }
        }
    }

    fn candidates(&self, region: Bounds) -> impl Iterator<Item = &Moving> {
        let (lo, hi) = cell_range(region);
        // Avoid walking a huge rectangle for long diagonal or infinite rays.
        let scan = !region.lo.is_finite()
            || !region.hi.is_finite()
            || (hi.as_i64vec2() - lo.as_i64vec2()).max_element() >= 8;
        let all = scan.then(|| self.objects.values()).into_iter().flatten();
        let nearby = (!scan)
            .then_some((lo, hi))
            .into_iter()
            .flat_map(grid_cells)
            .filter_map(|cell| self.cells.get(&cell))
            .flatten()
            .map(|id| &self.objects[id]);
        all.chain(nearby)
    }
}

// Chunks allow building to overlap the initial mesh upload and bound peak
// scratch space. A scene can arrive in several Bevy command batches.
fn index_scene(
    mut commands: Commands,
    primitives: Query<
        (&Mesh3d, &GltfMaterialName, &GlobalTransform, &Parent),
        Added<GltfMaterialName>,
    >,
    nodes: Query<(&Name, &GlobalTransform)>,
    changed: Query<(Entity, &GlobalTransform), (With<Articulated>, Changed<GlobalTransform>)>,
    meshes: Res<Assets<Mesh>>,
    mut surface: ResMut<Surface>,
    mut pending: Local<Vec<Task<Tree>>>,
) {
    let mut fixed = Vec::new();
    let mut moving = HashMap::<Entity, Vec<Triangle>>::new();
    let schedule =
        |triangles| AsyncComputeTaskPool::get().spawn(async move { Tree::build(triangles) });
    for (handle, label, transform, parent) in &primitives {
        let Ok((name, pose)) = nodes.get(parent.get()) else {
            continue;
        };
        if name.as_str() == "Lac des Aigles"
            || name.starts_with("Skiff_")
            || handle
                .0
                .path()
                .is_some_and(|path| path.path() != std::path::Path::new("auremont.glb"))
        {
            continue;
        }
        let material = match label.0.as_str() {
            // Alpha-tested foliage cards have no solid volume. Their trunks do.
            "water" | "#50723b" | "#df6175" | "#224831" | "#ca8524" | "#ba4920" | "#354930"
            | "#435838" | "#986332" => continue,
            "oak" | "timber" | "pine" | "floor" | "bark" | "wood" => 1,
            "grass" | "gravel" | "moss" | "hedge" | "leaf" => 2,
            _ => 0,
        };
        let Some(mesh) = meshes.get(handle.id()) else {
            continue;
        };
        let Ok(tris) = mesh.triangles() else { continue };
        let (target, space) = if name.starts_with("Door_")
            || name.starts_with("Window_W")
            || name.as_str() == "Mill rotor"
        {
            (
                moving.entry(parent.get()).or_default(),
                pose.affine().inverse() * transform.affine(),
            )
        } else {
            (&mut fixed, transform.affine())
        };
        target.reserve(mesh.count_vertices() / 2);
        for tri in tris {
            let [a, b, c] = tri.vertices.map(|p| space.transform_point3(p));
            if (b - a).cross(c - a).length_squared() > 1e-17 {
                target.push(Triangle { a, b, c, material });
            }
        }
        if fixed.len() >= 96_000 {
            pending.push(schedule(std::mem::take(&mut fixed)));
        }
    }
    if !fixed.is_empty() {
        pending.push(schedule(fixed));
    }
    for (entity, tris) in moving {
        if !tris.is_empty() {
            if let Ok((_, pose)) = nodes.get(entity) {
                surface.moving.add(entity, tris, pose.affine());
                commands.entity(entity).insert(Articulated);
            }
        }
    }
    for i in (0..pending.len()).rev() {
        if pending[i].is_finished() {
            surface.fixed.push(block_on(pending.swap_remove(i)));
        }
    }
    let done =
        pending.is_empty() && (!surface.fixed.is_empty() || !surface.moving.objects.is_empty());
    if done && !surface.ready {
        let count: usize = surface.fixed.iter().map(|tree| tree.tris.len()).sum();
        info!(
            "Indexed {count} static triangles and {} articulated objects",
            surface.moving.objects.len()
        );
    }
    surface.ready = done;
    for (entity, pose) in &changed {
        surface.moving.set_pose(entity, pose.affine());
    }
}

struct Ray {
    origin: Vec3,
    dir: Vec3,
    inv: Vec3,
}

impl Ray {
    fn new(origin: Vec3, dir: Vec3) -> Self {
        // Finite reciprocals avoid zero times infinity on a slab boundary.
        let inv = dir.recip().clamp(Vec3::splat(-1e30), Vec3::splat(1e30));
        Self { origin, dir, inv }
    }
}

#[derive(Clone, Copy)]
struct Bounds {
    lo: Vec3,
    hi: Vec3,
}

impl Bounds {
    fn transformed(self, pose: Affine3A) -> Self {
        let center = pose.transform_point3((self.lo + self.hi) * 0.5);
        let r = (self.hi - self.lo) * 0.5;
        let m = pose.matrix3;
        let size = Vec3::from(m.x_axis.abs() * r.x + m.y_axis.abs() * r.y + m.z_axis.abs() * r.z);
        Self {
            lo: center - size,
            hi: center + size,
        }
    }

    #[inline]
    fn overlaps(self, other: Self) -> bool {
        self.lo.cmple(other.hi).all() && other.lo.cmple(self.hi).all()
    }

    #[inline]
    fn intersects(&self, ray: &Ray, limit: f32) -> bool {
        let padding = Vec3::splat(0.0001);
        let a = (self.lo - padding - ray.origin) * ray.inv;
        let b = (self.hi + padding - ray.origin) * ray.inv;
        a.min(b).max_element().max(0.) <= a.max(b).min_element().min(limit)
    }
}

struct CapsuleQuery {
    start: Vec3,
    delta: Vec3,
    radius2: f32,
}

impl CapsuleQuery {
    /// Closest pair on two *closed* segments. When the edge-side parameter
    /// clamps, reproject its endpoint onto the capsule's centre line.
    #[inline]
    fn touches_edge(&self, a: Vec3, b: Vec3) -> bool {
        let u = self.delta;
        let v = b - a;
        let w = self.start - a;
        let uu = u.length_squared();
        let vv = v.length_squared();
        let wu = w.dot(u);
        if vv == 0. {
            let t = if uu == 0. {
                0.
            } else {
                (-wu / uu).clamp(0., 1.)
            };
            return (w + t * u).length_squared() <= self.radius2;
        }
        let normal = u.cross(v);
        let det = normal.length_squared();
        // Parallel and stationary paths can start at either boundary.
        let mut t = if det == 0. {
            0.
        } else {
            (v.cross(w).dot(normal) / det).clamp(0., 1.)
        };
        let s = (w + t * u).dot(v) / vv;
        let s_clamped = s.clamp(0., 1.);
        if s != s_clamped && uu > 0. {
            t = ((s_clamped * u.dot(v) - wu) / uu).clamp(0., 1.);
        }
        (w + t * u - s_clamped * v).length_squared() <= self.radius2
    }

    #[inline]
    fn touches_triangle(&self, a: Vec3, b: Vec3, c: Vec3) -> bool {
        let ab = b - a;
        let ac = c - a;
        let n = ab.cross(ac);
        let n2 = n.length_squared();
        if n2 > 0. {
            let ht = (self.start - a).dot(n);
            let slope = self.delta.dot(n);
            // The minimum over the infinite plane is at a segment endpoint
            // or at a crossing. Check whether its projection is on the face.
            let time = if slope == 0. {
                0.
            } else {
                (-ht / slope).clamp(0., 1.)
            };
            let separation = ht + time * slope;
            if separation * separation > self.radius2 * n2 && (time == 0. || time == 1.) {
                return false;
            }
            let p = self.start + time * self.delta;
            if ab.cross(p - a).dot(n) >= 0.
                && (c - b).cross(p - b).dot(n) >= 0.
                && (a - c).cross(p - c).dot(n) >= 0.
            {
                return true;
            }
        }
        // Otherwise the nearest pair must include a triangle boundary point.
        self.touches_edge(a, b) || self.touches_edge(b, c) || self.touches_edge(c, a)
    }
}

struct Triangle {
    a: Vec3,
    b: Vec3,
    c: Vec3,
    material: u8,
}

impl Triangle {
    #[inline]
    fn centroid_sum(&self, axis: usize) -> f32 {
        self.a[axis] + self.b[axis] + self.c[axis]
    }

    // Two-sided Möller-Trumbore. A small barycentric tolerance closes
    // hairline cracks between adjacent triangles on a shared edge.
    #[inline]
    fn intersect(&self, ray: &Ray, limit: f32) -> Option<Hit> {
        let e = self.b - self.a;
        let f = self.c - self.a;
        let p = ray.dir.cross(f);
        let determinant = e.dot(p);
        if determinant.abs() < 1e-10 {
            return None;
        }
        let inv = 1. / determinant;
        let offset = ray.origin - self.a;
        let u = offset.dot(p) * inv;
        const EPS: f32 = 0.00001;
        if !(-EPS..=1. + EPS).contains(&u) {
            return None;
        }
        let q = offset.cross(e);
        let v = ray.dir.dot(q) * inv;
        if v < -EPS || u + v > 1. + EPS {
            return None;
        }
        let distance = f.dot(q) * inv;
        if distance < 0.0001 || distance > limit {
            return None;
        }
        let normal = e.cross(f).normalize() * determinant.signum();
        Some(Hit {
            point: ray.origin + distance * ray.dir,
            normal,
            distance,
            material: self.material,
        })
    }
}

/// Contiguous preorder tree. A branch has zero count, a left child at
/// its own index + 1 and a right child at `start`. Leaves own triangle ranges.
struct Node {
    bounds: Bounds,
    start: u32,
    count: u32,
}

#[derive(Default)]
struct Tree {
    nodes: Vec<Node>,
    tris: Vec<Triangle>,
}

impl Tree {
    fn touches(
        &self,
        index: usize,
        region: Bounds,
        capsule: &CapsuleQuery,
        pose: Option<Affine3A>,
    ) -> bool {
        let node = &self.nodes[index];
        if !node.bounds.overlaps(region) {
            return false;
        }
        let start = node.start as usize;
        if node.count == 0 {
            return self.touches(index + 1, region, capsule, pose)
                || self.touches(start, region, capsule, pose);
        }
        self.tris[start..start + node.count as usize]
            .iter()
            .any(|t| {
                // Local bounds are conservative, but narrow phase is always in
                // world space, even with nonuniformly scaled or rotating panels.
                if let Some(m) = pose {
                    capsule.touches_triangle(
                        m.transform_point3(t.a),
                        m.transform_point3(t.b),
                        m.transform_point3(t.c),
                    )
                } else {
                    capsule.touches_triangle(t.a, t.b, t.c)
                }
            })
    }
    fn build(mut tris: Vec<Triangle>) -> Self {
        let mut nodes = Vec::with_capacity(tris.len() / 3 + 1);
        Self::partition(&mut nodes, &mut tris, 0);
        Self { nodes, tris }
    }
    fn partition(nodes: &mut Vec<Node>, all: &mut [Triangle], offset: usize) {
        let mut lo = Vec3::splat(f32::INFINITY);
        let mut hi = -lo;
        for t in all.iter() {
            lo = lo.min(t.a).min(t.b).min(t.c);
            hi = hi.max(t.a).max(t.b).max(t.c);
        }
        let id = nodes.len();
        nodes.push(Node {
            bounds: Bounds { lo, hi },
            start: offset as u32,
            count: all.len() as u32,
        });
        if all.len() <= 10 {
            return;
        }
        let extent = hi - lo;
        let axis = if extent.x >= extent.y.max(extent.z) {
            0
        } else if extent.y > extent.z {
            1
        } else {
            2
        };
        let center = (lo[axis] + hi[axis]) * 1.5;
        let mut mid = 0;
        for i in 0..all.len() {
            if all[i].centroid_sum(axis) < center {
                all.swap(i, mid);
                mid += 1;
            }
        }
        if mid < all.len() / 6 || all.len() - mid < all.len() / 6 {
            mid = all.len() / 2;
            all.select_nth_unstable_by(mid, |a, b| {
                a.centroid_sum(axis).total_cmp(&b.centroid_sum(axis))
            });
        }
        let (left, right) = all.split_at_mut(mid);
        Self::partition(nodes, left, offset);
        nodes[id].count = 0;
        nodes[id].start = nodes.len() as u32;
        Self::partition(nodes, right, offset + mid);
    }

    fn trace(&self, index: usize, ray: &Ray, limit: &mut f32, result: &mut Option<Hit>) {
        let node = &self.nodes[index];
        if !node.bounds.intersects(ray, *limit) {
            return;
        }
        let start = node.start as usize;
        if node.count == 0 {
            self.trace(index + 1, ray, limit, result);
            self.trace(start, ray, limit, result);
        } else {
            for tri in &self.tris[start..start + node.count as usize] {
                if let Some(hit) = tri.intersect(ray, *limit) {
                    *limit = hit.distance;
                    *result = Some(hit);
                }
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn panel(z: f32, material: u8) -> Triangle {
        Triangle {
            a: Vec3::new(-1., -1., z),
            b: Vec3::new(1., -1., z),
            c: Vec3::new(0., 2., z),
            material,
        }
    }

    #[test]
    fn sphere_face_edge_and_corner_clearance() {
        let world = Surface {
            ready: true,
            fixed: vec![Tree::build(vec![panel(0., 1)])],
            ..default()
        };
        assert!(world.overlaps_sphere(Vec3::Z * 0.125, 0.125));
        assert!(!world.overlaps_sphere(Vec3::Z * 0.126, 0.125));
        assert!(world.overlaps_sphere(Vec3::new(0., -1.125, 0.), 0.125));
        assert!(!world.overlaps_sphere(Vec3::new(0., -1.125, 0.125), 0.15));
        assert!(world.overlaps_sphere(Vec3::new(0., 2.1, 0.), 0.101));
        assert!(!world.overlaps_sphere(Vec3::new(0.8, 1.9, 0.), 0.2));
    }

    #[test]
    fn continuous_sweep_catches_thin_panels_and_parallel_grazing() {
        let world = Surface {
            ready: true,
            fixed: vec![Tree::build((0..32).map(|i| panel(i as f32, 0)).collect())],
            ..default()
        };
        assert!(!world.clear_segment(-Vec3::Z * 8., Vec3::Z * 17.5, 0.05));
        let offset = Vec3::new(0., -1.1, -0.1);
        let a = offset - Vec3::X * 2.;
        let b = offset + Vec3::X * 2.;
        assert!(!world.clear_segment(a, b, 0.15));
        assert!(world.clear_segment(a, b, 0.14));
        // The segment centre line misses the triangle entirely. Its body
        // still sweeps across the middle of the leftmost edge.
        let edge = Vec3::new(0., -1.125, 0.);
        assert!(!world.clear_segment(edge - Vec3::Z, edge + Vec3::Z, 0.13));
        assert!(world.clear_segment(edge - Vec3::Z, edge + Vec3::Z, 0.12));
        assert!(!world.clear_segment(Vec3::new(-2., 0., -0.1), Vec3::new(2., 0., -0.1), 0.11));
    }

    #[test]
    fn nearest_two_sided_surface_and_range() {
        let world = Surface {
            ready: true,
            fixed: vec![Tree::build((1..=80).map(|z| panel(z as f32, z)).collect())],
            ..default()
        };
        let hit = world.cast(Vec3::ZERO, Vec3::Z * 4., 1.).unwrap();
        assert_eq!(hit.point, Vec3::Z);
        assert_eq!(hit.material, 1);
        assert_eq!(hit.normal, Vec3::NEG_Z);
        assert!(world.cast(Vec3::ZERO, Vec3::Z, 0.99).is_none());
        let hit = world.cast(Vec3::Z * 55.2, Vec3::NEG_Z, 1.).unwrap();
        assert_eq!(hit.material, 55);
        assert_eq!(hit.normal, Vec3::Z);
        assert!((hit.distance - 0.2).abs() < 0.00001);
        assert!(world.cast(Vec3::ZERO, Vec3::ZERO, 100.).is_none());
    }

    #[test]
    fn transformed_leaf_uses_world_distance_and_normal() {
        let mut world = Surface {
            ready: true,
            ..default()
        };
        let transform = Affine3A::from_scale_rotation_translation(
            Vec3::new(0.5, 1., 3.),
            Quat::from_rotation_y(std::f32::consts::FRAC_PI_2),
            Vec3::X * 7.,
        );
        world
            .moving
            .add(Entity::PLACEHOLDER, vec![panel(0., 1)], transform);
        let h = world.cast(Vec3::ZERO, Vec3::X, 8.).unwrap();
        assert!(h.point.distance(Vec3::X * 7.) < 0.00001);
        assert!(h.normal.distance(-Vec3::X) < 0.00001);
        assert!(world.cast(Vec3::ZERO, Vec3::X, 6.).is_none());
        assert!(world.cast(Vec3::Z, Vec3::X, 8.).is_none());
        assert!(world.overlaps_sphere(Vec3::X * 6.91, 0.1));
        assert!(!world.overlaps_sphere(Vec3::X * 6.8, 0.1));
        assert!(!world.clear_segment(Vec3::ZERO, Vec3::X * 8., 0.1));
        assert!(world.clear_segment(Vec3::Z, Vec3::Z + Vec3::X * 8., 0.1));
    }

    #[test]
    fn opening_a_hinged_panel_removes_the_original_hit() {
        for name in ["Door_Test_L", "Window_W2134", "Mill rotor"] {
            check_hinge(name);
        }
    }

    #[test]
    fn moving_grid_covers_crossings_without_visiting_distant_hinges() {
        let mut world = Surface {
            ready: true,
            ..default()
        };
        for i in 0..128 {
            world.moving.add(
                Entity::from_raw(i),
                vec![panel(0., 1)],
                Affine3A::from_translation(Vec3::new(24. * i as f32, 0., 2.)),
            );
        }
        let local = Bounds {
            lo: Vec3::new(0.2, 0., 1.),
            hi: Vec3::new(1., 1., 2.),
        };
        assert_eq!(world.moving.candidates(local).count(), 1);
        world.moving.set_pose(
            Entity::from_raw(0),
            Affine3A::from_translation(Vec3::new(-8., 0., -80.)),
        );
        assert_eq!(world.moving.candidates(local).count(), 0);
        let hit = Vec3::new(-8., 0., -80.);
        assert!(world.overlaps_sphere(hit + Vec3::X * 0.2, 0.05));
        assert!(world.overlaps_sphere(hit - Vec3::X * 0.2, 0.05));
        for range in [1., 120., f32::INFINITY] {
            let eye = hit + Vec3::Z * range.min(100.);
            assert_eq!(world.cast(eye, Vec3::NEG_Z, range).unwrap().point, hit);
            assert!(!world.clear_segment(eye, hit, 0.1));
        }
    }

    fn check_hinge(name: &'static str) {
        use bevy::{
            asset::RenderAssetUsages,
            render::mesh::{Indices, PrimitiveTopology},
        };
        let mut app = App::new();
        app.add_plugins((TransformPlugin, HierarchyPlugin, SurfacePlugin))
            .init_resource::<Assets<Mesh>>();
        let panel = Mesh::new(
            PrimitiveTopology::TriangleList,
            RenderAssetUsages::default(),
        )
        .with_inserted_attribute(
            Mesh::ATTRIBUTE_POSITION,
            vec![[0., 0., 0.], [2., 0., 0.], [0., 2., 0.]],
        )
        .with_inserted_indices(Indices::U32(vec![0, 1, 2]));
        let mesh = app.world_mut().resource_mut::<Assets<Mesh>>().add(panel);
        let hinge = app
            .world_mut()
            .spawn((Name::new(name), Transform::from_xyz(0., 0., -2.)))
            .id();
        app.world_mut()
            .spawn((Mesh3d(mesh), GltfMaterialName("oak".to_owned())))
            .set_parent(hinge);
        let eye = Vec3::new(0.5, 0.5, 0.);
        app.update();
        assert_eq!(
            app.world()
                .resource::<Surface>()
                .cast(eye, Vec3::NEG_Z, 3.)
                .unwrap()
                .material,
            1
        );
        app.world_mut()
            .get_mut::<Transform>(hinge)
            .unwrap()
            .rotate_y(std::f32::consts::FRAC_PI_2);
        app.update();
        let world = app.world().resource::<Surface>();
        assert!(world.cast(eye, Vec3::NEG_Z, 3.).is_none());
        assert!(world.clear_segment(eye, eye - Vec3::Z * 3., 0.2));
        assert!(!world.clear_segment(eye, eye - Vec3::Z * 3., 0.51));
        assert!(world.cast(eye - Vec3::Z * 2.5, Vec3::NEG_X, 1.).is_some());
    }
}
