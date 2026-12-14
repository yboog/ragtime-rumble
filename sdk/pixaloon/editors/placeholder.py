
from PySide6 import QtWidgets, QtCore
from pixaloon.editors.base import BaseEditor
from pixaloon.intlisteditor import IntListEditor
from pixaloon.intarrayeditor import IntArrayListEditor, IntArrayEditor
from pixaloon.selection import Selection
from pixaloon.widgets import ItemSelector, TileSelector


class PlaceHolderEditor(BaseEditor):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.subeditor = None

    def selection_changed(self):
        selection = self.document.selection
        if selection.tool != Selection.BGPH or selection.data is None:
            return
        if not self.document:
            return
        phs = self.document.data['edit_data']['background_placeholders']
        placeholder = phs[selection.data]
        cls = SUBEDITORS_BY_TYPES.get(placeholder['type'])
        if self.subeditor:
            self.layout.removeWidget(self.subeditor)
            self.subeditor.deleteLater()
        self.subeditor = cls()
        self.layout.addWidget(self.subeditor)
        self.subeditor.set_placeholder(placeholder)
        self.subeditor.changed.connect(self.data_edited)
        self.block_signals(False)

    def data_edited(self):
        selection = self.document.selection
        if selection.tool != Selection.BGPH or selection.data is None:
            return
        if not self.document:
            return
        phs = self.document.data['edit_data']['background_placeholders']
        placeholder = phs[selection.data]
        placeholder.update(self.subeditor.data())
        self.document.edited.emit()


class PlaceHolderEditorItem(BaseEditor):
    changed = QtCore.Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.position = IntArrayEditor()
        self.position.value_changed.connect(self.changed.emit)
        self.item = ItemSelector()
        self.item.edited.connect(self.changed.emit)
        self.add_row('Position', self.position)
        self.add_row('Item', self.item)

    def data(self, *_):
        return {
            'data': self.position.value(),
            'image': self.item.item(),
        }

    def set_placeholder(self, placeholder):
        self.block_signals(True)
        self.position.set_value(placeholder['data'])
        self.item.set_item(placeholder['image'])
        self.block_signals(False)


class PlaceHolderEditorRect(BaseEditor):
    changed = QtCore.Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.polygon = IntArrayListEditor(resizable=True)
        self.polygon.values_changed.connect(self.changed.emit)
        self.color = QtWidgets.QLineEdit()
        self.color.returnPressed.connect(self.changed.emit)
        self.tile = TileSelector()
        self.tile.edited.connect(self.changed.emit)
        self.rect = IntListEditor()
        self.rect.values_changed.connect(self.changed.emit)
        self.add_row('Color', self.color)
        self.add_row('Tile', self.tile)
        self.add_row('rect', self.rect)
        self.add_row('Polygon', self.polygon)

    def data(self, *_):

        try:
            color = [int(v) for v in self.color.text().strip('[]()').split(',')]
        except ValueError:
            QtWidgets.QMessageBox.critical(self, 'Invalid color, please write tuple')
            return
        return {
            'color': color,
            'data': self.rect.values(),
            'tile': self.tile.tile(),
        }

    def set_placeholder(self, placeholder):
        self.block_signals(True)
        self.rect.set_values(placeholder['data'])
        self.tile.set_tile(placeholder['tile'])
        self.color.setText(str(placeholder['color']))
        self.block_signals(False)



class PlaceHolderEditorPolygon(BaseEditor):
    changed = QtCore.Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.polygon = IntArrayListEditor(resizable=True)
        self.polygon.values_changed.connect(self.changed.emit)
        self.color = QtWidgets.QLineEdit()
        self.color.returnPressed.connect(self.changed.emit)
        self.tile = TileSelector()
        self.tile.edited.connect(self.changed.emit)
        self.add_row('Color', self.color)
        self.add_row('Tile', self.tile)
        self.add_row('Polygon', self.polygon)

    def data(self, *_):
        try:
            color = [int(v) for v in self.color.text().strip('[]()').split(',')]
        except ValueError:
            QtWidgets.QMessageBox.critical(self, 'Invalid color, please write tuple')
            return {}
        return {
            'color': color,
            'data': self.polygon.values(),
            'tile': self.tile.tile(),
        }

    def set_placeholder(self, placeholder):
        self.block_signals(True)
        self.polygon.set_values(placeholder['data'])
        self.tile.set_tile(placeholder['tile'])
        self.color.setText(str(placeholder['color']))
        self.block_signals(False)


SUBEDITORS_BY_TYPES = {
    'item': PlaceHolderEditorItem,
    'rect': PlaceHolderEditorRect,
    'polygon': PlaceHolderEditorPolygon,
}