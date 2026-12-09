import os
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

# Create public and public/icons directories if not exist
os.makedirs("public/icons", exist_ok=True)

def create_gradient_canvas(width, height, start_color, end_color):
    """Generates a smooth linear diagonal gradient canvas."""
    base = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    for y in range(height):
        for x in range(width):
            p = (x + y) / (width + height)
            r = int(start_color[0] + (end_color[0] - start_color[0]) * p)
            g = int(start_color[1] + (end_color[1] - start_color[1]) * p)
            b = int(start_color[2] + (end_color[2] - start_color[2]) * p)
            a = 255 if len(start_color) < 4 else int(start_color[3] + (end_color[3] - start_color[3]) * p)
            base.putpixel((x, y), (r, g, b, a))
    return base

def draw_squircle_logo(size=512):
    """Creates a high-res squircle logo with gradient and stylized geometric V symbol."""
    # Scale 2x for crisp antialiasing
    scale = 2
    s = size * scale
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # Background squircle radius
    radius = int(s * 0.22)
    
    # Gradient background: Indigo (#4F46E5) to Purple (#7C3AED) to Deep Purple (#4338CA)
    # Draw rounded rect
    margin = int(s * 0.04)
    rect = [margin, margin, s - margin, s - margin]
    
    # Draw gradient fill using mask
    grad = Image.new("RGBA", (s, s), (0,0,0,0))
    g_draw = ImageDraw.Draw(grad)
    for y in range(s):
        p = y / s
        r = int(79 + (124 - 79) * p)
        g = int(70 + (58 - 70) * p)
        b = int(229 + (237 - 229) * p)
        g_draw.line([(0, y), (s, y)], fill=(r, g, b, 255))
        
    mask = Image.new("L", (s, s), 0)
    m_draw = ImageDraw.Draw(mask)
    m_draw.rounded_rectangle(rect, radius=radius, fill=255)
    
    img.paste(grad, (0, 0), mask)
    draw = ImageDraw.Draw(img)
    
    # Draw stylized geometric "V" symbol with heart / handshake wings
    # Points for modern V
    stroke_w = int(s * 0.08)
    
    # Left stroke of V
    p1 = (s * 0.28, s * 0.30)
    p2 = (s * 0.50, s * 0.72)
    p3 = (s * 0.72, s * 0.30)
    
    # Draw glowing subtle backdrop for emblem
    glow_mask = Image.new("L", (s, s), 0)
    glow_draw = ImageDraw.Draw(glow_mask)
    glow_draw.line([p1, p2, p3], fill=200, width=stroke_w + int(s * 0.04), joint="round")
    glow_blur = Image.new("RGBA", (s, s), (255, 255, 255, 0))
    glow_blur.paste((255, 255, 255, 120), (0, 0), glow_mask)
    glow_blur = glow_blur.filter(ImageFilter.GaussianBlur(radius=int(s * 0.03)))
    img.paste(glow_blur, (0, 0), glow_blur)

    # Draw main crisp white V symbol
    draw.line([p1, p2, p3], fill=(255, 255, 255, 255), width=stroke_w, joint="round")
    
    # Draw glowing accent dot at top right
    dot_r = int(s * 0.05)
    dot_center = (s * 0.72, s * 0.30)
    draw.ellipse([dot_center[0] - dot_r, dot_center[1] - dot_r, dot_center[0] + dot_r, dot_center[1] + dot_r], fill=(167, 139, 250, 255))
    
    # Resize back with High Quality LANCZOS filter
    final_img = img.resize((size, size), Image.LANCZOS)
    return final_img

def generate_all_icons():
    # 1. 512x512 PWA Icon
    icon_512 = draw_squircle_logo(512)
    icon_512.save("public/icons/icon-512x512.png", "PNG")
    print("Created public/icons/icon-512x512.png")

    # 2. 192x192 PWA Icon
    icon_192 = draw_squircle_logo(192)
    icon_192.save("public/icons/icon-192x192.png", "PNG")
    print("Created public/icons/icon-192x192.png")

    # 3. Apple Touch Icon (180x180)
    icon_180 = draw_squircle_logo(180)
    icon_180.save("public/apple-icon.png", "PNG")
    print("Created public/apple-icon.png")

    # 4. Favicon (32x32 PNG and ICO)
    icon_32 = draw_squircle_logo(32)
    icon_32.save("public/favicon.png", "PNG")
    
    # Save multi-resolution ICO
    icon_16 = draw_squircle_logo(16)
    icon_48 = draw_squircle_logo(48)
    icon_32.save("public/favicon.ico", format="ICO", sizes=[(16,16), (32,32), (48,48)])
    print("Created public/favicon.ico & public/favicon.png")

def generate_og_image():
    """Generates a premium 1200x630 Open Graph Image for social sharing."""
    w, h = 1200, 630
    
    # Dark luxury background (#030712)
    img = Image.new("RGB", (w, h), (3, 7, 18))
    draw = ImageDraw.Draw(img)

    # Ambient Gradient Orbs
    # Indigo orb top-left
    orb1 = Image.new("RGBA", (w, h), (0,0,0,0))
    odraw1 = ImageDraw.Draw(orb1)
    odraw1.ellipse([-100, -100, 600, 600], fill=(79, 70, 229, 60))
    orb1 = orb1.filter(ImageFilter.GaussianBlur(120))
    img.paste(orb1, (0, 0), orb1)

    # Purple orb bottom-right
    orb2 = Image.new("RGBA", (w, h), (0,0,0,0))
    odraw2 = ImageDraw.Draw(orb2)
    odraw2.ellipse([700, 200, 1300, 800], fill=(124, 58, 237, 50))
    orb2 = orb2.filter(ImageFilter.GaussianBlur(140))
    img.paste(orb2, (0, 0), orb2)

    draw = ImageDraw.Draw(img)

    # Draw grid overlay lines
    grid_color = (255, 255, 255, 10)
    grid_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(grid_img)
    for x in range(0, w, 48):
        gdraw.line([(x, 0), (x, h)], fill=(255, 255, 255, 12))
    for y in range(0, h, 48):
        gdraw.line([(0, y), (w, y)], fill=(255, 255, 255, 12))
    img.paste(grid_img, (0, 0), grid_img)
    draw = ImageDraw.Draw(img)

    # Load system font or default font
    try:
        font_title = ImageFont.truetype("arial.ttf", 54)
        font_sub = ImageFont.truetype("arial.ttf", 24)
        font_badge = ImageFont.truetype("arial.ttf", 16)
        font_logo = ImageFont.truetype("arialbd.ttf", 36)
    except:
        font_title = font_sub = font_badge = font_logo = ImageFont.load_default()

    # Draw Brand Logo Icon & Text (Top Left)
    logo_sq = draw_squircle_logo(64)
    img.paste(logo_sq, (80, 70), logo_sq)
    
    draw.text((160, 75), "Voluntra", fill=(255, 255, 255), font=font_logo)
    draw.text((160, 115), "AI PLATFORM", fill=(165, 180, 252), font=font_badge)

    # Pill Badge: "NEXT-GEN VOLUNTEER ECOSYSTEM"
    badge_rect = [80, 180, 420, 216]
    badge_overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    bdraw = ImageDraw.Draw(badge_overlay)
    bdraw.rounded_rectangle(badge_rect, radius=18, fill=(79, 70, 229, 50), outline=(129, 140, 248, 100), width=1)
    img.paste(badge_overlay, (0, 0), badge_overlay)
    draw = ImageDraw.Draw(img)
    draw.text((100, 190), "✦  NEXT-GEN VOLUNTEER ECOSYSTEM", fill=(199, 210, 254), font=font_badge)

    # Main Headline Text
    draw.text((80, 240), "AI-Powered Volunteer", fill=(255, 255, 255), font=font_title)
    draw.text((80, 305), "Management Platform", fill=(165, 180, 252), font=font_title)

    # Subheading Text
    draw.text((80, 390), "Smart AI Matching  •  Digital QR ID Cards  •  Verified PDF Certificates", fill=(148, 163, 184), font=font_sub)

    # Draw Glassmorphic Dashboard Mockup Card (Right Side)
    card_rect = [720, 140, 1120, 520]
    glass_card = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cdraw = ImageDraw.Draw(glass_card)
    cdraw.rounded_rectangle(card_rect, radius=24, fill=(15, 23, 42, 220), outline=(255, 255, 255, 35), width=1)
    
    # Mock Header in Card
    cdraw.rectangle([720, 140, 1120, 190], fill=(30, 41, 59, 180))
    cdraw.ellipse([740, 160, 752, 172], fill=(248, 113, 113))
    cdraw.ellipse([760, 160, 772, 172], fill=(251, 191, 36))
    cdraw.ellipse([780, 160, 792, 172], fill=(52, 211, 153))
    
    img.paste(glass_card, (0, 0), glass_card)
    draw = ImageDraw.Draw(img)
    
    draw.text((810, 158), "Voluntra Command Suite", fill=(148, 163, 184), font=font_badge)

    # Mock Stats Inside Card
    # Stat 1
    draw.rectangle([745, 210, 1095, 290], fill=(30, 41, 59, 200), outline=(71, 85, 105), width=1)
    draw.text((765, 225), "Active Volunteers", fill=(148, 163, 184), font=font_badge)
    draw.text((765, 248), "12,840", fill=(255, 255, 255), font=font_sub)
    draw.text((1000, 250), "+18%", fill=(52, 211, 153), font=font_badge)

    # Stat 2
    draw.rectangle([745, 310, 1095, 390], fill=(30, 41, 59, 200), outline=(71, 85, 105), width=1)
    draw.text((765, 325), "AI Match Precision", fill=(148, 163, 184), font=font_badge)
    draw.text((765, 348), "98.4%", fill=(165, 180, 252), font=font_sub)
    draw.text((990, 350), "ACTIVE", fill=(165, 180, 252), font=font_badge)

    # Stat 3
    draw.rectangle([745, 410, 1095, 490], fill=(30, 41, 59, 200), outline=(71, 85, 105), width=1)
    draw.text((765, 425), "PDF Certificates Issued", fill=(148, 163, 184), font=font_badge)
    draw.text((765, 448), "8,520", fill=(255, 255, 255), font=font_sub)
    draw.text((980, 450), "VERIFIED", fill=(52, 211, 153), font=font_badge)

    # Bottom Gradient Accent Line
    draw.rectangle([0, h - 6, w, h], fill=(99, 102, 241))

    # Save as high quality JPEG
    img.convert("RGB").save("public/og-image.jpg", "JPEG", quality=95)
    print("Created public/og-image.jpg")

if __name__ == "__main__":
    generate_all_icons()
    generate_og_image()
