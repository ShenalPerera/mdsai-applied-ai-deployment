import unittest
from io import BytesIO

from PIL import Image
from src.ml.preprocessing import decode_image, letterbox, PAD_RGB


class PreprocessingTests(unittest.TestCase):
    def test_letterbox_content_and_padding(self):
        square = letterbox(Image.new("RGB", (400, 200), (255, 0, 0)))
        self.assertEqual(square.size, (224, 224))
        self.assertEqual(square.getpixel((0, 0)), PAD_RGB)
        self.assertEqual(square.getpixel((112, 112)), (255, 0, 0))

    def test_no_exif_rotation_and_metadata_stripped(self):
        image = Image.new("RGB", (40, 20), (255, 0, 0))
        exif = image.getexif()
        exif[274] = 6
        buffer = BytesIO()
        image.save(buffer, format="JPEG", exif=exif)
        decoded = decode_image(buffer.getvalue())
        self.assertEqual(decoded.size, (40, 20))
        self.assertFalse(decoded.getexif())

    def test_reject_gif(self):
        buffer = BytesIO()
        Image.new("RGB", (10, 10)).save(buffer, "GIF")
        with self.assertRaises(ValueError):
            decode_image(buffer.getvalue())


if __name__ == "__main__":
    unittest.main()
