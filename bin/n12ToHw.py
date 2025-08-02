import sys
import os
import argparse
import numpy as np

def main():
  parser = argparse.ArgumentParser(description='Convert NV12 to chunked format for hardware use')
  parser.add_argument('input_file', help='Input NV12 file path')
  parser.add_argument('width', type=int, help='Image width')
  parser.add_argument('height', type=int, help='Image height')
  parser.add_argument('--max_chunk_height', type=int, default=None, help='Maximum height per chunk (default: full height)')
  args = parser.parse_args()

  BAND_WIDTH = 16

  if not os.path.exists(args.input_file):
    print(f"ERROR: Input file not found: {args.input_file}")
    sys.exit(1)

  if args.width % BAND_WIDTH != 0:
    print(f"ERROR: Width {args.width} must be a multiple of {BAND_WIDTH}")
    sys.exit(1)

  chunk_height = args.height if args.max_chunk_height is None else args.max_chunk_height

  if args.height % chunk_height != 0:
    print(f"ERROR: Height {args.height} must be a multiple of {chunk_height}")
    sys.exit(1)

  y_size = args.width * args.height
  uv_size = args.width * args.height // 2
  total_size = y_size + uv_size

  with open(args.input_file, 'rb') as f:
    nv12_data = np.frombuffer(f.read(total_size), dtype=np.uint8)

  if len(nv12_data) != total_size:
    print(f"ERROR: File size mismatch: {len(nv12_data)} bytes (expected: {total_size})")
    sys.exit(1)

  y_plane = nv12_data[:y_size].reshape(args.height, args.width)
  uv_plane = nv12_data[y_size:].reshape(args.height // 2, args.width)

  y_left = bytearray()
  y_right = bytearray()
  cbcr_left = bytearray()
  cbcr_right = bytearray()

  num_bands = args.width // BAND_WIDTH
  num_chunks = args.height // chunk_height
  left_bands = num_bands // 2 + (1 if num_bands % 2 != 0 else 0)

  print(f"Processing: {args.width}x{args.height}")
  print(f"Bands: {num_bands} ({left_bands} left)")
  print(f"Chunks: {num_chunks} of {chunk_height} rows")

  chunk_data = {
    'y_left': [bytearray() for _ in range(num_chunks)],
    'y_right': [bytearray() for _ in range(num_chunks)],
    'cbcr_left': [bytearray() for _ in range(num_chunks)],
    'cbcr_right': [bytearray() for _ in range(num_chunks)]
  }

  for band_idx in range(num_bands):
    start_col = band_idx * BAND_WIDTH
    end_col = start_col + BAND_WIDTH

    for chunk_idx in range(num_chunks):
      start_row = chunk_idx * chunk_height
      end_row = start_row + chunk_height
      y_chunk = y_plane[start_row:end_row, start_col:end_col].tobytes()

      uv_start_row = start_row // 2
      uv_end_row = end_row // 2
      uv_chunk = uv_plane[uv_start_row:uv_end_row, start_col:end_col].tobytes()

      if band_idx % 2 == 0:
        chunk_data['y_left'][chunk_idx].extend(y_chunk)
        chunk_data['cbcr_left'][chunk_idx].extend(uv_chunk)
      else:
        chunk_data['y_right'][chunk_idx].extend(y_chunk)
        chunk_data['cbcr_right'][chunk_idx].extend(uv_chunk)

  for chunk_idx in range(num_chunks):
    y_left.extend(chunk_data['y_left'][chunk_idx])
    y_right.extend(chunk_data['y_right'][chunk_idx])
    cbcr_left.extend(chunk_data['cbcr_left'][chunk_idx])
    cbcr_right.extend(chunk_data['cbcr_right'][chunk_idx])

  with open('y_left.bin', 'wb') as f:
    f.write(y_left)
  with open('y_right.bin', 'wb') as f:
    f.write(y_right)
  with open('cbcr_left.bin', 'wb') as f:
    f.write(cbcr_left)
  with open('cbcr_right.bin', 'wb') as f:
    f.write(cbcr_right)

  band_size_y = BAND_WIDTH * chunk_height
  band_size_uv = BAND_WIDTH * (chunk_height // 2)

  expected_y_left = left_bands * num_chunks * band_size_y
  expected_y_right = (num_bands - left_bands) * num_chunks * band_size_y
  expected_uv_left = left_bands * num_chunks * band_size_uv
  expected_uv_right = (num_bands - left_bands) * num_chunks * band_size_uv

  print("\nResults:")
  print(f"y_left.bin:    {len(y_left)} bytes (expected: {expected_y_left})")
  print(f"y_right.bin:   {len(y_right)} bytes (expected: {expected_y_right})")
  print(f"cbcr_left.bin: {len(cbcr_left)} bytes (expected: {expected_uv_left})")
  print(f"cbcr_right.bin:{len(cbcr_right)} bytes (expected: {expected_uv_right})")

  y_valid = len(y_left) == expected_y_left and len(y_right) == expected_y_right
  uv_valid = len(cbcr_left) == expected_uv_left and len(cbcr_right) == expected_uv_right

  if y_valid and uv_valid:
    print("All sizes are valid!")
  else:
    print("Some sizes are incorrect.")

  if num_chunks > 1:
    chunk_size_y = expected_y_left // num_chunks
    chunk_size_uv = expected_uv_left // num_chunks
    print("\nChunk access info:")
    print(f"  Chunk size Y: {chunk_size_y} bytes")
    print(f"  Chunk size UV: {chunk_size_uv} bytes")
    print(f"  Offset for second half Y: {chunk_size_y} bytes")
    print(f"  Offset for second half UV: {chunk_size_uv} bytes")

if __name__ == "__main__":
  main()
