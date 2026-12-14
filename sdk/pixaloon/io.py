from functools import lru_cache
import io
import os
from PIL import Image
from PySide6 import QtCore, QtGui
from pixaloon.imgutils import remove_key_color


here = os.path.dirname(__file__)


def get_icon(filename):
    return QtGui.QIcon(f'{here}/resources/icons/{filename}')


@lru_cache()
def get_image(filename):
    return remove_key_color(f'{here}/resources/images/{filename}')


@lru_cache()
def get_item(filename):
    return remove_key_color(f'{here}/resources/items/{filename}')


def qimage_to_bytes(image):
    ba = QtCore.QByteArray()
    buff = QtCore.QBuffer(ba)
    buff.open(QtCore.QIODevice.WriteOnly)
    image.save(buff, 'PNG')
    return ba.data()


def bytes_to_qimage(image_bytes):
    ba = QtCore.QByteArray(image_bytes)
    image = QtGui.QImage()
    image.loadFromData(ba, 'PNG')
    return image


def bytes_to_image(image_bytes):
    return Image.open(io.BytesIO(image_bytes))


def list_tiles():
    return os.listdir(f'{here}/resources/tiles')


def list_items():
    return os.listdir(f'{here}/resources/items')


def get_tile(filename):
    return get_image(f'../tiles/{filename}')



