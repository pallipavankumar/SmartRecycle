import matplotlib.pyplot as plt
import matplotlib.patches as patches
from PIL import Image
import os

def create_architecture_diagram():
    fig, ax = plt.subplots(figsize=(14, 10), dpi=300)
    ax.set_facecolor('#F8FAFC')
    fig.patch.set_facecolor('#F8FAFC')

    # Remove axis ticks
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 10)
    ax.axis('off')

    # Title Banner
    title_box = patches.FancyBboxPatch(
        (0.5, 9.1), 13, 0.7,
        boxstyle="round,pad=0.1,rounding_size=0.15",
        edgecolor="#1E3A8A", facecolor="#1E293B", linewidth=1.5
    )
    ax.add_patch(title_box)
    ax.text(7, 9.45, "SMARTRECYCLE AR: SYSTEM ARCHITECTURE & DATA FLOW", 
            ha='center', va='center', color='white', fontsize=14, fontweight='bold', fontfamily='sans-serif')

    # Helper function for drawing component boxes
    def draw_box(x, y, w, h, title, items, header_bg, body_bg="#FFFFFF", border="#CBD5E1"):
        # Header box
        h_box = patches.FancyBboxPatch((x, y + h - 0.45), w, 0.45,
                                      boxstyle="round,pad=0.04,rounding_size=0.08",
                                      edgecolor=border, facecolor=header_bg, linewidth=1.2)
        ax.add_patch(h_box)
        ax.text(x + w/2, y + h - 0.22, title, ha='center', va='center',
                color='white', fontsize=9.5, fontweight='bold', fontfamily='sans-serif')
        
        # Body box
        b_box = patches.FancyBboxPatch((x, y), w, h - 0.45,
                                      boxstyle="round,pad=0.04,rounding_size=0.08",
                                      edgecolor=border, facecolor=body_bg, linewidth=1.2)
        ax.add_patch(b_box)
        
        # Items text
        line_y = y + h - 0.75
        for it in items:
            ax.text(x + 0.2, line_y, f"• {it}", ha='left', va='center',
                    color='#334155', fontsize=8.2, fontfamily='sans-serif')
            line_y -= 0.32

    # LAYER 1: CLIENT TIER (TOP)
    # Box 1.1: Mobile Client Device
    draw_box(0.8, 6.7, 5.8, 2.0, "CLIENT TIER: PERCEPTION & INPUT", 
             ["Capacitor 8.5 Hybrid Android Runtime / WebXR",
              "Live Camera Stream (navigator.mediaDevices)",
              "Multi-Touch Gestures (Drag, Rotate, Pinch-Zoom)",
              "Audio-Visual Feedback & Haptics Engine"],
             header_bg="#0284C7", body_bg="#F0F9FF", border="#0284C7")

    # Box 1.2: 3D AR Spatial Simulation
    draw_box(7.4, 6.7, 5.8, 2.0, "SPATIAL 3D ENGINE (THREE.JS / R3F)", 
             ["React Three Fiber & @react-three/drei Viewport",
              "3D GLTF Model Assets (PET, Cans, Organic, Glass)",
              "Target Bin Proximity & Collision: ||p_item - p_bin|| <= delta",
              "Physics Animation Springs (@react-spring/three)"],
             header_bg="#0D9488", body_bg="#F0FDFA", border="#0D9488")

    # LAYER 2: INTERMEDIATE ENGINE & CLOUD INFERENCE (MIDDLE)
    # Box 2.1: Preprocessing & Frame Compression
    draw_box(0.8, 3.9, 5.8, 2.2, "CLIENT VISION PREPROCESSING", 
             ["Off-Screen HTML5 Canvas Frame Capture",
              "Dynamic Downscaling to Max Width = 256 px",
              "Lossy JPEG Encoding (Quality Q = 0.15)",
              "Ultra-Lightweight Base64 Payload (< 18 KB)",
              "30-Second Abort Controller Timeout Protection"],
             header_bg="#2563EB", body_bg="#EFF6FF", border="#2563EB")

    # Box 2.2: Cloud Multimodal AI Intelligence
    draw_box(7.4, 3.9, 5.8, 2.2, "CLOUD MULTIMODAL AI PIPELINE", 
             ["Google Gemini 3.6 Flash Multimodal Foundation Model",
              "Zero-Shot Material Classification (5 Categories)",
              "Structured JSON Schema Response Parsing",
              "RecycleAI Assistant: Real-time Sustainability Chat",
              "Google Search Grounding for Local Disposal Policies"],
             header_bg="#7C3AED", body_bg="#FAF5FF", border="#7C3AED")

    # LAYER 3: PEDAGOGICAL & PERSISTENCE LAYER (BOTTOM)
    # Box 3.1: Mayer's SOI Cognitive Learning Core
    draw_box(0.8, 0.7, 5.8, 2.6, "MAYER'S S-O-I COGNITIVE PEDAGOGY", 
             ["1. SELECTING: Highlighting visual cues & resin codes",
              "2. ORGANIZING: Spatial drag-and-drop into 5 colored bins",
              "3. INTEGRATING: Dynamic Reduce / Reuse / Upcycle tips",
              "Prevents Cognitive Load via Dual-Channel Scaffolding",
              "Continuous Visual & Auditory Positive Reinforcement",
              "Social-Emotional Collaboration (SEL) Tracking"],
             header_bg="#059669", body_bg="#ECFDF5", border="#059669")

    # Box 3.2: Analytics, Evaluation & State Persistence
    draw_box(7.4, 0.7, 5.8, 2.6, "EVALUATION & DATA PERSISTENCE", 
             ["Pretest / Posttest Assessment Engine (Picture Cards)",
              "Gamified Scoring, Streak Counters & Badges",
              "Local Persistence (localStorage / IndexedDB)",
              "Time-to-Solution & Accuracy Telemetry",
              "Material Knowledge Database (JSON Registry)",
              "Native Capacitor Hardware Back-Button Routing"],
             header_bg="#D97706", body_bg="#FFFBEB", border="#D97706")

    # Connective Arrows
    arrow_style = dict(arrowstyle="->,head_length=0.4,head_width=0.3", lw=2, color="#475569")
    
    # 1. Camera to Preprocessing (Vertical down)
    ax.annotate("", xy=(3.7, 6.1), xytext=(3.7, 6.7), arrowprops=arrow_style)
    ax.text(3.9, 6.4, "Raw Video Frames", fontsize=7.5, color="#475569", fontweight='bold')

    # 2. Preprocessing to Cloud AI (Horizontal right)
    ax.annotate("", xy=(7.4, 5.0), xytext=(6.6, 5.0), arrowprops=arrow_style)
    ax.text(7.0, 5.15, "Base64 (<18KB)", ha='center', fontsize=7.5, color="#1D4ED8", fontweight='bold')

    # 3. Cloud AI to 3D Engine (Vertical up)
    ax.annotate("", xy=(10.3, 6.7), xytext=(10.3, 6.1), arrowprops=arrow_style)
    ax.text(10.5, 6.4, "Category & 3D Model Mapping", fontsize=7.5, color="#6D28D9", fontweight='bold')

    # 4. 3D Engine to SOI Cognitive Layer (Diagonal / Down)
    ax.annotate("", xy=(3.7, 3.3), xytext=(3.7, 3.9), arrowprops=arrow_style)
    ax.text(3.9, 3.6, "Spatial Interaction Events", fontsize=7.5, color="#047857", fontweight='bold')

    # 5. Cloud AI & SOI to Analytics (Down right)
    ax.annotate("", xy=(10.3, 3.3), xytext=(10.3, 3.9), arrowprops=arrow_style)
    ax.text(10.5, 3.6, "AI Tips & Learning Scores", fontsize=7.5, color="#B45309", fontweight='bold')

    # 6. Bi-directional link between SOI and Analytics
    ax.annotate("", xy=(7.4, 2.0), xytext=(6.6, 2.0), arrowprops=arrow_style)
    ax.text(7.0, 2.15, "Score Sync", ha='center', fontsize=7.5, color="#334155", fontweight='bold')

    # Save to disk
    os.makedirs('D:/arvr_project/assets', exist_ok=True)
    os.makedirs('D:/arvr_project/public/assets', exist_ok=True)
    plt.tight_layout()
    plt.savefig('D:/arvr_project/assets/system_architecture.png', dpi=300, bbox_inches='tight')
    plt.savefig('D:/arvr_project/public/assets/system_architecture.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Successfully generated D:/arvr_project/assets/system_architecture.png")

if __name__ == '__main__':
    create_architecture_diagram()
