# ImageLab

A multi-threaded, concurrent image processing system with a REPL interface.

## Requirements

- Python 3.9+
- opencv-python >= 4.8
- numpy >= 1.24

## Installation

```bash
pip install -r requirements.txt
```

For development (includes tox and pytest):

```bash
pip install -r requirements-dev.txt
```

## Running the App

```bash
python src/main.py
```

## Interactive Commands

| Command | Description |
|---|---|
| `add <image_path>` | Add an image to the registry |
| `process <json_path>` | Submit a transformation job from a JSON file |
| `delete <image_id>` | Delete an image (waits for in-flight tasks to finish) |
| `list` | List all images in the registry |
| `describe <image_id>` | Show image details and transformation history |
| `exit` | Gracefully shut down the application |

## JSON Transformation Format

```json
{
  "image_id": 0,
  "output_image_name": "output_name",
  "transformation_type": "gaussianBlurImage",
  "args": { "kernel_size": [5, 5], "sigma": 10 }
}
```

Supported `transformation_type` values (case-insensitive): `grayScaleImage`, `gaussianBlurImage`, `brightnessImage`.

Processed images are saved to the `output/` directory.

## Running Tests

```bash
# Run full test suite
pytest test -v

# Run a single module
pytest test/test_transformations.py -v

# Run via tox (all Python versions)
tox

# Run via unittest
python -m unittest discover test
```
