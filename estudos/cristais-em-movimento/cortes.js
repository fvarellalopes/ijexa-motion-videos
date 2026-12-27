    function createCrystalGeometryByCut(cut, index = 0) {
      let actualCut = cut;
      if (cut === 'mixed_jewelry') {
        const mixList = ['faceted_48', 'bicone_swarovski', 'teardrop_briolette', 'diamond_brilliant', 'rondelle_crystal', 'emerald_octagon'];
        actualCut = mixList[index % mixList.length];
      }

      let geo;
      if (actualCut === 'faceted_32') {
        geo = new THREE.IcosahedronGeometry(0.62, 0);
      } else if (actualCut === 'faceted_60') {
        geo = new THREE.IcosahedronGeometry(0.62, 1);
      } else if (actualCut === 'bicone_swarovski') {
        // 10-sided Swarovski Bicone (Pião Lapidado)
        const pts = [
          new THREE.Vector2(0.001, 0.68),
          new THREE.Vector2(0.24, 0.54),
          new THREE.Vector2(0.66, 0.0),
          new THREE.Vector2(0.24, -0.54),
          new THREE.Vector2(0.001, -0.68)
        ];
        geo = new THREE.LatheGeometry(pts, 10);
      } else if (actualCut === 'teardrop_briolette') {
        // Faceted Teardrop / Briolette Pendant
        const pts = [
          new THREE.Vector2(0.001, 0.84),
          new THREE.Vector2(0.25, 0.42),
          new THREE.Vector2(0.54, 0.02),
          new THREE.Vector2(0.58, -0.32),
          new THREE.Vector2(0.36, -0.66),
          new THREE.Vector2(0.001, -0.78)
        ];
        geo = new THREE.LatheGeometry(pts, 10);
      } else if (actualCut === 'diamond_brilliant') {
        // Royal Brilliant Cut (Flat Table + Crown + Pavilion Point)
        const pts = [
          new THREE.Vector2(0.001, 0.44),
          new THREE.Vector2(0.38, 0.44),
          new THREE.Vector2(0.66, 0.16),
          new THREE.Vector2(0.66, 0.06),
          new THREE.Vector2(0.001, -0.70)
        ];
        geo = new THREE.LatheGeometry(pts, 12);
      } else if (actualCut === 'emerald_octagon') {
        // Step-cut Octagonal Emerald Gem
        const pts = [
          new THREE.Vector2(0.001, 0.64),
          new THREE.Vector2(0.38, 0.64),
          new THREE.Vector2(0.58, 0.44),
          new THREE.Vector2(0.58, -0.44),
          new THREE.Vector2(0.38, -0.64),
          new THREE.Vector2(0.001, -0.64)
        ];
        geo = new THREE.LatheGeometry(pts, 8);
        geo.scale(0.88, 1.08, 0.74);
      } else if (actualCut === 'dodeca_sacred') {
        geo = new THREE.DodecahedronGeometry(0.62, 0);
      } else if (actualCut === 'rondelle_crystal') {
        geo = new THREE.SphereGeometry(0.60, 12, 5);
        geo.scale(1.20, 0.74, 1.20);
      } else if (actualCut === 'smooth_porcelain') {
        return new THREE.SphereGeometry(0.56, 24, 24);
      } else {
        // Default 48-face Bola de Cristal Lapidada
        geo = new THREE.SphereGeometry(0.60, 12, 5);
      }

      // Convert indexed geometry to non-indexed so every polygon face has a crisp flat normal
      if (geo && geo.index) {
        geo = geo.toNonIndexed();
      }
      if (geo) {
        geo.computeVertexNormals();
      }
      return geo;
    }
module.exports=createCrystalGeometryByCut
