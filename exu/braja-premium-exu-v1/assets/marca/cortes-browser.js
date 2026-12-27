/* Geometrias lapidadas do Motion Studio Ijexá (Three.js) para uso no navegador. */
window.createCrystalGeometryByCut = function createCrystalGeometryByCut(cut, index = 0) {
  let actualCut = cut;
  if (cut === "mixed_jewelry") {
    const mixList = ["faceted_48", "bicone_swarovski", "teardrop_briolette", "diamond_brilliant", "rondelle_crystal", "emerald_octagon"];
    actualCut = mixList[index % mixList.length];
  }
  let geo;
  if (actualCut === "faceted_32") {
    geo = new THREE.IcosahedronGeometry(0.62, 0);
  } else if (actualCut === "faceted_60") {
    geo = new THREE.IcosahedronGeometry(0.62, 1);
  } else if (actualCut === "bicone_swarovski") {
    const pts = [
      new THREE.Vector2(0.001, 0.68),
      new THREE.Vector2(0.24, 0.54),
      new THREE.Vector2(0.66, 0.0),
      new THREE.Vector2(0.24, -0.54),
      new THREE.Vector2(0.001, -0.68),
    ];
    geo = new THREE.LatheGeometry(pts, 10);
  } else if (actualCut === "teardrop_briolette") {
    const pts = [
      new THREE.Vector2(0.001, 0.84),
      new THREE.Vector2(0.25, 0.42),
      new THREE.Vector2(0.54, 0.02),
      new THREE.Vector2(0.58, -0.32),
      new THREE.Vector2(0.36, -0.66),
      new THREE.Vector2(0.001, -0.78),
    ];
    geo = new THREE.LatheGeometry(pts, 10);
  } else if (actualCut === "diamond_brilliant") {
    const pts = [
      new THREE.Vector2(0.001, 0.44),
      new THREE.Vector2(0.38, 0.44),
      new THREE.Vector2(0.66, 0.16),
      new THREE.Vector2(0.66, 0.06),
      new THREE.Vector2(0.001, -0.7),
    ];
    geo = new THREE.LatheGeometry(pts, 12);
  } else if (actualCut === "emerald_octagon") {
    const pts = [
      new THREE.Vector2(0.001, 0.64),
      new THREE.Vector2(0.38, 0.64),
      new THREE.Vector2(0.58, 0.44),
      new THREE.Vector2(0.58, -0.44),
      new THREE.Vector2(0.38, -0.64),
      new THREE.Vector2(0.001, -0.64),
    ];
    geo = new THREE.LatheGeometry(pts, 8);
    geo.scale(0.88, 1.08, 0.74);
  } else if (actualCut === "rondelle_crystal") {
    geo = new THREE.SphereGeometry(0.6, 12, 5);
    geo.scale(1.2, 0.74, 1.2);
  } else {
    geo = new THREE.SphereGeometry(0.6, 12, 5);
  }
  if (geo && geo.index) geo = geo.toNonIndexed();
  if (geo) geo.computeVertexNormals();
  return geo;
};
