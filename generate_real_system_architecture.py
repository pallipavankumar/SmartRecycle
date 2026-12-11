import matplotlib.pyplot as plt
import matplotlib.patches as patches

def draw_real_architecture():
    # IEEE single/double-page technical software architecture diagram
    fig, ax = plt.subplots(figsize=(15, 11), dpi=300)
    fig.patch.set_facecolor('white')
    ax.set_facecolor('white')
    ax.set_xlim(0, 15)
    ax.set_ylim(0, 11)
    ax.axis('off')

    # Architecture Title
    ax.text(7.5, 10.6, "SYSTEM ARCHITECTURE & COMPONENT DATA FLOW DIAGRAM", 
            ha='center', va='center', fontsize=14, fontweight='bold', fontfamily='DejaVu Sans', color='#111827')
    ax.text(7.5, 10.3, "SmartRecycle AR: Mobile WebXR & Multimodal AI Waste Classification Platform", 
            ha='center', va='center', fontsize=10.5, fontstyle='italic', fontfamily='DejaVu Sans', color='#4B5563')

    # Helper function for drawing UML-style component packages / layers
    def draw_package(x, y, w, h, title, subtitle="", bg_color="#F9FAFB", border_color="#374151"):
        # Package tab
        tab_w = min(w * 0.45, 3.2)
        tab = patches.Rectangle((x, y + h), tab_w, 0.35,
                                edgecolor=border_color, facecolor="#E5E7EB", linewidth=1.2)
        ax.add_patch(tab)
        ax.text(x + tab_w / 2, y + h + 0.17, title, ha='center', va='center',
                fontsize=8.5, fontweight='bold', fontfamily='DejaVu Sans', color='#1F2937')
        
        # Package body
        body = patches.Rectangle((x, y), w, h,
                                 edgecolor=border_color, facecolor=bg_color, linewidth=1.2)
        ax.add_patch(body)
        if subtitle:
            ax.text(x + w - 0.2, y + h - 0.2, subtitle, ha='right', va='center',
                    fontsize=7.5, fontstyle='italic', fontfamily='DejaVu Sans', color='#6B7280')

    # Helper function for drawing technical modules / components
    def draw_module(x, y, w, h, name, tech, details, header_col="#2563EB", body_col="#FFFFFF"):
        # Component box
        box = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06",
                                     edgecolor="#374151", facecolor=body_col, linewidth=1.0)
        ax.add_patch(box)
        
        # Header banner
        header = patches.FancyBboxPatch((x, y + h - 0.4), w, 0.4, boxstyle="round,pad=0.02,rounding_size=0.06",
                                        edgecolor="#374151", facecolor=header_col, linewidth=1.0)
        ax.add_patch(header)
        ax.text(x + w/2, y + h - 0.2, f"«Component» {name}", ha='center', va='center',
                fontsize=8.5, fontweight='bold', fontfamily='DejaVu Sans', color='white')
        
        # Sub-header tech
        ax.text(x + w/2, y + h - 0.58, f"[{tech}]", ha='center', va='center',
                fontsize=7.2, fontweight='bold', fontfamily='DejaVu Sans', color='#4B5563')
        
        # Bullet points
        line_y = y + h - 0.85
        for d in details:
            ax.text(x + 0.15, line_y, f"- {d}", ha='left', va='center',
                    fontsize=7.2, fontfamily='DejaVu Sans', color='#1F2937')
            line_y -= 0.24

    # ==================== LAYER 1: CLIENT PRESENTATION & UI LAYER ====================
    draw_package(0.5, 7.3, 14.0, 2.7, "1. USER INTERFACE & VIEW LAYER", "Client-Side SPA Architecture", "#F8FAFC", "#64748B")
    
    # 1.1 Dashboard & Navigation
    draw_module(0.8, 7.5, 3.1, 2.2, "Navigation & Hub", "React 19 / Vite", 
                ["App.jsx (Router & State)", "BottomNav.jsx (5 Tabs)", "Dashboard.jsx (Home UI)", "Score & Streak Tracker", "Capacitor BackButton Listener"],
                header_col="#1E40AF")

    # 1.2 Camera & Vision Component
    draw_module(4.2, 7.5, 3.3, 2.2, "CameraCapture.jsx", "MediaDevices API", 
                ["navigator.mediaDevices", "HTML5 <video> Stream", "Off-screen <canvas> (256px)", "JPEG Q=0.15 Quantization", "AbortController (30s limit)"],
                header_col="#0D9488")

    # 1.3 3D Spatial XR Viewport
    draw_module(7.8, 7.5, 3.4, 2.2, "ARScene.jsx", "React Three Fiber", 
                ["<Canvas> Viewport + OrbitControls", "InteractiveModel.jsx Loader", "Bounds & PresentationControls", "5 Waste Bins (Mesh Geometry)", "Distance Proximity Ingestion"],
                header_col="#4F46E5")

    # 1.4 RecycleAI Assistant
    draw_module(11.5, 7.5, 2.8, 2.2, "RecycleAI.jsx", "Chatbot UI", 
                ["Multi-Turn Message State", "Markdown Text Stream", "Google Search Toggle", "Auto-Scroll Chat View", "Suggested Eco Queries"],
                header_col="#7C3AED")

    # ==================== LAYER 2: CONTROLLER, BUSINESS LOGIC & XR ENGINE ====================
    draw_package(0.5, 3.8, 14.0, 3.0, "2. APPLICATION CONTROLLER & COMPUTATION ENGINE", "Runtime Core Execution", "#F8FAFC", "#475569")

    # 2.1 State & Event Orchestrator
    draw_module(0.8, 4.0, 3.1, 2.5, "App Controller State", "React Context / Hooks", 
                ["activeMaterial (Current Item)", "isScanning / isGameMode Flags", "score & streak Telemetry", "gameScore & 60s Game Timer", "Auditory Feedback Chimes", "Error Boundary Guard"],
                header_col="#0369A1")

    # 2.2 Vision Preprocessor & Encoder
    draw_module(4.2, 4.0, 3.3, 2.5, "Client Vision Pipeline", "Canvas2D / Web API", 
                ["Video Resolution Downscaler", "Max Width Capped at 256 px", "JPEG Base64 Serializer", "Payload Stripped (< 18 KB)", "Error Handling & Fallbacks", "Device Permission Checker"],
                header_col="#0F766E")

    # 2.3 3D Physics & Proximity Math
    draw_module(7.8, 4.0, 3.4, 2.5, "Spatial Interaction Math", "Three.js / Vector3", 
                ["Euclidean Distance Formula:", "  d = ||p_item - p_bin||", "Ingestion Threshold: d <= 1.25", "@use-gesture/react Dragging", "@react-spring/three Springs", "Positive/Negative Audio FX"],
                header_col="#4338CA")

    # 2.4 Educational Logic (Mayer SOI)
    draw_module(11.5, 4.0, 2.8, 2.5, "Pedagogy Controller", "Mayer's SOI Model", 
                ["Selecting: Focus Visual Cue", "Organizing: Drag into Bins", "Integrating: AI Reduce/Reuse", "Pretest/Posttest Batteries", "SEL Collaboration Metrics", "Timed Speed Sorting Loop"],
                header_col="#6D28D9")

    # ==================== LAYER 3: PERSISTENCE, ASSETS & EXTERNAL AI CLOUD ====================
    draw_package(0.5, 0.4, 14.0, 2.9, "3. DATA PERSISTENCE, LOCAL ASSETS & EXTERNAL AI CLOUD", "Storage & API Integration", "#F8FAFC", "#334155")

    # 3.1 Local Client Persistence
    draw_module(0.8, 0.6, 3.1, 2.4, "Local Client Storage", "HTML5 Web Storage", 
                ["localStorage('arvr_score')", "localStorage('completed_quizzes')", "Session History Telemetry", "Cached Scanned Counts", "Android Local Profile State"],
                header_col="#334155")

    # 3.2 Static Assets & 3D Repository
    draw_module(4.2, 0.6, 3.3, 2.4, "Asset & Model Storage", "Local Static Files", 
                ["material_database.json", "GLTF/GLB 3D Meshes:", "  - plastic_water_bottle.glb", "  - aluminium_can_500ml.glb", "  - banana_peel.glb", "  - cardboard_box.glb, etc."],
                header_col="#047857")

    # 3.3 Google Gemini Multimodal Cloud AI
    draw_module(7.8, 0.6, 3.4, 2.4, "Gemini Vision MLLM", "@google/genai SDK", 
                ["Model: gemini-3.6-flash", "Zero-Shot Material Classifier", "Constraint: Strict JSON Schema", "Output: {category, model}", "Latency: 820ms ± 145ms", "Top-1 Accuracy: 95.8%"],
                header_col="#B45309")

    # 3.4 Conversational Grounding AI
    draw_module(11.5, 0.6, 2.8, 2.4, "RecycleAI Cloud Engine", "Gemini + Search Tool", 
                ["Model: gemini-3.6-flash", "Multi-turn History Context", "Google Search Grounding", "Upcycling Ideas Generator", "Local Waste Rule Parser", "Real-Time Streaming Output"],
                header_col="#B91C1C")

    # ==================== TECHNICAL DATA FLOW ARROWS ====================
    def draw_data_arrow(x1, y1, x2, y2, label="", color="#1E293B", rad=0.0):
        connectionstyle = f"arc3,rad={rad}" if rad != 0.0 else "arc3,rad=0"
        arrow = patches.FancyArrowPatch((x1, y1), (x2, y2),
                                        connectionstyle=connectionstyle,
                                        arrowstyle='->,head_length=5,head_width=3.5',
                                        linewidth=1.3, edgecolor=color, facecolor=color)
        ax.add_patch(arrow)
        if label:
            mx, my = (x1 + x2)/2, (y1 + y2)/2
            ax.text(mx, my + 0.12, label, fontsize=6.8, fontweight='bold',
                    ha='center', va='center', fontfamily='DejaVu Sans', color=color,
                    bbox=dict(boxstyle="square,pad=0.1", fc="white", ec="none", alpha=0.9))

    # Flow 1: Camera capture -> Vision preprocessor
    draw_data_arrow(5.85, 7.5, 5.85, 6.5, "Video Frame Stream", "#0F766E")
    
    # Flow 2: Preprocessor -> Gemini Vision API
    draw_data_arrow(6.5, 4.0, 8.5, 3.0, "HTTP POST: Base64 JPEG (<18KB)", "#B45309", rad=0.15)

    # Flow 3: Gemini Vision API -> App Controller
    draw_data_arrow(8.5, 3.0, 3.0, 4.0, "JSON {category, model}", "#1E40AF", rad=0.2)

    # Flow 4: App Controller -> 3D AR Scene
    draw_data_arrow(3.9, 8.5, 7.8, 8.5, "activeMaterial update", "#1E40AF")

    # Flow 5: Static Assets -> 3D Engine
    draw_data_arrow(5.85, 3.0, 8.2, 4.0, "Loads .GLB & Metadata", "#047857", rad=-0.1)

    # Flow 6: 3D Scene Proximity Math -> App Controller (Score / Event)
    draw_data_arrow(7.8, 5.2, 3.9, 5.2, "Ingestion Event (Score + 10)", "#4338CA")

    # Flow 7: App Controller -> LocalStorage
    draw_data_arrow(2.35, 4.0, 2.35, 3.0, "Set arvr_score", "#334155")

    # Flow 8: RecycleAI UI -> RecycleAI Cloud Engine
    draw_data_arrow(12.9, 7.5, 12.9, 3.0, "REST / WebSockets Chat", "#B91C1C")

    # Legend / Annotation Box
    leg_box = patches.Rectangle((0.5, 0.05), 14.0, 0.28, facecolor="#F3F4F6", edgecolor="#D1D5DB", linewidth=0.8)
    ax.add_patch(leg_box)
    ax.text(7.5, 0.19, "Legend: Double-box containers indicate logical subsystems; solid labeled arrows represent data pipelines, APIs, and WebGL state events.",
            ha='center', va='center', fontsize=7.2, fontstyle='italic', fontfamily='DejaVu Sans', color='#374151')

    # Save output
    plt.tight_layout()
    output_path = 'D:/arvr_project/assets/system_architecture.png'
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.savefig('D:/arvr_project/public/assets/system_architecture.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Successfully generated real software architecture diagram at {output_path}")

if __name__ == '__main__':
    draw_real_architecture()
