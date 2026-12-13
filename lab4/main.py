import sys
from pathlib import Path

from PyQt5.QtCore import (
    QByteArray, QIODevice, QObject, QSaveFile, QTimer, QUrl, pyqtSignal, pyqtSlot,
)
from PyQt5.QtWidgets import QApplication
from PyQt5.QtQml import QQmlApplicationEngine


APP_DIR = Path(__file__).resolve().parent


class Interface(QObject):
    snapshotRequested = pyqtSignal()
    statusChanged = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.path = APP_DIR / "output/autosave.png"
        self.dirty = False
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.save_if_changed)
        self.timer.start(5000)

    @pyqtSlot()
    def canvas_changed(self):
        if not self.dirty:
            self.statusChanged.emit("Ожидание автосохранения…")
        self.dirty = True

    @pyqtSlot()
    def save_if_changed(self):
        if self.dirty:
            self.snapshotRequested.emit()

    @pyqtSlot(str)
    def save_canvas(self, data_url):
        data = QByteArray.fromBase64(data_url.partition(",")[2].encode("ascii"))
        if not data.startsWith(b"\x89PNG\r\n\x1a\n"):
            self.statusChanged.emit("Не удалось получить изображение холста")
            return

        # Заменяем предыдущий снимок только после успешной записи.
        output = QSaveFile(str(self.path))
        if (not output.open(QIODevice.WriteOnly)
                or output.write(data) != data.size()
                or not output.commit()):
            self.statusChanged.emit("Ошибка сохранения: " + output.errorString())
            return
        self.dirty = False
        self.statusChanged.emit(f"Сохранено в {self.path.name}")


if __name__ == '__main__':

    # Создаем экземпляр приложения
    app = QApplication(sys.argv)

    interface = Interface()
    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty("_backend", interface)

    # Загружаем QML
    engine.load(QUrl.fromLocalFile(str(APP_DIR / "mainWindow.qml")))

    # Проверка успешной загрузки QML
    if not engine.rootObjects():
        print("Ошибка: Не удалось загрузить QML файл!")
        sys.exit(-1)

    sys.exit(app.exec())
