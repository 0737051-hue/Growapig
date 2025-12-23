import streamlit as st
import streamlit.components.v1 as components
import json
import random

# --- Page Configuration ---
st.set_page_config(page_title="3D Pig Farm Simulator", layout="wide")

# --- Initialize Game State ---
# Ensure variables exist before the first run
if 'money' not in st.session_state:
    st.session_state.money = 1000
if 'pigs' not in st.session_state:
    st.session_state.pigs = []

# --- Game Logic Functions ---
def buy_pig():
    if st.session_state.money >= 200:
        # Generate random unique ID and position
        new_id = random.randint(1000, 9999)
        new_pig = {
            "id": new_id,
            "x": random.uniform(-7, 7),
            "z": random.uniform(-7, 7),
            "scale": 1.0,
            "weight": 10
        }
        st.session_state.pigs.append(new_pig)
        st.session_state.money -= 200
    else:
        st.sidebar.error("돈이 부족합니다! (새끼 돼지: 200원)")

def feed_all():
    if not st.session_state.pigs:
        st.sidebar.warning("먹이를 줄 돼지가 없습니다.")
        return
        
    if st.session_state.money >= 50:
        for pig in st.session_state.pigs:
            pig["scale"] = round(pig["scale"] + 0.2, 2)
            pig["weight"] += 10
        st.session_state.money -= 50
    else:
        st.sidebar.error("사료값이 부족합니다! (50원)")

def harvest_pig(pig_id):
    # Find and remove pig by ID to avoid index errors
    target_idx = -1
    for i, pig in enumerate(st.session_state.pigs):
        if pig["id"] == pig_id:
            target_idx = i
            break
            
    if target_idx != -1:
        reward = st.session_state.pigs[target_idx]["weight"] * 15
        st.session_state.money += reward
        st.session_state.pigs.pop(target_idx)
        st.rerun()

# --- Sidebar UI ---
st.sidebar.title("🐷 돼지 농장 관리")
st.sidebar.subheader(f"현재 자산: {st.session_state.money:,}원")

if st.sidebar.button("🆕 새끼 돼지 입양 (200원)", use_container_width=True):
    buy_pig()

if st.sidebar.button("🍎 전체 먹이 주기 (50원)", use_container_width=True):
    feed_all()

st.sidebar.markdown("---")
st.sidebar.subheader("내 돼지 목록")

# Use a container for the list to keep it organized
with st.sidebar.container():
    if not st.session_state.pigs:
        st.write("농장이 비어 있습니다.")
    else:
        for pig in st.session_state.pigs:
            col1, col2 = st.columns([3, 2])
            with col1:
                st.write(f"ID:{pig['id']} ({pig['weight']}kg)")
            with col2:
                if st.button(f"수확", key=f"harvest_{pig['id']}"):
                    harvest_pig(pig['id'])

# --- 3D Rendering Component (Three.js) ---
pigs_json = json.dumps(st.session_state.pigs)

three_js_code = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ margin: 0; overflow: hidden; background-color: #87ceeb; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }}
        #ui-overlay {{ 
            position: absolute; 
            top: 15px; 
            left: 15px; 
            color: white; 
            background: rgba(0,0,0,0.4); 
            padding: 10px; 
            border-radius: 8px;
            pointer-events: none;
        }}
    </style>
</head>
<body>
    <div id="ui-overlay">드래그하여 농장 회전</div>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
    <script>
        let scene, camera, renderer;
        const pigsData = {pigs_json};
        
        function init() {{
            scene = new THREE.Scene();
            scene.background = new THREE.Color(0x87ceeb);
            
            camera = new THREE.PerspectiveCamera(60, window.innerWidth / 550, 0.1, 1000);
            renderer = new THREE.WebGLRenderer({{ antialias: true }});
            renderer.setSize(window.innerWidth, 550);
            document.body.appendChild(renderer.domElement);

            // Lights
            const ambientLight = new THREE.AmbientLight(0xffffff, 0.7);
            scene.add(ambientLight);
            
            const dirLight = new THREE.DirectionalLight(0xffffff, 0.6);
            dirLight.position.set(10, 20, 10);
            scene.add(dirLight);

            // Ground
            const groundGeo = new THREE.CircleGeometry(10, 32);
            const groundMat = new THREE.MeshPhongMaterial({{ color: 0x7cfc00 }});
            const ground = new THREE.Mesh(groundGeo, groundMat);
            ground.rotation.x = -Math.PI / 2;
            scene.add(ground);

            // Fence / Boundary
            const fenceGeo = new THREE.TorusGeometry(10, 0.1, 16, 100);
            const fenceMat = new THREE.MeshPhongMaterial({{ color: 0x8b4513 }});
            const fence = new THREE.Mesh(fenceGeo, fenceMat);
            fence.rotation.x = Math.PI / 2;
            scene.add(fence);

            // Pig Creation
            pigsData.forEach(data => {{
                const pig = createPigModel(data.scale);
                pig.position.set(data.x, 0, data.z);
                // Random rotation for variety
                pig.rotation.y = Math.random() * Math.PI * 2;
                scene.add(pig);
            }});

            camera.position.set(0, 10, 15);
            camera.lookAt(0, 0, 0);

            // Basic Mouse Controls
            let isDragging = false;
            let previousMouseX = 0;

            document.addEventListener('mousedown', () => isDragging = true);
            document.addEventListener('mouseup', () => isDragging = false);
            document.addEventListener('mousemove', (e) => {{
                if (isDragging) {{
                    scene.rotation.y += (e.clientX - previousMouseX) * 0.01;
                }}
                previousMouseX = e.clientX;
            }});

            animate();
        }}

        function createPigModel(scale) {{
            const group = new THREE.Group();
            const pinkMat = new THREE.MeshPhongMaterial({{ color: 0xffc0cb }});
            const darkPinkMat = new THREE.MeshPhongMaterial({{ color: 0xffa0b0 }});
            
            // Body
            const body = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.7, 1.2), pinkMat);
            body.position.y = 0.5;
            group.add(body);
            
            // Head
            const head = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.6, 0.5), pinkMat);
            head.position.set(0, 0.75, 0.7);
            group.add(head);
            
            // Snout
            const snout = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.25, 0.2), darkPinkMat);
            snout.position.set(0, 0.7, 1.0);
            group.add(snout);

            // Legs
            const legGeo = new THREE.BoxGeometry(0.15, 0.4, 0.15);
            const legPositions = [
                [-0.3, 0.2, 0.4], [0.3, 0.2, 0.4],
                [-0.3, 0.2, -0.4], [0.3, 0.2, -0.4]
            ];
            legPositions.forEach(pos => {{
                const leg = new THREE.Mesh(legGeo, pinkMat);
                leg.position.set(...pos);
                group.add(leg);
            }});

            group.scale.set(scale, scale, scale);
            return group;
        }}

        function animate() {{
            requestAnimationFrame(animate);
            renderer.render(scene, camera);
        }}

        window.onload = init;
        
        // Handle window resize
        window.onresize = function() {{
            camera.aspect = window.innerWidth / 550;
            camera.updateProjectionMatrix();
            renderer.setSize(window.innerWidth, 550);
        }};
    </script>
</body>
</html>
"""

# Render the 3D Scene
st.title("🐖 3D 돼지 키우기 농장")
st.info("돼지를 키워서 수확하세요! 마우스로 농장을 회전시킬 수 있습니다.")
components.html(three_js_code, height=560)

# Game Instructions
with st.expander("📖 게임 가이드 & 정보"):
    st.write(f"""
    - **초기 자본**: 1,000원
    - **새끼 돼지**: 200원 (구입 시 무작위 위치에 생성)
    - **먹이 주기**: 50원 (모든 돼지가 성장하며 몸무게 10kg 증가)
    - **수확 수익**: 현재 몸무게 × 15원
    - **팁**: 돼지를 충분히 키워서 수확할수록 더 많은 이득을 남길 수 있습니다!
    """)
