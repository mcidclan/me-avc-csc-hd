# AVC CSC YCbCr HD Sample Code

* For **RGB565**: width & height must be multiples of 32
* For **ARGB8888**: width & height must be multiples of 64
* **YCbCr** data uses 16-pixel-wide bands in an alternating left/right pattern

## Generate YCbCr Planes

Example for a 960×960 image (maximum supported by the hardware in this configuration):

1. Generate NV12 data:

```bash
.\ffmpeg.exe -i csc960x960.png -vf "scale=960:960,format=nv12" -f rawvideo -pix_fmt nv12 nv12_full.bin -y
```

2. Convert for hardware use:

```bash
python ./n12ToHw.py nv12_full.bin 960 960 --max_chunk_height 480
```

## Build & Run

```bash
make clean && make
```

Use arrow keys to move the canvas.

## Special Thanks To
- The PSP homebrew community, for being an invaluable source of knowledge.
- All developers and contributors who have supported and continue to support the scene.

# resources:
- [psp wiki on PSDevWiki](https://www.psdevwiki.com/psp/)

*m-c/d*
