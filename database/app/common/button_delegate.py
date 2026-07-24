from PyQt6.QtWidgets import QStyledItemDelegate, QPushButton, QApplication
from PyQt6.QtCore import Qt, QEvent, QRect
from PyQt6.QtGui import QCursor

class ButtonDelegate(QStyledItemDelegate):
    def paint(self, painter, option, index):
        if not index.isValid():
            return super().paint(painter, option, index)
        
        if index.column() != index.model().columnCount() - 1:
            return super().paint(painter, option, index)

        buttons = index.data(Qt.ItemDataRole.UserRole)
        if not buttons:
            return super().paint(painter, option, index)

        opt = option
        self.initStyleOption(opt, index)
        
        rect = opt.rect
        button_width = rect.width() // len(buttons)

        painter.save()

        for i, button in enumerate(buttons):
            button_rect = QRect(
                rect.x() + i * button_width + 6,
                rect.y() + 6,
                button_width - 12,
                rect.height() - 12
            )
            button_widget = QPushButton(button['label'])
            
            if button['name'] == 'delete':
                button_widget.setStyleSheet("""
                    QPushButton {
                        background-color: #E31E24;
                        color: white;
                        border: none;
                        border-radius: 10px;
                        padding: 2px 6px;
                        font-size: 11px;
                        font-weight: bold;
                        min-width: 50px;
                        text-align: center;
                    }
                    QPushButton:hover {
                        background-color: #C41920;
                    }
                """)
                #26B3BC Blue
                #85B628 Green
                #333C45 Dark
            elif button['name'] == 'edit':
                button_widget.setStyleSheet("""
                    QPushButton {
                        background-color: #333C45;
                        color: white;
                        border: none;
                        border-radius: 10px;
                        padding: 2px 6px;
                        font-size: 11px;
                        font-weight: bold;
                        min-width: 50px;
                        text-align: center;
                    }
                    QPushButton:hover {
                        background-color: #454D55;
                    }
                """)
            elif button['name'] == 'preview':
                button_widget.setStyleSheet("""
                    QPushButton {
                        background-color: #2F3337;
                        color: white;
                        border: none;
                        border-radius: 10px;
                        padding: 2px 6px;
                        font-size: 11px;
                        font-weight: bold;
                        min-width: 50px;
                        text-align: center;
                    }
                """)
            else:
                button_widget.setStyleSheet("""
                    QPushButton {
                        background-color: #333C45;
                        color: #f0ff6e;
                        border: none;
                        border-radius: 10px;
                        padding: 2px 6px;
                        font-size: 11px;
                        font-weight: bold;
                        min-width: 50px;
                        text-align: center;
                    }
                    QPushButton:hover {
                        background-color: #454D55;
                    }
                """)
            
            button_widget.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            painter.translate(button_rect.topLeft())
            button_widget.setGeometry(QRect(0, 0, button_rect.width(), button_rect.height()))
            button_widget.render(painter)
            painter.translate(-button_rect.topLeft())

        painter.restore()

    def editorEvent(self, event, model, option, index):
        if event.type() == QEvent.Type.MouseButtonRelease:
            if event.button() == Qt.MouseButton.LeftButton:
                buttons = index.data(Qt.ItemDataRole.UserRole)
                if not buttons:
                    return False

                rect = option.rect
                button_width = rect.width() // len(buttons)
                clicked_button_index = (event.pos().x() - rect.x()) // button_width

                if 0 <= clicked_button_index < len(buttons):
                    self.handleButtonClick(index, buttons[clicked_button_index]['name'])
                    return True

        return False

    def handleButtonClick(self, index, button_name):
        source_model = self.getSourceModel(index.model())
        source_index = self.mapToSource(index)
        if hasattr(source_model, 'emitButtonClicked'):
            source_model.emitButtonClicked(button_name, source_index.row())

    def getSourceModel(self, model):
        if hasattr(model, 'sourceModel'):
            return model.sourceModel()
        return model

    def mapToSource(self, index):
        if hasattr(index.model(), 'mapToSource'):
            return index.model().mapToSource(index)
        return index

