import * as THREE from 'https://cdn.skypack.dev/three@0.129.0/build/three.module.js';
import { GLTFLoader } from 'https://cdn.skypack.dev/three@0.129.0/examples/jsm/loaders/GLTFLoader.js';
import { gsap } from 'https://cdn.skypack.dev/gsap';

const camera = new THREE.PerspectiveCamera(
    10,
    window.innerWidth / window.innerHeight,
    0.1,
    1000
);
camera.position.z = 13;

const scene = new THREE.Scene();
let earth;
let mapPin;
let mixer;
const loader = new GLTFLoader();

// Load Earth Animation
loader.load('earth_animation.glb',
    function (gltf) {
        earth = gltf.scene;
        earth.scale.set(0.5, 0.5, 0.5); // Increase scale for better HD appearance
        scene.add(earth);
        
        mixer = new THREE.AnimationMixer(earth);
        mixer.clipAction(gltf.animations[0]).play();
        modelMove();
    },
    function (xhr) {},
    function (error) {}
);

// Load Map Pin
loader.load('map_pin_animation.glb',
    function (gltf) {
        mapPin = gltf.scene;
        mapPin.scale.set(10, 10, 10); // Adjust scale as needed
        
        // Set the position of the map pin
        mapPin.position.set(0, 0, 1); // Adjust the Z value to move it in front of the earth
        scene.add(mapPin);
    },
    function (xhr) {},
    function (error) {}
);

const renderer = new THREE.WebGLRenderer({alpha: true});
renderer.setSize(window.innerWidth, window.innerHeight);
document.getElementById('container3D').appendChild(renderer.domElement);    

// Light
const ambientLight = new THREE.AmbientLight(0xffffff, 2.0); // Increased intensity
scene.add(ambientLight);

const topLight = new THREE.DirectionalLight(0xffffff, 2.0); // Increased intensity
topLight.position.set(500, 500, 500);
scene.add(topLight);

const reRender3D = () => {
    requestAnimationFrame(reRender3D);
    renderer.render(scene, camera);
    if(mixer) mixer.update(0.02);
};
reRender3D();