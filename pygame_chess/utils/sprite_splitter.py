from PIL import Image
import os



def split_spritesheet(image_path, tile_width, tile_height, tilename, output_folder="tiles"):
    image = Image.open(image_path)
    sheet_width, sheet_height = image.size

    os.makedirs(output_folder, exist_ok=True)

    cols = sheet_width // tile_width
    rows = sheet_height // tile_height

    tile_index = 0

    for y in range(rows):
        for x in range(cols):
            left = x * tile_width
            upper = y * tile_height
            right = left + tile_width
            down = upper + tile_height


            tile = image.crop((left, upper, right, down))

            tile_filename = f"{output_folder}/{tilename}_tile_{tile_index}.png"
            tile.save(tile_filename)
            tile_index += 1

    print(f"Done, saved {tile_index} tiles in {output_folder}")


split_spritesheet("./pixel chess_v1.2/BlackPieces.png", 16, 16, "Black_pieces")
split_spritesheet("./pixel chess_v1.2/WhitePieces.png", 16, 16, "White_pieces")