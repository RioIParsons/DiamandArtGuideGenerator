import cv2
import numpy as np
from sklearn.cluster import KMeans
from pathlib import Path
# import pandas as pd

FONT = cv2.FONT_HERSHEY_SIMPLEX

def get_guide(og_image, n_pixels_total, n_colors, remove_background = False, pixelated_background = False, add_grids = True):

    # og_image = load_and_fmt_image(filepath)
    aspect_ratio = og_image.shape[1] / og_image.shape[0]  # width / height
    # if n_pixels_wide is None and n_pixels_tall is None:
    n_pixels_wide = int(np.sqrt(n_pixels_total * aspect_ratio))
    n_pixels_tall = int(n_pixels_total / n_pixels_wide)
    # elif n_pixels_wide is None:
    #     n_pixels_wide = int(n_pixels_tall * aspect_ratio)
    # elif n_pixels_tall is None:
    #     n_pixels_tall = int(n_pixels_wide / aspect_ratio)

    print(f"Resizing image to {n_pixels_wide} pixels wide and {n_pixels_tall} pixels tall. Original image shape: {og_image.shape}, num drills total: {n_pixels_total}, aspect ratio: {aspect_ratio:.2f}")
    image = downsample_image(og_image, n_pixels_wide, n_pixels_tall)
    
    image, color_inds, colors, label_colors = downsample_colors(image, n_colors=n_colors)
    if pixelated_background:
        g_img = make_guide_img(image, color_inds, n_pixels_wide, n_pixels_tall, label_colors = label_colors, remove_background=remove_background, add_grids=add_grids)
    else:
        g_img = make_guide_img(og_image, color_inds, n_pixels_wide, n_pixels_tall, label_colors = label_colors, remove_background=remove_background, add_grids=add_grids)

    c_guide = make_color_guide(colors, label_colors)
    img = make_final_img(g_img, c_guide, n_pixels_wide, n_pixels_tall)
    
    instr = get_instructions(n_pixels_wide, n_pixels_tall, colors, color_inds)
    
    return img, instr

def make_guide_img(image, colors, n_pixels_wide, n_pixels_tall, label_colors, remove_background=True, add_grids=True):

    expansion_num = 50  # Number of times to expand each pixel for visualization
    expanded_image = cv2.resize(image, (n_pixels_wide * expansion_num, n_pixels_tall * expansion_num), interpolation=cv2.INTER_NEAREST)
    expanded_image = expanded_image.astype(np.uint8)
    if remove_background:
        expanded_image[:] = 255  # Set to white background
        label_colors = [[0, 0, 0] for _ in label_colors]  # Set label colors to black for visibility
    c_inds = np.unique(colors)
    # c_guide = np.zeros((n_pixels_tall, n_pixels_wide), dtype=int)
    # fig, axs = plt.subplots(5, 5, figsize=(8, 8))
    # axs = axs.flatten()
    
    font_scale = 1
    thickness = 1

    for i, c in enumerate(c_inds):
        inds = np.where(colors == c)
        text = str(c+1)
        # Compute once
        (text_width, text_height), baseline = cv2.getTextSize(
            text,
            FONT,
            font_scale,
            thickness
        )

        # Offset inside a single expanded pixel block
        x_offset = (expansion_num - text_width) // 2
        y_offset = (expansion_num + text_height) // 2  # baseline correction
        label_c = label_colors[c]
        for j, ind in enumerate(zip(inds[0], inds[1])):

            # try: 
            x = ind[1]*expansion_num + x_offset
            y = ind[0]*expansion_num + y_offset
            cv2.putText(expanded_image, text, (x, y), FONT, font_scale, label_c, thickness)

                # if j == 0:
                #     axs[i].imshow(expanded_image[ind[0]*expansion_num:(ind[0]+1)*expansion_num, ind[1]*expansion_num:(ind[1]+1)*expansion_num])
                #     axs[i].set_title(f"Color {c}")
                
            # except:
            #     fig, axs = plt.subplots(1, 1, figsize=(8, 8))
            #     axs.imshow(expanded_image)
            #     axs.set_title("Guide Image")
            #     print(f"Error placing text for color {c} at index {ind}.")

    if add_grids:
        expanded_image = add_grids_to_image(expanded_image, expansion_num)

    return expanded_image

def make_color_guide(colors, label_colors):
    # fig, axs = plt.subplots(5, 5, figsize=(8, 8))
    # axs = axs.flatten()
    c_inds = np.arange(colors.shape[0])
    c_inds = c_inds +1  # Start color indices from 1 for better visualization

    n_pixels_wide = 100
    c_guide = np.empty((len(c_inds)*n_pixels_wide, n_pixels_wide, 3), dtype=np.uint8)
    
    font_scale = 2
    thickness = 1

    for i, c in enumerate(c_inds):
        y_start = i * 100
        y_end = (i + 1) * 100
        block = c_guide[y_start:y_end, :, :]
        text = str(c)
        (text_width, text_height), baseline = cv2.getTextSize(
            text,
            FONT,
            font_scale,
            thickness
        )

        # Offset inside a single expanded pixel block
        x= (n_pixels_wide - text_width) // 2
        y = (n_pixels_wide + text_height) // 2  # baseline correction
        block[:] = colors[i]
        cv2.putText(block, text, (x, y), FONT, font_scale, label_colors[i], thickness)

    # fig, axs = plt.subplots(1, 1, figsize=(8, 8))
    # axs.imshow(c_guide)
    # axs.axis('off')  # Hide axes for better visualization
    # axs.set_title("Color Guide")
    # plt.tight_layout()
    return c_guide

def make_final_img(expanded_image, c_guide, n_pixels_wide, n_pixels_tall):
    
    margin_pixels = int(expanded_image.shape[1] *.1)  # 5% of the width as margin
    
    assert margin_pixels > c_guide.shape[1]
    final_image = np.empty((expanded_image.shape[0]+margin_pixels*2, expanded_image.shape[1] + margin_pixels*2, 3), dtype=np.uint8)
    final_image[:] = 255  # White background
    final_image[margin_pixels:margin_pixels+expanded_image.shape[0], margin_pixels:margin_pixels+expanded_image.shape[1], :] = expanded_image
    
    new_c_guide_w = int(margin_pixels *.2)
    new_c_guide_h = int(c_guide.shape[0] * (new_c_guide_w / c_guide.shape[1]))
    c_guide = cv2.resize(c_guide, (new_c_guide_w, new_c_guide_h), interpolation=cv2.INTER_AREA)
    
    
    c_guide_start = margin_pixels//2 - c_guide.shape[1]//2
    final_image[-c_guide.shape[0]-margin_pixels:-margin_pixels, c_guide_start:c_guide_start+c_guide.shape[1], :] = c_guide
    
    flipped_c_guide = c_guide[::-1, ::-1]
    final_image[margin_pixels:margin_pixels+flipped_c_guide.shape[0], -c_guide_start-flipped_c_guide.shape[1]:-c_guide_start, :] = flipped_c_guide

    # fig, axs = plt.subplots(1, 1, figsize=(8, 8))
    # axs.imshow(final_image)
    
    final_image[:, 0, :] = 0  # Left border
    final_image[:, -1, :] = 0  # Right border
    final_image[0, :, :] = 0  # Top border
    final_image[-1, :, :] = 0  # Bottom border
    # axs.set_title("Guide Image with Color Indices")
    # axs.axis('off')  # Hide axes for better visualization
    # plt.tight_layout()
    # plt.savefig("guide_image.png", dpi=1000)  # Save the guide image to a file
    
    # axs.axis('on')
    
    return final_image

def add_grids_to_image(image, expansion_num):
    grid_color = (50, 50, 50)  # dark gray (BGR)
    grid_thickness = 1

    height, width = image.shape[:2]

    # Vertical lines
    for x in range(0, width, expansion_num):
        cv2.line(
            image,
            (x, 0),
            (x, height),
            grid_color,
            grid_thickness
        )

    # Horizontal lines
    for y in range(0, height, expansion_num):
        cv2.line(
            image,
            (0, y),
            (width, y),
            grid_color,
            grid_thickness
        )
        
    return image

def load_and_fmt_image(filepath):
    # Load the image from the specified file path
    assert(Path(filepath).exists()), f"File {filepath} does not exist."
    image = cv2.imread(filepath)

    # Convert the image from BGR to RGB format
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    
    # fig, axs = plt.subplots(1, 1, figsize=(8, 8))
    # axs.imshow(image)
    # axs.set_title("Original Image")
    print("Original image shape:", image.shape)

    return image

def downsample_image(image, n_pixels_wide, n_pixels_tall):
    # Resize the image to the specified dimensions
    downsampled_image = cv2.resize(image, (n_pixels_wide, n_pixels_tall), interpolation=cv2.INTER_AREA)
    
    # fig, axs = plt.subplots(1, 1, figsize=(8, 8))
    # axs.imshow(downsampled_image)
    # axs.set_title("Downsampled Image")
    print("Downsampled image shape:", downsampled_image.shape)
    return downsampled_image

def downsample_colors(image, n_colors):
    # Reshape the image to a 2D array of pixels
    
    og_shape = image.shape
    pixels = image.reshape(-1, 3)
    
    print(f"Pixels shape: {pixels.shape}")
    print(f"Original number of colors: {len(np.unique(pixels, axis=0))}")

    # Use k-means clustering to reduce the number of colors
    kmeans = KMeans(n_clusters=n_colors)
    kmeans.fit(pixels)
    
    # Get the cluster centers (the new colors)
    new_colors = kmeans.cluster_centers_.astype(int)
    
    # Map each pixel to the nearest cluster center
    labels = kmeans.labels_
    downsampled_image = new_colors[labels].reshape(image.shape)
    
    # fig, axs = plt.subplots(1, 1, figsize=(8, 8))
    # axs.imshow(downsampled_image)
    # axs.set_title("Color Downsampled Image")
    print("Color Downsampled image shape:", downsampled_image.shape)
    
    labels = labels.reshape(og_shape[0], og_shape[1])
    
    label_colors = [[255, 255, 255] if luminance(color) < 128 else [0, 0, 0] for color in new_colors]

    return downsampled_image, labels, new_colors, label_colors

def get_instructions(n_pixels_wide, n_pixels_tall, colors, color_inds):
    # print("\nInstructions:")
    
    d_size = 3 # mm

    rows = []
    for i, color in enumerate(colors):
        num_drills = int(np.sum(color_inds == i))
        rgb = tuple(int(x) for x in color)[::-1]
        hex_color = f"#{color[2]:02x}{color[1]:02x}{color[0]:02x}"
        rows.append([f"{i+1}", num_drills, rgb, hex_color])
    instr = {
        'instructions': [f"Total drills: {n_pixels_wide * n_pixels_tall} ({n_pixels_wide} columns x {n_pixels_tall} rows)", 
                 f"Size to print: {d_size * n_pixels_wide} mm x {d_size * n_pixels_tall} mm ({d_size * n_pixels_wide / 25.4:.2f} in x {d_size * n_pixels_tall / 25.4:.2f} in)",
                 f"Total colors: {len(colors)}"],
        'table': {
            "headers": ['Color', 'Number of drills', 'RGB', 'Hex'],
            "rows": rows
        }
    }

    print(instr['instructions'])
    print(instr['table']['headers'])
    for row in instr['table']['rows']:
        print(row)
    return instr

luminance = lambda color: 0.299 * color[0] + 0.587 * color[1] + 0.114 * color[2]