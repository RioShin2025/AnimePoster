import os
import random
#from PIL import Image, ImageEnhance, ImageDraw, ImageFont
from PIL import Image, ImageEnhance, ImageDraw, ImageFont

def shorten_anime_name(anime_name):
    """Shorten the anime name to its initials if it exceeds 25 characters."""
    if len(anime_name) > 25:
        # initials = ''.join(word[0].upper() for word in anime_name.split())
        initials = anime_name[:25]
        return initials
    return anime_name

def draw_multicolor_text_with_underline(draw, position, text_parts, font, underline_color):
    x, y = position
    max_height = 0

    for word, color in text_parts:
        draw.text((x, y), word, font=font, fill=color)
        word_width = draw.textlength(word, font=font)  # Use textlength to get the width
        word_height = font.getbbox(word)[3]  # Get the height using getbbox
        max_height = max(max_height, word_height)
        x += word_width + 10  # Add space between words

    # Draw underline
    underline_y = y + max_height + 5  # Position the underline slightly below the text
    draw.line(
        (position[0], underline_y, x - 10, underline_y),  # Subtract extra space added at the end
        fill=underline_color,
        width=4,
    )

def draw_text_with_style(draw, position, text, font, text_color, outline_color, shadow_color):
    x, y = position

    # Draw shadow
    shadow_offset = 3
    draw.text((x + shadow_offset, y + shadow_offset), text, font=font, fill=shadow_color)

    # Draw outline (4 directions for thickness)
    outline_thickness = 2
    for dx in [-outline_thickness, outline_thickness]:
        for dy in [-outline_thickness, outline_thickness]:
            draw.text((x + dx, y + dy), text, font=font, fill=outline_color)

    # Draw main text
    draw.text((x, y), text, font=font, fill=text_color)

def draw_score_circle(draw, position, radius, percentage, fill_color, background_color, text_color, font):
    x, y = position
    bbox = [x - radius, y - radius, x + radius, y + radius]

    # Draw circle background (red for unfilled portion)
    draw.arc(bbox, start=0, end=360, fill=background_color, width=15)  # Thicker circle

    # Draw filled portion (green for the percentage)
    end_angle = int(360 * percentage / 100)  # Calculate end angle based on percentage
    draw.arc(bbox, start=0, end=end_angle, fill=fill_color, width=15)  # Thicker circle

    # Draw percentage text in the middle of the circle
    percentage_text = f"{int(percentage)}%"
    text_width = draw.textlength(percentage_text, font=font)
    text_height = font.getbbox(percentage_text)[3]
    draw.text((x - text_width // 2, y - text_height // 2), percentage_text, font=font, fill=text_color)

def create_styled_thumbnail(img_one_path, img_two_path, details, output_image_path):
    """ Create a styled thumbnail with title, details, and score circle """
    
    font_path = "Tools/FenomenSans-SCNSemiBold.ttf"

    # Ensure the output directory exists
    directory = os.path.dirname(output_image_path)
    if not os.path.exists(directory):
        os.makedirs(directory)

    # List of colors to randomly pick for the title
    random_colors = ["red", "yellow", "green"]

    # Split title into words and assign a random color to each word
    title_with_colors = [(word, random.choice(random_colors)) for word in details["Title"].split()]

    # Load images
    img1 = Image.open(img_one_path)
    img2 = Image.open(img_two_path)

    # Remove transparency from img2
    img2 = img2.convert("RGBA")
    img2_no_transparency = Image.new("RGBA", img2.size, (255, 255, 255, 255))
    img2_no_transparency.paste(img2, (0, 0), img2)

    # Resize images to cover 70% and 30% of the thumbnail width
    thumbnail_width = 1280
    img1_width = int(thumbnail_width * 0.7)
    img2_width = int(thumbnail_width * 0.3)
    height = 720
    img1 = img1.resize((img1_width, height), Image.Resampling.LANCZOS)
    img2_no_transparency = img2_no_transparency.resize((img2_width, height), Image.Resampling.LANCZOS)

    # Create a black transparent overlay for img1
    overlay = Image.new("RGBA", img1.size, (0, 0, 0, 150))  # Black with 150 alpha
    img1_with_overlay = Image.alpha_composite(img1.convert("RGBA"), overlay)

    # Create the thumbnail
    thumbnail = Image.new("RGB", (thumbnail_width, height), "black")  # Black background
    thumbnail.paste(img1_with_overlay.convert("RGB"), (0, 0))
    thumbnail.paste(img2_no_transparency.convert("RGB"), (img1_width, 0))

    # Add styled details in the middle-left of the thumbnail
    draw = ImageDraw.Draw(thumbnail)
    font_title = ImageFont.truetype(font_path, 60)
    font_text = ImageFont.truetype(font_path, 40)
    font_percentage = ImageFont.truetype(font_path, 30)  # Font for percentage inside the circle

    # Add the title with random colors for each word and underline
    draw_multicolor_text_with_underline(
        draw, (20, height // 4), title_with_colors, font_title, underline_color="yellow"
    )

    # Add other details with cyan keys and white values
    text_y = height // 4 + 120  # Adjusted to leave space for the underline
    circle_radius = 60  # Larger circle for the score

    # Ensure all values are strings when drawing
    for key, value in list(details.items())[1:]:
        value_str = str(value) 
        
        # Draw key in cyan
        draw_text_with_style(draw, (20, text_y), f"{key}: ", font_text, "cyan", "black", "black")
        
        # Draw value in white next to the key
        value_x = 20 + draw.textlength(f"{key}: ", font_text)
        
        draw_text_with_style(draw, (value_x, text_y), value_str, font_text, "white", "black", "black") # Add a score circle beside "Score"
        
        if key == "Score":
            try: v = float(value_str)
            except: v = float(2)
            
            score_percentage = float(v) * 10  # Convert score out of 10 to percentage
            circle_center_x = value_x + 140  # Just a small space to the right of the "Score" value
            circle_center_y = text_y - 30  # Center the circle vertically with the "Score" text
            
            draw_score_circle(
                draw,
                (circle_center_x, circle_center_y),
                circle_radius,
                score_percentage,
                fill_color="cyan",
                background_color="red",
                text_color="cyan",
                font=font_percentage,
            )
        
        text_y += 70  # Adjusted line spacing for larger circles 
    
    # Save the final image
    thumbnail.save(output_image_path)
    return output_image_path 


'''
def draw_text_with_outline(draw, text, position, font, outline_color, text_color):
    """Draw text with an outline effect."""
    # Draw outline
    x, y = position
    # Offset for outline
    offsets = [(-1, -1), (1, -1), (-1, 1), (1, 1)]
    for offset in offsets:
        draw.text((x + offset[0], y + offset[1]), text, fill=outline_color, font=font)

    # Draw main text
    draw.text(position, text, fill=text_color, font=font)

def make_thumbnali(background_path, logo_path, anime_name, other_info, output_path):
    """Create a banner image with the specified parameters."""
    # Ensure the output directory exists
    directory = os.path.dirname(output_path)
    if not os.path.exists(directory):
        os.makedirs(directory)

    banner_size = (1280, 720)
    banner = Image.new("RGB", banner_size, (255, 255, 255))  # White background

    # Load and adjust the background image
    if os.path.exists(background_path):
        background_image = Image.open(background_path)
        background_image = background_image.resize(banner_size, Image.LANCZOS)
        enhancer = ImageEnhance.Brightness(background_image)
        background_image = enhancer.enhance(0.9)
        banner.paste(background_image, (0, 0))
    else:
        raise FileNotFoundError(f"Background image file not found: {background_path}") 

    # Load and resize the logo
    if os.path.exists(logo_path):
        logo = Image.open(logo_path)
        logo_width = banner_size[0] // 3
        logo_height = banner_size[1]
        logo = logo.resize((logo_width, logo_height), Image.LANCZOS)
        banner.paste(logo, (banner_size[0] - logo_width, 0))
    else:
        raise FileNotFoundError(f"Logo file not found: {logo_path}")

    draw = ImageDraw.Draw(banner)
    # Tools/The Last Shuriken.ttf
    font_path = "Tools/The Last Shuriken.ttf"  # Replace with your font path

    if os.path.exists(font_path):
        anime_name_font = ImageFont.truetype(font_path, size=60)
        info_font = ImageFont.truetype(font_path, size=40)
    else:
        raise FileNotFoundError(f"Font file not found: {font_path}")

    shortened_anime_name = shorten_anime_name(anime_name)

    # Calculate text positions
    text_x_position = 20
    text_y_position = (banner_size[1] - (len([shortened_anime_name, other_info]) * 50)) // 2 - 20  # Center vertically and move up by 20 pixels

    # Draw text with outline
    draw_text_with_outline(draw, shortened_anime_name, (text_x_position, text_y_position), anime_name_font, (255, 0, 0), (255, 255, 255))  # Red outline, white text
    draw_text_with_outline(draw, other_info, (text_x_position, text_y_position + 150), info_font, (255, 0, 0), (255, 255, 255))  # Red outline, white text

    # Save the final banner image
    banner.save(output_path)
    return output_path '''
