(function (global) {
  "use strict";

  function createView(canvas, viewport) {
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.localClippingEnabled = true;
    renderer.setClearColor(0x000000, 0);

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(38, 1, 0.05, 40);
    const hemi = new THREE.HemisphereLight(0xf4fffb, 0xc9b48a, 0.95);
    const key = new THREE.DirectionalLight(0xffffff, 0.72);
    key.position.set(2.2, 3.4, 2.6);
    const fill = new THREE.DirectionalLight(0xddeee8, 0.35);
    fill.position.set(-2.4, 0.6, -1.8);
    scene.add(hemi, key, fill);

    const dummy = new THREE.Object3D();
    const sphereGeo = new THREE.SphereGeometry(1, 12, 10);
    const capGeo = new THREE.CircleGeometry(1, 18);
    const cellMat = new THREE.MeshLambertMaterial({ color: 0xffffff });
    const capMat = new THREE.MeshLambertMaterial({ color: 0xffffff, side: THREE.DoubleSide });
    const cellsMesh = new THREE.InstancedMesh(sphereGeo, cellMat, 9000);
    const capsMesh = new THREE.InstancedMesh(capGeo, capMat, 9000);
    cellsMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    capsMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    cellsMesh.frustumCulled = false;
    capsMesh.frustumCulled = false;
    scene.add(cellsMesh, capsMesh);
    const initColor = new THREE.Color(0xffffff);
    for (let i = 0; i < 9000; i++) {
      cellsMesh.setColorAt(i, initColor);
      capsMesh.setColorAt(i, initColor);
    }

    const clipPlane = new THREE.Plane(new THREE.Vector3(-1, 0, 0), 0);
    const state = {
      yaw: 0.55,
      pitch: 0.10,
      dist: 3.7,
      pan: new THREE.Vector3(0, 0, 0),
      targetDist: 3.7,
      targetPan: new THREE.Vector3(0, 0, 0),
      dragging: false,
      panning: false,
      userMoved: false,
      lastX: 0,
      lastY: 0
    };

    function resize() {
      const w = viewport.clientWidth;
      const h = viewport.clientHeight;
      renderer.setSize(w, h, false);
      camera.aspect = w / Math.max(h, 1);
      camera.updateProjectionMatrix();
    }

    function applyCamera() {
      state.dist += (state.targetDist - state.dist) * 0.18;
      state.pan.lerp(state.targetPan, 0.18);
      const cp = Math.cos(state.pitch);
      camera.position.set(
        state.pan.x + state.dist * Math.sin(state.yaw) * cp,
        state.pan.y + state.dist * Math.sin(state.pitch),
        state.pan.z + state.dist * Math.cos(state.yaw) * cp
      );
      camera.lookAt(state.pan);
    }

    function lerpNum(a, b, t) { return a + (b - a) * t; }

    function planeFromMode(mode, depth, dir, cameraPlane, structureFocus) {
      if (mode === "none" || depth <= 0) return null;
      const d = depth / 100;
      let normal = new THREE.Vector3(1, 0, 0);
      if (mode === "sagittal" || mode === "structure") normal.set(1, 0, 0);
      if (mode === "frontal") normal.set(0, 0, 1);
      if (mode === "transverse") normal.set(0, 1, 0);
      if (mode === "camera") {
        camera.getWorldDirection(normal);
        normal.multiplyScalar(-1);
      }
      if (mode === "structure" && structureFocus) {
        normal.set(1, 0, 0);
      }
      normal.normalize();
      const extent = 1.12;
      const offset = dir === "deep" ? lerpNum(-extent, extent, d) : lerpNum(extent, -extent, d);
      return new THREE.Plane(normal.clone().negate(), offset);
    }

    function setClipping(plane) {
      if (plane) {
        cellMat.clippingPlanes = [plane];
        capMat.clippingPlanes = [];
        clipPlane.copy(plane);
      } else {
        cellMat.clippingPlanes = [];
        capMat.clippingPlanes = [];
      }
      cellMat.needsUpdate = true;
    }

    function updateInstances(snap, plane, highlightId, t) {
      const color = new THREE.Color();
      let capCount = 0;
      const nrm = plane ? plane.normal : null;
      const quat = new THREE.Quaternion();
      const sagittalCut = !!(plane && Math.abs(plane.normal.x) > 0.82);
      const planeX = plane && Math.abs(plane.normal.x) > 0.2 ? -plane.constant / plane.normal.x : 0;
      const showSlice = sagittalCut && planeX <= 0.28;
      if (plane) quat.setFromUnitVectors(new THREE.Vector3(0, 0, 1), nrm.clone().negate());

      for (let i = 0; i < snap.cells.length; i++) {
        const item = snap.cells[i];
        const slice = !!item.cell.slice;
        if (slice && !showSlice) {
          dummy.scale.set(0, 0, 0);
          dummy.updateMatrix();
          cellsMesh.setMatrixAt(i, dummy.matrix);
          continue;
        }
        if (showSlice && !slice) {
          dummy.scale.set(0, 0, 0);
          dummy.updateMatrix();
          cellsMesh.setMatrixAt(i, dummy.matrix);
          continue;
        }
        const match = highlightId ? global.GASTRO_EMBRYO.cellMatches(item.cell, highlightId, t) : false;
        const dim = highlightId && !match && !["blastocoel", "brachet", "archenteron"].includes(highlightId);
        const drawX = slice && sagittalCut
          ? planeX + (plane.normal.x < 0 ? -0.042 : 0.042)
          : item.p[0];
        dummy.position.set(drawX, item.p[1], item.p[2]);
        dummy.scale.set(item.scale[0], item.scale[1], item.scale[2]);
        if (item.axis) {
          dummy.quaternion.setFromUnitVectors(
            new THREE.Vector3(0, 1, 0),
            new THREE.Vector3(item.axis[0], item.axis[1], item.axis[2]).normalize()
          );
        } else {
          dummy.quaternion.identity();
        }
        dummy.updateMatrix();
        cellsMesh.setMatrixAt(i, dummy.matrix);
        color.setRGB(item.color[0], item.color[1], item.color[2]);
        if (match) color.offsetHSL(0, 0.05, 0.08);
        if (dim) color.multiplyScalar(0.72);
        cellsMesh.setColorAt(i, color);

        if (plane) {
          const dist = plane.distanceToPoint(dummy.position);
          const r = Math.max(item.scale[0], item.scale[1], item.scale[2]);
          if (Math.abs(dist) < r * 0.98) {
            const capR = Math.sqrt(Math.max(0, r * r - dist * dist)) * 0.90;
            const capPos = dummy.position.clone().addScaledVector(plane.normal, -dist);
            dummy.position.copy(capPos);
            dummy.quaternion.copy(quat);
            dummy.scale.set(capR, capR, capR);
            dummy.updateMatrix();
            capsMesh.setMatrixAt(capCount, dummy.matrix);
            capsMesh.setColorAt(capCount, color);
            capCount++;
          }
        }
      }
      for (let i = snap.cells.length; i < 9000; i++) {
        dummy.scale.set(0, 0, 0);
        dummy.updateMatrix();
        cellsMesh.setMatrixAt(i, dummy.matrix);
      }
      for (let i = capCount; i < 9000; i++) {
        dummy.scale.set(0, 0, 0);
        dummy.updateMatrix();
        capsMesh.setMatrixAt(i, dummy.matrix);
      }
      cellsMesh.count = snap.cells.length;
      capsMesh.count = capCount;
      cellsMesh.instanceMatrix.needsUpdate = true;
      capsMesh.instanceMatrix.needsUpdate = true;
      if (cellsMesh.instanceColor) cellsMesh.instanceColor.needsUpdate = true;
      if (capsMesh.instanceColor) capsMesh.instanceColor.needsUpdate = true;
    }

    function project(p) {
      const v = new THREE.Vector3(p[0], p[1], p[2]).project(camera);
      const w = viewport.clientWidth;
      const h = viewport.clientHeight;
      return {
        x: (v.x * 0.5 + 0.5) * w,
        y: (-v.y * 0.5 + 0.5) * h,
        visible: v.z < 1
      };
    }

    function bindControls() {
      canvas.addEventListener("contextmenu", (e) => e.preventDefault());
      canvas.addEventListener("pointerdown", (e) => {
        canvas.setPointerCapture(e.pointerId);
        state.dragging = e.button === 0;
        state.panning = e.button === 2 || e.button === 1;
        state.lastX = e.clientX;
        state.lastY = e.clientY;
      });
      canvas.addEventListener("pointermove", (e) => {
        if (!state.dragging && !state.panning) return;
        const dx = e.clientX - state.lastX;
        const dy = e.clientY - state.lastY;
        state.lastX = e.clientX;
        state.lastY = e.clientY;
        if (state.dragging) {
          state.userMoved = true;
          state.yaw -= dx * 0.008;
          state.pitch = Math.max(-1.2, Math.min(1.2, state.pitch + dy * 0.008));
        } else {
          const panScale = state.dist * 0.0018;
          const right = new THREE.Vector3().crossVectors(camera.up, camera.position.clone().sub(state.pan)).normalize();
          const up = camera.up.clone().normalize();
          state.targetPan.addScaledVector(right, dx * panScale);
          state.targetPan.addScaledVector(up, dy * panScale);
          state.pan.copy(state.targetPan);
        }
      });
      const end = () => { state.dragging = false; state.panning = false; };
      canvas.addEventListener("pointerup", end);
      canvas.addEventListener("pointerleave", end);
      canvas.addEventListener("wheel", (e) => {
        e.preventDefault();
        state.targetDist = Math.max(1.6, Math.min(7.5, state.targetDist + e.deltaY * 0.003));
      }, { passive: false });
    }

    function zoom(delta) {
      state.targetDist = Math.max(1.6, Math.min(7.5, state.targetDist + delta));
    }

    function resetView() {
      state.yaw = 0.55;
      state.pitch = 0.10;
      state.targetDist = 3.7;
      state.targetPan.set(0, 0, 0);
    }

    function lookSagittal() {
      state.yaw = Math.PI * 0.5;
      state.pitch = 0.04;
      state.targetDist = 3.45;
      state.targetPan.set(0, 0, 0);
      state.userMoved = false;
    }

    function focusPoint(p, dist) {
      state.targetPan.set(p[0], p[1], p[2]);
      state.targetDist = dist || 2.15;
    }

    bindControls();
    resize();
    window.addEventListener("resize", resize);

    return {
      renderer, scene, camera, state,
      resize, applyCamera, planeFromMode, setClipping, updateInstances, project,
      zoom, resetView, lookSagittal, focusPoint
    };
  }

  global.GASTRO_VIEW = { createView };
})(window);
