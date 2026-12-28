// Preserve the overhead view when entering a perspective street walk.
export function prepareWalkView(engine) {
  const mode = engine.getCameraMode();
  const target = engine.controls.target.clone();
  let ortho;
  if (mode === '2d') {
    const c = engine.orthoCamera;
    ortho = {
      left: c.left, right: c.right, top: c.top, bottom: c.bottom, zoom: c.zoom,
      position: c.position.clone(), quaternion: c.quaternion.clone(), up: c.up.clone()
    };
    engine.setCameraMode('3d');
  }
  return () => {
    engine.controls.target.copy(target);
    if (ortho) {
      engine.setCameraMode('2d');
      const c = engine.orthoCamera;
      for (const k of ['left', 'right', 'top', 'bottom', 'zoom']) c[k] = ortho[k];
      c.position.copy(ortho.position);
      c.quaternion.copy(ortho.quaternion);
      c.up.copy(ortho.up);
      c.updateProjectionMatrix();
    }
  };
}
