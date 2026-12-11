import matplotlib.pyplot as plt
import matplotlib.patches as patches

def generate_clean_simple_architecture():
    # Clean, elegant IEEE standard block architecture diagram
    fig, ax = plt.subplots(figsize=(13, 7.5), dpi=300)
    fig.patch.set_facecolor('#FFFFFF')
    ax.set_facecolor('#FFFFFF')
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 8.5)
    ax.axis('off')

    # Title
    ax.text(6.5, 8.0, "Figure 1: SmartRecycle AR System Architecture", 
            ha='center', va='center', fontsize=13, fontweight='bold', color='#0F172A', fontfamily='sans-serif')

    # Draw Block helper
    def draw_clean_block(x, y, w, h, title, subtitle="", tag="", fill_color="#F8FAFC", border_color="#334155"):
        box = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03,rounding_size=0.1",
                                     edgecolor=border_color, facecolor=fill_color, linewidth=1.5)
        ax.add_patch(box)
        
        # Title
        ax.text(x + w/2, y + h * 0.62, title, ha='center', va='center',
                fontsize=10, fontweight='bold', color='#0F172A', fontfamily='sans-serif')
        
        # Subtitle
        if subtitle:
            ax.text(x + w/2, y + h * 0.32, subtitle, ha='center', va='center',
                fontsize=8, color='#475569', fontfamily='sans-serif')
                
        # Tag badge
        if tag:
            badge = patches.FancyBboxPatch((x + 0.15, y + h - 0.28), 1.6, 0.22, 
                                           boxstyle="round,pad=0.02,rounding_size=0.04",
                                           edgecolor="none", facecolor=border_color)
            ax.add_patch(badge)
            ax.text(x + 0.95, y + h - 0.17, tag, ha='center', va='center',
                    fontsize=6.5, fontweight='bold', color='white', fontfamily='sans-serif')

    # Simple arrow helper
    def draw_arrow(x1, y1, x2, y2, label="", color="#1E293B"):
        arrow = patches.FancyArrowPatch((x1, y1), (x2, y2),
                                        arrowstyle='->,head_length=6,head_width=4',
                                        linewidth=1.6, edgecolor=color, facecolor=color)
        ax.add_patch(arrow)
        if label:
            mx, my = (x1 + x2)/2, (y1 + y2)/2
            ax.text(mx, my + 0.16, label, fontsize=7.5, fontweight='bold',
                    ha='center', va='center', color=color, fontfamily='sans-serif',
                    bbox=dict(boxstyle="square,pad=0.12", fc="white", ec="none", alpha=0.9))

    # --- TOP ROW: INPUT & AI INFERENCE PIPELINE ---
    # 1. Camera Input
    draw_clean_block(0.8, 5.8, 3.2, 1.4, 
                     "Mobile Device Camera", 
                     "Real-time video stream (WebRTC)", 
                     "INPUT TIER", 
                     "#EFF6FF", "#2563EB")

    # 2. Preprocessing & Compression
    draw_clean_block(4.9, 5.8, 3.2, 1.4, 
                     "Image Preprocessor", 
                     "Off-screen Canvas (256px, Q=0.15)", 
                     "CLIENT CORE", 
                     "#EFF6FF", "#2563EB")

    # 3. Cloud Multimodal AI
    draw_clean_block(9.0, 5.8, 3.2, 1.4, 
                     "Gemini 3.6 Flash AI", 
                     "Zero-Shot Material Classification", 
                     "CLOUD AI", 
                     "#FAF5FF", "#7C3AED")

    # Connect top row
    draw_arrow(4.0, 6.5, 4.9, 6.5, "Video Frame", "#2563EB")
    draw_arrow(8.1, 6.5, 9.0, 6.5, "JPEG Base64 (<18KB)", "#7C3AED")

    # --- MIDDLE ROW: CENTRAL APPLICATION CONTROLLER ---
    draw_clean_block(3.5, 3.4, 6.0, 1.4, 
                     "Central Application Controller (App.jsx)", 
                     "State Management, Scoring, Routing & Telemetry", 
                     "CORE LOGIC", 
                     "#F1F5F9", "#0F172A")

    # Arrow from Cloud AI down to Central Controller
    # Custom angled arrow from Gemini to App.jsx
    arrow_ai_down = patches.FancyArrowPatch((10.6, 5.8), (7.5, 4.8),
                                           connectionstyle="arc3,rad=-0.15",
                                           arrowstyle='->,head_length=6,head_width=4',
                                           linewidth=1.6, edgecolor="#7C3AED", facecolor="#7C3AED")
    ax.add_patch(arrow_ai_down)
    ax.text(9.7, 5.0, "JSON Result {category}", fontsize=7.5, fontweight='bold', color="#7C3AED",
            bbox=dict(boxstyle="square,pad=0.1", fc="white", ec="none", alpha=0.9))

    # --- BOTTOM ROW: INTERACTION, COGNITION & GUIDANCE ---
    # 5. 3D AR Scene
    draw_clean_block(0.8, 0.8, 3.4, 1.5, 
                     "3D Spatial AR Scene", 
                     "Three.js / React Three Fiber\nDrag-and-Drop & Bin Collision", 
                     "XR ENGINE", 
                     "#F0FDFA", "#0D9488")

    # 6. Mayer's SOI Pedagogy & Quiz
    draw_clean_block(4.8, 0.8, 3.4, 1.5, 
                     "Cognitive Learning Core", 
                     "Mayer's SOI Model\nSelect -> Organize -> Integrate", 
                     "PEDAGOGY", 
                     "#ECFDF5", "#059669")

    # 7. RecycleAI Assistant
    draw_clean_block(8.8, 0.8, 3.4, 1.5, 
                     "RecycleAI Assistant", 
                     "Interactive Chatbot\nUpcycling & Disposal Rules", 
                     "CONVERSATION", 
                     "#FFFBEB", "#D97706")

    # Connect Central Controller to Bottom 3 Modules
    arrow_to_xr = patches.FancyArrowPatch((4.5, 3.4), (2.5, 2.3),
                                          arrowstyle='->,head_length=6,head_width=4',
                                          linewidth=1.6, edgecolor="#0D9488", facecolor="#0D9488")
    ax.add_patch(arrow_to_xr)
    ax.text(3.0, 2.8, "3D Model State", fontsize=7.5, fontweight='bold', color="#0D9488",
            bbox=dict(boxstyle="square,pad=0.1", fc="white", ec="none", alpha=0.9))

    arrow_to_soi = patches.FancyArrowPatch((6.5, 3.4), (6.5, 2.3),
                                           arrowstyle='->,head_length=6,head_width=4',
                                           linewidth=1.6, edgecolor="#059669", facecolor="#059669")
    ax.add_patch(arrow_to_soi)
    ax.text(6.5, 2.85, "Learning Loops", fontsize=7.5, fontweight='bold', color="#059669", ha='center',
            bbox=dict(boxstyle="square,pad=0.1", fc="white", ec="none", alpha=0.9))

    arrow_to_chat = patches.FancyArrowPatch((8.5, 3.4), (10.5, 2.3),
                                            arrowstyle='->,head_length=6,head_width=4',
                                            linewidth=1.6, edgecolor="#D97706", facecolor="#D97706")
    ax.add_patch(arrow_to_chat)
    ax.text(10.0, 2.8, "User Queries", fontsize=7.5, fontweight='bold', color="#D97706",
            bbox=dict(boxstyle="square,pad=0.1", fc="white", ec="none", alpha=0.9))

    plt.tight_layout()
    output_path = 'D:/arvr_project/assets/system_architecture.png'
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.savefig('D:/arvr_project/public/assets/system_architecture.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Simple, clean architecture diagram generated successfully.")

if __name__ == '__main__':
    generate_clean_simple_architecture()
